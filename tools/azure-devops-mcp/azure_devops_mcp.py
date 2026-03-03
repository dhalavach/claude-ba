#!/usr/bin/env python3
"""
Azure DevOps MCP Server

Provides tools to interact with Azure DevOps for PR reviews.

Usage:
    python azure_devops_mcp.py

Environment variables:
    AZURE_DEVOPS_ORG_URL: https://dev.azure.com/yourorg
    AZURE_DEVOPS_PAT: your_personal_access_token
    AZURE_DEVOPS_PROJECT: your_project_name (optional, can specify per-call)
"""

import os
import sys
import json
import base64
import logging
from typing import Optional, List, Dict, Any
from enum import Enum

# Configure logging to stderr (required for stdio transport)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stderr
)
logger = logging.getLogger("azure_devops_mcp")

try:
    from mcp.server.fastmcp import FastMCP
    from pydantic import BaseModel, Field, ConfigDict
    import httpx
except ImportError as e:
    logger.error(f"Missing dependency: {e}")
    logger.error("Install with: pip install mcp pydantic httpx")
    sys.exit(1)


# ============================================================================
# Configuration
# ============================================================================

ORG_URL = os.environ.get("AZURE_DEVOPS_ORG_URL", "https://dev.azure.com/elinext/").rstrip("/")
PAT = os.environ.get("AZURE_DEVOPS_PAT", "")
DEFAULT_PROJECT = os.environ.get("AZURE_DEVOPS_PROJECT", "Common Model")

API_VERSION = "7.1"


# ============================================================================
# Input Models
# ============================================================================

class ResponseFormat(str, Enum):
    MARKDOWN = "markdown"
    JSON = "json"


class GetPRInput(BaseModel):
    """Input for getting PR details."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    pr_id: int = Field(..., description="Pull Request ID", ge=1)
    project: Optional[str] = Field(default=None, description="Project name (uses default if not specified)")
    repository: Optional[str] = Field(default=None, description="Repository name (optional)")
    response_format: ResponseFormat = Field(default=ResponseFormat.MARKDOWN)


class GetPRDiffInput(BaseModel):
    """Input for getting PR diff/changes."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    pr_id: int = Field(..., description="Pull Request ID", ge=1)
    project: Optional[str] = Field(default=None, description="Project name")
    repository: Optional[str] = Field(default=None, description="Repository name")
    file_path: Optional[str] = Field(default=None, description="Specific file to get diff for (optional)")


class ListPRsInput(BaseModel):
    """Input for listing PRs."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    project: Optional[str] = Field(default=None, description="Project name")
    repository: Optional[str] = Field(default=None, description="Repository name")
    status: str = Field(default="active", description="PR status: active, completed, abandoned, all")
    creator: Optional[str] = Field(default=None, description="Filter by creator email/name")
    reviewer: Optional[str] = Field(default=None, description="Filter by reviewer email/name")
    limit: int = Field(default=10, ge=1, le=50)
    response_format: ResponseFormat = Field(default=ResponseFormat.MARKDOWN)


class GetPRCommentsInput(BaseModel):
    """Input for getting PR comments/threads."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    pr_id: int = Field(..., description="Pull Request ID", ge=1)
    project: Optional[str] = Field(default=None, description="Project name")
    repository: Optional[str] = Field(default=None, description="Repository name")


class AddPRCommentInput(BaseModel):
    """Input for adding a comment to a PR."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    pr_id: int = Field(..., description="Pull Request ID", ge=1)
    comment: str = Field(..., description="Comment text (supports markdown)", min_length=1, max_length=10000)
    project: Optional[str] = Field(default=None, description="Project name")
    repository: Optional[str] = Field(default=None, description="Repository name")
    file_path: Optional[str] = Field(default=None, description="File path for inline comment")
    line_number: Optional[int] = Field(default=None, description="Line number for inline comment", ge=1)


class SearchCodeInput(BaseModel):
    """Input for searching code."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    query: str = Field(..., description="Search query", min_length=1)
    project: Optional[str] = Field(default=None, description="Project name")
    repository: Optional[str] = Field(default=None, description="Repository name")
    limit: int = Field(default=20, ge=1, le=100)


# ============================================================================
# API Client
# ============================================================================

class AzureDevOpsClient:
    """Client for Azure DevOps REST API."""
    
    def __init__(self, org_url: str, pat: str):
        self.org_url = org_url
        self.auth_header = self._create_auth_header(pat)
    
    def _create_auth_header(self, pat: str) -> str:
        """Create Basic auth header from PAT."""
        credentials = base64.b64encode(f":{pat}".encode()).decode()
        return f"Basic {credentials}"
    
    async def _request(self, method: str, url: str, **kwargs) -> Dict[str, Any]:
        """Make authenticated request to Azure DevOps API."""
        headers = {
            "Authorization": self.auth_header,
            "Content-Type": "application/json"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.request(
                method,
                url,
                headers=headers,
                timeout=30.0,
                **kwargs
            )
            response.raise_for_status()
            return response.json()
    
    async def get_pull_request(self, project: str, repo_id: str, pr_id: int) -> Dict:
        """Get PR details."""
        url = f"{self.org_url}/{project}/_apis/git/repositories/{repo_id}/pullrequests/{pr_id}?api-version={API_VERSION}"
        return await self._request("GET", url)
    
    async def get_pull_request_iterations(self, project: str, repo_id: str, pr_id: int) -> List[Dict]:
        """Get PR iterations (commits/changes)."""
        url = f"{self.org_url}/{project}/_apis/git/repositories/{repo_id}/pullrequests/{pr_id}/iterations?api-version={API_VERSION}"
        result = await self._request("GET", url)
        return result.get("value", [])
    
    async def get_pull_request_changes(self, project: str, repo_id: str, pr_id: int, iteration_id: int = None) -> List[Dict]:
        """Get changed files in PR."""
        if iteration_id:
            url = f"{self.org_url}/{project}/_apis/git/repositories/{repo_id}/pullrequests/{pr_id}/iterations/{iteration_id}/changes?api-version={API_VERSION}"
        else:
            # Get latest iteration
            iterations = await self.get_pull_request_iterations(project, repo_id, pr_id)
            if not iterations:
                return []
            iteration_id = iterations[-1]["id"]
            url = f"{self.org_url}/{project}/_apis/git/repositories/{repo_id}/pullrequests/{pr_id}/iterations/{iteration_id}/changes?api-version={API_VERSION}"
        
        result = await self._request("GET", url)
        return result.get("changeEntries", [])
    
    async def get_file_content(self, project: str, repo_id: str, path: str, version: str = None) -> str:
        """Get file content."""
        url = f"{self.org_url}/{project}/_apis/git/repositories/{repo_id}/items?path={path}&api-version={API_VERSION}"
        if version:
            url += f"&version={version}"
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                url,
                headers={"Authorization": self.auth_header},
                timeout=30.0
            )
            response.raise_for_status()
            return response.text
    
    async def get_file_diff(self, project: str, repo_id: str, pr_id: int, file_path: str) -> str:
        """Get diff for a specific file in PR."""
        pr = await self.get_pull_request(project, repo_id, pr_id)
        source_branch = pr["sourceRefName"].replace("refs/heads/", "")
        target_branch = pr["targetRefName"].replace("refs/heads/", "")
        
        # Get both versions
        try:
            old_content = await self.get_file_content(project, repo_id, file_path, target_branch)
        except:
            old_content = ""
        
        try:
            new_content = await self.get_file_content(project, repo_id, file_path, source_branch)
        except:
            new_content = ""
        
        # Generate simple diff
        return self._generate_diff(file_path, old_content, new_content)
    
    def _generate_diff(self, path: str, old: str, new: str) -> str:
        """Generate a simple unified diff."""
        import difflib
        old_lines = old.splitlines(keepends=True)
        new_lines = new.splitlines(keepends=True)
        
        diff = difflib.unified_diff(old_lines, new_lines, fromfile=f"a/{path}", tofile=f"b/{path}")
        return "".join(diff)
    
    async def list_pull_requests(self, project: str, repo_id: str = None, status: str = "active", 
                                  creator: str = None, reviewer: str = None, top: int = 10) -> List[Dict]:
        """List PRs with filters."""
        url = f"{self.org_url}/{project}/_apis/git/pullrequests?api-version={API_VERSION}&$top={top}"
        
        if repo_id:
            url = f"{self.org_url}/{project}/_apis/git/repositories/{repo_id}/pullrequests?api-version={API_VERSION}&$top={top}"
        
        if status != "all":
            url += f"&searchCriteria.status={status}"
        if creator:
            url += f"&searchCriteria.creatorId={creator}"
        if reviewer:
            url += f"&searchCriteria.reviewerId={reviewer}"
        
        result = await self._request("GET", url)
        return result.get("value", [])
    
    async def get_pr_threads(self, project: str, repo_id: str, pr_id: int) -> List[Dict]:
        """Get PR comment threads."""
        url = f"{self.org_url}/{project}/_apis/git/repositories/{repo_id}/pullrequests/{pr_id}/threads?api-version={API_VERSION}"
        result = await self._request("GET", url)
        return result.get("value", [])
    
    async def add_pr_comment(self, project: str, repo_id: str, pr_id: int, comment: str,
                             file_path: str = None, line_number: int = None) -> Dict:
        """Add comment to PR."""
        url = f"{self.org_url}/{project}/_apis/git/repositories/{repo_id}/pullrequests/{pr_id}/threads?api-version={API_VERSION}"
        
        body = {
            "comments": [
                {
                    "parentCommentId": 0,
                    "content": comment,
                    "commentType": 1
                }
            ],
            "status": 1  # Active
        }
        
        if file_path:
            body["threadContext"] = {
                "filePath": file_path,
                "rightFileStart": {"line": line_number or 1, "offset": 1},
                "rightFileEnd": {"line": line_number or 1, "offset": 1}
            }
        
        return await self._request("POST", url, json=body)
    
    async def get_repositories(self, project: str) -> List[Dict]:
        """List repositories in project."""
        url = f"{self.org_url}/{project}/_apis/git/repositories?api-version={API_VERSION}"
        result = await self._request("GET", url)
        return result.get("value", [])


# ============================================================================
# MCP Server
# ============================================================================

mcp = FastMCP("azure_devops_mcp")

# Global client instance
client: Optional[AzureDevOpsClient] = None


def get_client() -> AzureDevOpsClient:
    """Get or create API client."""
    global client
    if not client:
        if not ORG_URL or not PAT:
            raise ValueError("AZURE_DEVOPS_ORG_URL and AZURE_DEVOPS_PAT environment variables required")
        client = AzureDevOpsClient(ORG_URL, PAT)
    return client


def get_project(project: Optional[str]) -> str:
    """Get project name from param or default."""
    if project:
        return project
    if DEFAULT_PROJECT:
        return DEFAULT_PROJECT
    raise ValueError("Project name required. Set AZURE_DEVOPS_PROJECT or pass project parameter.")


# ============================================================================
# Tools
# ============================================================================

@mcp.tool(
    name="azdo_get_pr",
    annotations={
        "title": "Get Pull Request Details",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def azdo_get_pr(params: GetPRInput) -> str:
    """Get details of a specific Pull Request.
    
    Returns PR title, description, author, reviewers, status, and changed files.
    """
    api = get_client()
    project = get_project(params.project)
    
    # If no repo specified, search across project
    repos = await api.get_repositories(project)
    
    pr = None
    repo_name = params.repository
    
    if repo_name:
        # Direct lookup
        pr = await api.get_pull_request(project, repo_name, params.pr_id)
    else:
        # Search across repos
        for repo in repos:
            try:
                pr = await api.get_pull_request(project, repo["id"], params.pr_id)
                repo_name = repo["name"]
                break
            except:
                continue
    
    if not pr:
        return f"Error: PR #{params.pr_id} not found in project {project}"
    
    # Get changed files
    changes = await api.get_pull_request_changes(project, pr["repository"]["id"], params.pr_id)
    
    if params.response_format == ResponseFormat.JSON:
        return json.dumps({"pr": pr, "changes": changes}, indent=2, default=str)
    
    # Format as markdown
    lines = [
        f"# PR #{pr['pullRequestId']}: {pr['title']}",
        "",
        f"**Repository:** {pr['repository']['name']}",
        f"**Status:** {pr['status']}",
        f"**Author:** {pr['createdBy']['displayName']}",
        f"**Created:** {pr['creationDate']}",
        f"**Source:** `{pr['sourceRefName'].replace('refs/heads/', '')}` → `{pr['targetRefName'].replace('refs/heads/', '')}`",
        "",
    ]
    
    # Reviewers
    if pr.get("reviewers"):
        lines.append("**Reviewers:**")
        for r in pr["reviewers"]:
            vote = {0: "⏳ No vote", 5: "✅ Approved", 10: "✅ Approved", -5: "⏸️ Waiting", -10: "❌ Rejected"}.get(r.get("vote", 0), "❓")
            lines.append(f"- {r['displayName']}: {vote}")
        lines.append("")
    
    # Description
    if pr.get("description"):
        lines.extend(["## Description", "", pr["description"], ""])
    
    # Changed files
    if changes:
        lines.append(f"## Changed Files ({len(changes)})")
        lines.append("")
        for change in changes[:30]:  # Limit to 30 files
            item = change.get("item", {})
            change_type = change.get("changeType", "edit")
            path = item.get("path", "unknown")
            lines.append(f"- `{path}` ({change_type})")
    
    # Link
    lines.extend([
        "",
        f"**Link:** {ORG_URL}/{project}/_git/{repo_name}/pullrequest/{params.pr_id}"
    ])
    
    return "\n".join(lines)


@mcp.tool(
    name="azdo_get_pr_diff",
    annotations={
        "title": "Get Pull Request Diff",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def azdo_get_pr_diff(params: GetPRDiffInput) -> str:
    """Get the code diff for a Pull Request.
    
    Returns unified diff format for all changed files, or a specific file if specified.
    """
    api = get_client()
    project = get_project(params.project)
    
    # Find PR
    repos = await api.get_repositories(project)
    pr = None
    repo_id = None
    
    if params.repository:
        repo_id = params.repository
        pr = await api.get_pull_request(project, repo_id, params.pr_id)
    else:
        for repo in repos:
            try:
                pr = await api.get_pull_request(project, repo["id"], params.pr_id)
                repo_id = repo["id"]
                break
            except:
                continue
    
    if not pr:
        return f"Error: PR #{params.pr_id} not found"
    
    # Get changes
    changes = await api.get_pull_request_changes(project, repo_id, params.pr_id)
    
    if params.file_path:
        # Single file diff
        diff = await api.get_file_diff(project, repo_id, params.pr_id, params.file_path)
        return f"```diff\n{diff}\n```"
    
    # All files diff
    diffs = []
    for change in changes[:20]:  # Limit to 20 files
        item = change.get("item", {})
        path = item.get("path", "")
        if path and not path.endswith("/"):
            try:
                diff = await api.get_file_diff(project, repo_id, params.pr_id, path)
                if diff:
                    diffs.append(f"### {path}\n\n```diff\n{diff}\n```")
            except Exception as e:
                diffs.append(f"### {path}\n\nError getting diff: {e}")
    
    return "\n\n".join(diffs) if diffs else "No file changes found"


@mcp.tool(
    name="azdo_list_prs",
    annotations={
        "title": "List Pull Requests",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def azdo_list_prs(params: ListPRsInput) -> str:
    """List Pull Requests in a project or repository.
    
    Filter by status (active, completed, abandoned) and optionally by creator or reviewer.
    """
    api = get_client()
    project = get_project(params.project)
    
    prs = await api.list_pull_requests(
        project=project,
        repo_id=params.repository,
        status=params.status,
        creator=params.creator,
        reviewer=params.reviewer,
        top=params.limit
    )
    
    if params.response_format == ResponseFormat.JSON:
        return json.dumps(prs, indent=2, default=str)
    
    if not prs:
        return f"No {params.status} PRs found in {project}"
    
    lines = [f"## Pull Requests ({params.status})", ""]
    
    for pr in prs:
        status_icon = {"active": "🔵", "completed": "✅", "abandoned": "❌"}.get(pr["status"], "❓")
        lines.append(f"- **#{pr['pullRequestId']}** {status_icon} {pr['title']}")
        lines.append(f"  - Author: {pr['createdBy']['displayName']}")
        lines.append(f"  - Repo: {pr['repository']['name']}")
        lines.append(f"  - Created: {pr['creationDate'][:10]}")
        lines.append("")
    
    return "\n".join(lines)


@mcp.tool(
    name="azdo_get_pr_comments",
    annotations={
        "title": "Get PR Comments",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def azdo_get_pr_comments(params: GetPRCommentsInput) -> str:
    """Get all comments and review threads on a Pull Request."""
    api = get_client()
    project = get_project(params.project)
    
    # Find PR
    repos = await api.get_repositories(project)
    repo_id = params.repository
    
    if not repo_id:
        for repo in repos:
            try:
                await api.get_pull_request(project, repo["id"], params.pr_id)
                repo_id = repo["id"]
                break
            except:
                continue
    
    if not repo_id:
        return f"Error: PR #{params.pr_id} not found"
    
    threads = await api.get_pr_threads(project, repo_id, params.pr_id)
    
    if not threads:
        return "No comments on this PR"
    
    lines = [f"## PR #{params.pr_id} Comments", ""]
    
    for thread in threads:
        context = thread.get("threadContext")
        if context:
            lines.append(f"### 📄 {context.get('filePath', 'File')} (line {context.get('rightFileStart', {}).get('line', '?')})")
        else:
            lines.append("### 💬 General Comment")
        
        for comment in thread.get("comments", []):
            author = comment.get("author", {}).get("displayName", "Unknown")
            content = comment.get("content", "")
            lines.append(f"**{author}:**")
            lines.append(content)
            lines.append("")
    
    return "\n".join(lines)


@mcp.tool(
    name="azdo_add_pr_comment",
    annotations={
        "title": "Add PR Comment",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def azdo_add_pr_comment(params: AddPRCommentInput) -> str:
    """Add a comment to a Pull Request.
    
    Can add general comments or inline comments on specific files/lines.
    """
    api = get_client()
    project = get_project(params.project)
    
    # Find PR
    repos = await api.get_repositories(project)
    repo_id = params.repository
    
    if not repo_id:
        for repo in repos:
            try:
                await api.get_pull_request(project, repo["id"], params.pr_id)
                repo_id = repo["id"]
                break
            except:
                continue
    
    if not repo_id:
        return f"Error: PR #{params.pr_id} not found"
    
    result = await api.add_pr_comment(
        project=project,
        repo_id=repo_id,
        pr_id=params.pr_id,
        comment=params.comment,
        file_path=params.file_path,
        line_number=params.line_number
    )
    
    return f"✅ Comment added to PR #{params.pr_id}"


# ============================================================================
# Main
# ============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Azure DevOps MCP Server")
    parser.add_argument("--transport", choices=["stdio", "http"], default="stdio")
    parser.add_argument("--port", type=int, default=8000)
    
    args = parser.parse_args()
    
    if not ORG_URL or not PAT:
        logger.error("Set AZURE_DEVOPS_ORG_URL and AZURE_DEVOPS_PAT environment variables")
        sys.exit(1)
    
    logger.info(f"Starting Azure DevOps MCP Server for {ORG_URL}")
    
    if args.transport == "http":
        mcp.run(transport="streamable_http", port=args.port)
    else:
        mcp.run()
