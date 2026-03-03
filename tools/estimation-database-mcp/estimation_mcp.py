#!/usr/bin/env python3
"""
Estimation Database MCP Server

An MCP server that indexes and searches past project estimates and backlogs
from Excel files and PowerPoint presentations.

Usage:
    # With uvx (recommended)
    uvx estimation-database-mcp --data-dir /path/to/estimates
    
    # Direct Python
    python estimation_mcp.py --data-dir /path/to/estimates
"""

import os
import sys
import json
import hashlib
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from contextlib import asynccontextmanager

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field, ConfigDict

# Configure logging to stderr (required for stdio transport)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stderr
)
logger = logging.getLogger("estimation_mcp")

# ============================================================================
# Configuration
# ============================================================================

DEFAULT_DATA_DIR = os.environ.get("ESTIMATION_DATA_DIR", "./estimates")
INDEX_FILE = ".estimation_index.json"

# ============================================================================
# Data Models
# ============================================================================

class ResponseFormat(str, Enum):
    """Output format for tool responses."""
    MARKDOWN = "markdown"
    JSON = "json"


class ProjectType(str, Enum):
    """Types of projects for filtering."""
    WEB_APP = "web_app"
    MOBILE = "mobile"
    INTEGRATION = "integration"
    DATA_PLATFORM = "data_platform"
    INTERNAL_TOOL = "internal_tool"
    OTHER = "other"


class EstimateRecord(BaseModel):
    """A single estimate record from indexed files."""
    model_config = ConfigDict(extra='allow')
    
    id: str = Field(..., description="Unique identifier for the estimate")
    source_file: str = Field(..., description="Source file path")
    source_type: str = Field(..., description="File type (xlsx, pptx)")
    project_name: str = Field(default="Unknown", description="Project name")
    client: str = Field(default="Unknown", description="Client name")
    date: Optional[str] = Field(default=None, description="Estimate date")
    
    # Estimate metrics
    total_hours: Optional[float] = Field(default=None, description="Total estimated hours")
    total_cost: Optional[float] = Field(default=None, description="Total estimated cost")
    duration_weeks: Optional[float] = Field(default=None, description="Project duration in weeks")
    team_size: Optional[int] = Field(default=None, description="Team size")
    
    # Scope metrics
    screen_count: Optional[int] = Field(default=None, description="Number of screens")
    feature_count: Optional[int] = Field(default=None, description="Number of features")
    integration_count: Optional[int] = Field(default=None, description="Number of integrations")
    
    # Categorization
    project_type: Optional[str] = Field(default=None, description="Type of project")
    technologies: List[str] = Field(default_factory=list, description="Technologies used")
    tags: List[str] = Field(default_factory=list, description="Tags for searching")
    
    # Content
    summary: str = Field(default="", description="Project summary")
    features: List[str] = Field(default_factory=list, description="List of features")
    assumptions: List[str] = Field(default_factory=list, description="Key assumptions")
    risks: List[str] = Field(default_factory=list, description="Identified risks")
    
    # Raw content for full-text search
    raw_content: str = Field(default="", description="Raw extracted text for search")


class EstimationIndex(BaseModel):
    """Index of all estimates in the database."""
    model_config = ConfigDict(extra='allow')
    
    last_updated: str = Field(default_factory=lambda: datetime.now().isoformat())
    data_dir: str = Field(..., description="Data directory path")
    file_count: int = Field(default=0, description="Number of indexed files")
    estimates: List[EstimateRecord] = Field(default_factory=list)


# ============================================================================
# Input Models for Tools
# ============================================================================

class IndexEstimatesInput(BaseModel):
    """Input for indexing estimates."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    force_reindex: bool = Field(
        default=False,
        description="Force re-indexing of all files even if already indexed"
    )


class SearchEstimatesInput(BaseModel):
    """Input for searching estimates."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    query: str = Field(
        ...,
        description="Search query (matches project name, client, features, tags, content)",
        min_length=1,
        max_length=500
    )
    project_type: Optional[ProjectType] = Field(
        default=None,
        description="Filter by project type"
    )
    min_hours: Optional[float] = Field(
        default=None,
        description="Minimum total hours",
        ge=0
    )
    max_hours: Optional[float] = Field(
        default=None,
        description="Maximum total hours",
        ge=0
    )
    technologies: Optional[List[str]] = Field(
        default=None,
        description="Filter by technologies (any match)"
    )
    limit: int = Field(
        default=10,
        description="Maximum results to return",
        ge=1,
        le=50
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' or 'json'"
    )


class GetEstimateInput(BaseModel):
    """Input for getting a specific estimate."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    estimate_id: str = Field(
        ...,
        description="Estimate ID to retrieve",
        min_length=1
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' or 'json'"
    )


class FindSimilarInput(BaseModel):
    """Input for finding similar projects."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    screen_count: Optional[int] = Field(
        default=None,
        description="Number of screens in the new project",
        ge=0
    )
    integration_count: Optional[int] = Field(
        default=None,
        description="Number of integrations",
        ge=0
    )
    project_type: Optional[ProjectType] = Field(
        default=None,
        description="Type of project"
    )
    technologies: Optional[List[str]] = Field(
        default=None,
        description="Technologies to be used"
    )
    description: Optional[str] = Field(
        default=None,
        description="Brief description of the new project",
        max_length=1000
    )
    limit: int = Field(
        default=5,
        description="Number of similar projects to return",
        ge=1,
        le=20
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' or 'json'"
    )


class ListEstimatesInput(BaseModel):
    """Input for listing all estimates."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    sort_by: str = Field(
        default="date",
        description="Sort by: 'date', 'hours', 'cost', 'name'",
        pattern="^(date|hours|cost|name)$"
    )
    ascending: bool = Field(
        default=False,
        description="Sort in ascending order"
    )
    limit: int = Field(
        default=20,
        description="Maximum results to return",
        ge=1,
        le=100
    )
    offset: int = Field(
        default=0,
        description="Offset for pagination",
        ge=0
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' or 'json'"
    )


class GetStatisticsInput(BaseModel):
    """Input for getting estimation statistics."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    group_by: Optional[str] = Field(
        default=None,
        description="Group statistics by: 'project_type', 'client', 'year'",
        pattern="^(project_type|client|year)?$"
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' or 'json'"
    )


# ============================================================================
# File Parsing Functions
# ============================================================================

def parse_excel_estimate(file_path: Path) -> EstimateRecord:
    """Parse an Excel file containing estimate data."""
    try:
        import pandas as pd
        import openpyxl
    except ImportError:
        logger.error("pandas and openpyxl required for Excel parsing")
        raise ImportError("Install pandas and openpyxl: pip install pandas openpyxl")
    
    file_id = hashlib.md5(str(file_path).encode()).hexdigest()[:12]
    
    record = EstimateRecord(
        id=file_id,
        source_file=str(file_path),
        source_type="xlsx",
        project_name=file_path.stem
    )
    
    raw_content_parts = []
    
    try:
        # Read all sheets
        xlsx = pd.ExcelFile(file_path)
        
        for sheet_name in xlsx.sheet_names:
            df = pd.read_excel(xlsx, sheet_name=sheet_name, header=None)
            
            # Convert to string for raw content
            sheet_text = df.to_string()
            raw_content_parts.append(f"=== {sheet_name} ===\n{sheet_text}")
            
            # Try to extract structured data
            _extract_excel_metrics(df, record, sheet_name.lower())
        
        record.raw_content = "\n\n".join(raw_content_parts)
        
        # Generate tags from content
        record.tags = _generate_tags(record.raw_content)
        
    except Exception as e:
        logger.warning(f"Error parsing Excel {file_path}: {e}")
        record.raw_content = f"Error parsing file: {e}"
    
    return record


def _extract_excel_metrics(df: 'pd.DataFrame', record: EstimateRecord, sheet_name: str):
    """Extract metrics from Excel dataframe."""
    import pandas as pd
    
    # Convert to lowercase string representation for searching
    df_str = df.astype(str).apply(lambda x: x.str.lower())
    
    # Look for common patterns
    for idx, row in df.iterrows():
        for col_idx, cell in enumerate(row):
            if pd.isna(cell):
                continue
            
            cell_str = str(cell).lower()
            
            # Try to get value from next column
            next_val = None
            if col_idx + 1 < len(row):
                next_val = row.iloc[col_idx + 1]
                if pd.notna(next_val):
                    try:
                        next_val = float(next_val)
                    except (ValueError, TypeError):
                        next_val = str(next_val)
            
            # Extract metrics based on keywords
            if any(kw in cell_str for kw in ['total hours', 'effort', 'часы', 'трудозатраты']):
                if isinstance(next_val, (int, float)):
                    record.total_hours = next_val
            
            elif any(kw in cell_str for kw in ['total cost', 'budget', 'стоимость', 'бюджет']):
                if isinstance(next_val, (int, float)):
                    record.total_cost = next_val
            
            elif any(kw in cell_str for kw in ['screens', 'экраны', 'pages', 'страницы']):
                if isinstance(next_val, (int, float)):
                    record.screen_count = int(next_val)
            
            elif any(kw in cell_str for kw in ['client', 'заказчик', 'клиент']):
                if isinstance(next_val, str) and next_val.strip():
                    record.client = next_val.strip()
            
            elif any(kw in cell_str for kw in ['project', 'проект', 'название']):
                if isinstance(next_val, str) and next_val.strip():
                    record.project_name = next_val.strip()
            
            elif any(kw in cell_str for kw in ['duration', 'weeks', 'срок', 'недели']):
                if isinstance(next_val, (int, float)):
                    record.duration_weeks = next_val
            
            elif any(kw in cell_str for kw in ['team', 'команда', 'resources']):
                if isinstance(next_val, (int, float)):
                    record.team_size = int(next_val)
            
            elif any(kw in cell_str for kw in ['integration', 'интеграци']):
                if isinstance(next_val, (int, float)):
                    record.integration_count = int(next_val)


def parse_powerpoint_estimate(file_path: Path) -> EstimateRecord:
    """Parse a PowerPoint file containing estimate data."""
    try:
        from pptx import Presentation
        from pptx.util import Inches
    except ImportError:
        logger.error("python-pptx required for PowerPoint parsing")
        raise ImportError("Install python-pptx: pip install python-pptx")
    
    file_id = hashlib.md5(str(file_path).encode()).hexdigest()[:12]
    
    record = EstimateRecord(
        id=file_id,
        source_file=str(file_path),
        source_type="pptx",
        project_name=file_path.stem
    )
    
    raw_content_parts = []
    features = []
    
    try:
        prs = Presentation(file_path)
        
        for slide_num, slide in enumerate(prs.slides, 1):
            slide_text_parts = [f"=== Slide {slide_num} ==="]
            
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    text = shape.text.strip()
                    slide_text_parts.append(text)
                    
                    # Try to extract structured info from slide content
                    _extract_pptx_content(text, record, features)
                
                # Handle tables
                if shape.has_table:
                    table_text = _extract_table_text(shape.table)
                    slide_text_parts.append(table_text)
            
            raw_content_parts.append("\n".join(slide_text_parts))
        
        record.raw_content = "\n\n".join(raw_content_parts)
        record.features = features[:20]  # Limit to 20 features
        record.tags = _generate_tags(record.raw_content)
        
    except Exception as e:
        logger.warning(f"Error parsing PowerPoint {file_path}: {e}")
        record.raw_content = f"Error parsing file: {e}"
    
    return record


def _extract_pptx_content(text: str, record: EstimateRecord, features: List[str]):
    """Extract structured content from PowerPoint text."""
    text_lower = text.lower()
    lines = text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Look for bullet points as features
        if line.startswith(('•', '-', '*', '–')) and len(line) > 5:
            feature = line.lstrip('•-*– ').strip()
            if feature and feature not in features:
                features.append(feature)
        
        # Look for metrics in format "Label: Value"
        if ':' in line:
            parts = line.split(':', 1)
            if len(parts) == 2:
                label = parts[0].lower().strip()
                value = parts[1].strip()
                
                try:
                    num_value = float(value.replace(',', '').replace('$', '').replace('€', ''))
                except ValueError:
                    num_value = None
                
                if any(kw in label for kw in ['hours', 'effort', 'часы']):
                    if num_value:
                        record.total_hours = num_value
                elif any(kw in label for kw in ['cost', 'budget', 'price', 'стоимость']):
                    if num_value:
                        record.total_cost = num_value
                elif any(kw in label for kw in ['screens', 'pages', 'экраны']):
                    if num_value:
                        record.screen_count = int(num_value)
                elif any(kw in label for kw in ['client', 'customer', 'заказчик']):
                    if value:
                        record.client = value


def _extract_table_text(table) -> str:
    """Extract text from PowerPoint table."""
    rows = []
    for row in table.rows:
        cells = [cell.text.strip() for cell in row.cells]
        rows.append(" | ".join(cells))
    return "\n".join(rows)


def _generate_tags(content: str) -> List[str]:
    """Generate searchable tags from content."""
    content_lower = content.lower()
    tags = []
    
    # Technology keywords
    tech_keywords = {
        'react': 'React', 'angular': 'Angular', 'vue': 'Vue',
        '.net': '.NET', 'dotnet': '.NET', 'c#': 'C#',
        'python': 'Python', 'java': 'Java', 'node': 'Node.js',
        'azure': 'Azure', 'aws': 'AWS', 'gcp': 'GCP',
        'sql': 'SQL', 'postgresql': 'PostgreSQL', 'mongodb': 'MongoDB',
        'docker': 'Docker', 'kubernetes': 'Kubernetes',
        'api': 'API', 'rest': 'REST', 'graphql': 'GraphQL',
        'mobile': 'Mobile', 'ios': 'iOS', 'android': 'Android',
        'sharepoint': 'SharePoint', 'dynamics': 'Dynamics',
        'sap': 'SAP', 'salesforce': 'Salesforce',
        'power bi': 'Power BI', 'tableau': 'Tableau'
    }
    
    for keyword, tag in tech_keywords.items():
        if keyword in content_lower:
            tags.append(tag)
    
    # Project type keywords
    type_keywords = {
        'e-commerce': 'E-Commerce', 'ecommerce': 'E-Commerce',
        'dashboard': 'Dashboard', 'analytics': 'Analytics',
        'crm': 'CRM', 'erp': 'ERP', 'hrm': 'HRM',
        'portal': 'Portal', 'intranet': 'Intranet',
        'migration': 'Migration', 'integration': 'Integration',
        'mobile app': 'Mobile App', 'web app': 'Web App'
    }
    
    for keyword, tag in type_keywords.items():
        if keyword in content_lower:
            tags.append(tag)
    
    return list(set(tags))[:15]  # Deduplicate and limit


# ============================================================================
# Index Management
# ============================================================================

class EstimationDatabase:
    """Manages the estimation database and index."""
    
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.index_path = self.data_dir / INDEX_FILE
        self.index: Optional[EstimationIndex] = None
    
    def load_index(self) -> EstimationIndex:
        """Load existing index or create new one."""
        if self.index_path.exists():
            try:
                with open(self.index_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.index = EstimationIndex(**data)
                    logger.info(f"Loaded index with {len(self.index.estimates)} estimates")
            except Exception as e:
                logger.warning(f"Error loading index: {e}, creating new")
                self.index = EstimationIndex(data_dir=str(self.data_dir))
        else:
            self.index = EstimationIndex(data_dir=str(self.data_dir))
        
        return self.index
    
    def save_index(self):
        """Save index to disk."""
        if self.index:
            self.data_dir.mkdir(parents=True, exist_ok=True)
            with open(self.index_path, 'w', encoding='utf-8') as f:
                json.dump(self.index.model_dump(), f, indent=2, ensure_ascii=False)
            logger.info(f"Saved index with {len(self.index.estimates)} estimates")
    
    def index_files(self, force: bool = False) -> Dict[str, Any]:
        """Index all Excel and PowerPoint files in data directory."""
        if not self.index:
            self.load_index()
        
        # Get existing file hashes
        existing_ids = {e.id for e in self.index.estimates} if not force else set()
        
        # Find files to index
        files_to_index = []
        for pattern in ['**/*.xlsx', '**/*.xls', '**/*.pptx']:
            files_to_index.extend(self.data_dir.glob(pattern))
        
        # Filter out temp files and index
        files_to_index = [
            f for f in files_to_index 
            if not f.name.startswith(('~', '.')) and INDEX_FILE not in str(f)
        ]
        
        indexed = 0
        skipped = 0
        errors = []
        
        new_estimates = [] if force else list(self.index.estimates)
        
        for file_path in files_to_index:
            file_id = hashlib.md5(str(file_path).encode()).hexdigest()[:12]
            
            if file_id in existing_ids and not force:
                skipped += 1
                continue
            
            try:
                if file_path.suffix.lower() in ['.xlsx', '.xls']:
                    record = parse_excel_estimate(file_path)
                elif file_path.suffix.lower() == '.pptx':
                    record = parse_powerpoint_estimate(file_path)
                else:
                    continue
                
                # Remove old version if exists
                new_estimates = [e for e in new_estimates if e.id != record.id]
                new_estimates.append(record)
                indexed += 1
                logger.info(f"Indexed: {file_path.name}")
                
            except Exception as e:
                errors.append(f"{file_path.name}: {str(e)}")
                logger.error(f"Error indexing {file_path}: {e}")
        
        self.index.estimates = new_estimates
        self.index.file_count = len(new_estimates)
        self.index.last_updated = datetime.now().isoformat()
        self.save_index()
        
        return {
            "indexed": indexed,
            "skipped": skipped,
            "total": len(new_estimates),
            "errors": errors
        }
    
    def search(self, query: str, **filters) -> List[EstimateRecord]:
        """Search estimates by query and filters."""
        if not self.index:
            self.load_index()
        
        query_lower = query.lower()
        results = []
        
        for estimate in self.index.estimates:
            # Text search
            searchable = " ".join([
                estimate.project_name,
                estimate.client,
                estimate.summary,
                estimate.raw_content,
                " ".join(estimate.features),
                " ".join(estimate.tags)
            ]).lower()
            
            if query_lower not in searchable:
                continue
            
            # Apply filters
            if filters.get('project_type') and estimate.project_type != filters['project_type']:
                continue
            
            if filters.get('min_hours') and (estimate.total_hours or 0) < filters['min_hours']:
                continue
            
            if filters.get('max_hours') and (estimate.total_hours or float('inf')) > filters['max_hours']:
                continue
            
            if filters.get('technologies'):
                if not any(t.lower() in [tag.lower() for tag in estimate.tags] 
                          for t in filters['technologies']):
                    continue
            
            results.append(estimate)
        
        return results
    
    def get_by_id(self, estimate_id: str) -> Optional[EstimateRecord]:
        """Get estimate by ID."""
        if not self.index:
            self.load_index()
        
        for estimate in self.index.estimates:
            if estimate.id == estimate_id:
                return estimate
        return None
    
    def find_similar(self, **criteria) -> List[tuple[EstimateRecord, float]]:
        """Find similar projects based on criteria."""
        if not self.index:
            self.load_index()
        
        scored_results = []
        
        for estimate in self.index.estimates:
            score = 0.0
            
            # Score by screen count similarity
            if criteria.get('screen_count') and estimate.screen_count:
                diff = abs(criteria['screen_count'] - estimate.screen_count)
                score += max(0, 10 - diff) / 10
            
            # Score by integration count similarity
            if criteria.get('integration_count') and estimate.integration_count:
                diff = abs(criteria['integration_count'] - estimate.integration_count)
                score += max(0, 5 - diff) / 5
            
            # Score by project type match
            if criteria.get('project_type') and estimate.project_type:
                if criteria['project_type'] == estimate.project_type:
                    score += 1.0
            
            # Score by technology overlap
            if criteria.get('technologies') and estimate.tags:
                overlap = len(set(t.lower() for t in criteria['technologies']) & 
                            set(t.lower() for t in estimate.tags))
                score += overlap * 0.5
            
            # Score by description similarity (simple keyword match)
            if criteria.get('description') and estimate.raw_content:
                desc_words = set(criteria['description'].lower().split())
                content_words = set(estimate.raw_content.lower().split())
                overlap = len(desc_words & content_words)
                score += min(overlap / 10, 1.0)
            
            if score > 0:
                scored_results.append((estimate, score))
        
        # Sort by score descending
        scored_results.sort(key=lambda x: x[1], reverse=True)
        return scored_results
    
    def get_statistics(self, group_by: Optional[str] = None) -> Dict[str, Any]:
        """Calculate statistics across all estimates."""
        if not self.index:
            self.load_index()
        
        estimates = self.index.estimates
        
        # Calculate overall stats
        hours = [e.total_hours for e in estimates if e.total_hours]
        costs = [e.total_cost for e in estimates if e.total_cost]
        screens = [e.screen_count for e in estimates if e.screen_count]
        
        stats = {
            "total_estimates": len(estimates),
            "hours": {
                "count": len(hours),
                "min": min(hours) if hours else None,
                "max": max(hours) if hours else None,
                "avg": sum(hours) / len(hours) if hours else None,
                "median": sorted(hours)[len(hours)//2] if hours else None
            },
            "cost": {
                "count": len(costs),
                "min": min(costs) if costs else None,
                "max": max(costs) if costs else None,
                "avg": sum(costs) / len(costs) if costs else None
            },
            "screens": {
                "count": len(screens),
                "min": min(screens) if screens else None,
                "max": max(screens) if screens else None,
                "avg": sum(screens) / len(screens) if screens else None
            }
        }
        
        # Group statistics
        if group_by == "project_type":
            grouped = {}
            for e in estimates:
                key = e.project_type or "unknown"
                if key not in grouped:
                    grouped[key] = {"count": 0, "total_hours": 0}
                grouped[key]["count"] += 1
                if e.total_hours:
                    grouped[key]["total_hours"] += e.total_hours
            stats["by_project_type"] = grouped
        
        elif group_by == "client":
            grouped = {}
            for e in estimates:
                key = e.client or "unknown"
                if key not in grouped:
                    grouped[key] = {"count": 0, "total_hours": 0}
                grouped[key]["count"] += 1
                if e.total_hours:
                    grouped[key]["total_hours"] += e.total_hours
            stats["by_client"] = grouped
        
        elif group_by == "year":
            grouped = {}
            for e in estimates:
                # Try to extract year from date or filename
                year = "unknown"
                if e.date:
                    try:
                        year = e.date[:4]
                    except:
                        pass
                if key not in grouped:
                    grouped[year] = {"count": 0, "total_hours": 0}
                grouped[year]["count"] += 1
                if e.total_hours:
                    grouped[year]["total_hours"] += e.total_hours
            stats["by_year"] = grouped
        
        return stats


# ============================================================================
# MCP Server Setup
# ============================================================================

# Global database instance
db: Optional[EstimationDatabase] = None


@asynccontextmanager
async def app_lifespan():
    """Initialize database on startup."""
    global db
    data_dir = os.environ.get("ESTIMATION_DATA_DIR", DEFAULT_DATA_DIR)
    db = EstimationDatabase(data_dir)
    db.load_index()
    logger.info(f"Estimation MCP initialized with data dir: {data_dir}")
    yield {"db": db}


# Initialize MCP server
mcp = FastMCP("estimation_mcp", lifespan=app_lifespan)


# ============================================================================
# Tool Implementations
# ============================================================================

@mcp.tool(
    name="estimation_index_files",
    annotations={
        "title": "Index Estimate Files",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def estimation_index_files(params: IndexEstimatesInput) -> str:
    """Index all Excel and PowerPoint files in the data directory.
    
    Scans for .xlsx, .xls, and .pptx files and extracts estimate data
    including project name, hours, cost, features, and searchable content.
    
    Args:
        params: IndexEstimatesInput with force_reindex option
    
    Returns:
        Summary of indexing results
    """
    global db
    if not db:
        return "Error: Database not initialized"
    
    result = db.index_files(force=params.force_reindex)
    
    return f"""## Indexing Complete

- **Newly indexed:** {result['indexed']} files
- **Skipped (unchanged):** {result['skipped']} files
- **Total in database:** {result['total']} estimates

{f"### Errors ({len(result['errors'])})" if result['errors'] else ""}
{chr(10).join(f"- {e}" for e in result['errors']) if result['errors'] else ""}
"""


@mcp.tool(
    name="estimation_search",
    annotations={
        "title": "Search Estimates",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def estimation_search(params: SearchEstimatesInput) -> str:
    """Search past estimates by query and filters.
    
    Searches project names, clients, features, tags, and raw content.
    Can filter by project type, hour range, and technologies.
    
    Args:
        params: SearchEstimatesInput with query and optional filters
    
    Returns:
        List of matching estimates with key metrics
    """
    global db
    if not db:
        return "Error: Database not initialized"
    
    results = db.search(
        query=params.query,
        project_type=params.project_type.value if params.project_type else None,
        min_hours=params.min_hours,
        max_hours=params.max_hours,
        technologies=params.technologies
    )[:params.limit]
    
    if params.response_format == ResponseFormat.JSON:
        return json.dumps([r.model_dump(exclude={'raw_content'}) for r in results], indent=2)
    
    if not results:
        return f"No estimates found matching '{params.query}'"
    
    lines = [f"## Search Results for '{params.query}'", f"Found {len(results)} matches:", ""]
    
    for r in results:
        lines.append(f"### {r.project_name} (ID: {r.id})")
        lines.append(f"- **Client:** {r.client}")
        if r.total_hours:
            lines.append(f"- **Hours:** {r.total_hours:,.0f}")
        if r.total_cost:
            lines.append(f"- **Cost:** ${r.total_cost:,.0f}")
        if r.screen_count:
            lines.append(f"- **Screens:** {r.screen_count}")
        if r.tags:
            lines.append(f"- **Tags:** {', '.join(r.tags[:5])}")
        lines.append(f"- **Source:** {r.source_file}")
        lines.append("")
    
    return "\n".join(lines)


@mcp.tool(
    name="estimation_get",
    annotations={
        "title": "Get Estimate Details",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def estimation_get(params: GetEstimateInput) -> str:
    """Get full details of a specific estimate by ID.
    
    Returns all available information including features, assumptions,
    and full extracted content.
    
    Args:
        params: GetEstimateInput with estimate_id
    
    Returns:
        Detailed estimate information
    """
    global db
    if not db:
        return "Error: Database not initialized"
    
    estimate = db.get_by_id(params.estimate_id)
    
    if not estimate:
        return f"Error: Estimate with ID '{params.estimate_id}' not found"
    
    if params.response_format == ResponseFormat.JSON:
        return json.dumps(estimate.model_dump(), indent=2)
    
    lines = [
        f"# {estimate.project_name}",
        "",
        f"**ID:** {estimate.id}",
        f"**Client:** {estimate.client}",
        f"**Source:** {estimate.source_file} ({estimate.source_type})",
        ""
    ]
    
    if any([estimate.total_hours, estimate.total_cost, estimate.duration_weeks, estimate.team_size]):
        lines.append("## Estimate Metrics")
        if estimate.total_hours:
            lines.append(f"- **Total Hours:** {estimate.total_hours:,.0f}")
        if estimate.total_cost:
            lines.append(f"- **Total Cost:** ${estimate.total_cost:,.0f}")
        if estimate.duration_weeks:
            lines.append(f"- **Duration:** {estimate.duration_weeks} weeks")
        if estimate.team_size:
            lines.append(f"- **Team Size:** {estimate.team_size}")
        lines.append("")
    
    if any([estimate.screen_count, estimate.feature_count, estimate.integration_count]):
        lines.append("## Scope Metrics")
        if estimate.screen_count:
            lines.append(f"- **Screens:** {estimate.screen_count}")
        if estimate.feature_count:
            lines.append(f"- **Features:** {estimate.feature_count}")
        if estimate.integration_count:
            lines.append(f"- **Integrations:** {estimate.integration_count}")
        lines.append("")
    
    if estimate.features:
        lines.append("## Features")
        for f in estimate.features[:15]:
            lines.append(f"- {f}")
        lines.append("")
    
    if estimate.tags:
        lines.append(f"## Tags")
        lines.append(", ".join(estimate.tags))
        lines.append("")
    
    return "\n".join(lines)


@mcp.tool(
    name="estimation_find_similar",
    annotations={
        "title": "Find Similar Projects",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def estimation_find_similar(params: FindSimilarInput) -> str:
    """Find similar past projects for estimation reference.
    
    Matches by screen count, integrations, project type, technologies,
    and description keywords to find comparable historical estimates.
    
    Args:
        params: FindSimilarInput with project characteristics
    
    Returns:
        List of similar projects with similarity scores
    """
    global db
    if not db:
        return "Error: Database not initialized"
    
    results = db.find_similar(
        screen_count=params.screen_count,
        integration_count=params.integration_count,
        project_type=params.project_type.value if params.project_type else None,
        technologies=params.technologies,
        description=params.description
    )[:params.limit]
    
    if params.response_format == ResponseFormat.JSON:
        return json.dumps([
            {"estimate": r[0].model_dump(exclude={'raw_content'}), "score": r[1]}
            for r in results
        ], indent=2)
    
    if not results:
        return "No similar projects found. Try adjusting your criteria."
    
    lines = ["## Similar Projects", ""]
    
    for estimate, score in results:
        lines.append(f"### {estimate.project_name} (Score: {score:.2f})")
        lines.append(f"- **Client:** {estimate.client}")
        if estimate.total_hours:
            lines.append(f"- **Hours:** {estimate.total_hours:,.0f}")
        if estimate.total_cost:
            lines.append(f"- **Cost:** ${estimate.total_cost:,.0f}")
        if estimate.screen_count:
            lines.append(f"- **Screens:** {estimate.screen_count}")
        if estimate.integration_count:
            lines.append(f"- **Integrations:** {estimate.integration_count}")
        if estimate.tags:
            lines.append(f"- **Technologies:** {', '.join(estimate.tags[:5])}")
        lines.append(f"- **ID:** {estimate.id}")
        lines.append("")
    
    # Calculate reference range
    hours_list = [r[0].total_hours for r in results if r[0].total_hours]
    if hours_list:
        lines.append("## Reference Range")
        lines.append(f"- **Hours:** {min(hours_list):,.0f} - {max(hours_list):,.0f}")
        lines.append(f"- **Average:** {sum(hours_list)/len(hours_list):,.0f}")
    
    return "\n".join(lines)


@mcp.tool(
    name="estimation_list",
    annotations={
        "title": "List All Estimates",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def estimation_list(params: ListEstimatesInput) -> str:
    """List all estimates in the database with sorting and pagination.
    
    Args:
        params: ListEstimatesInput with sort and pagination options
    
    Returns:
        Paginated list of estimates
    """
    global db
    if not db:
        return "Error: Database not initialized"
    
    if not db.index:
        db.load_index()
    
    estimates = list(db.index.estimates)
    
    # Sort
    sort_key = {
        'date': lambda e: e.date or '',
        'hours': lambda e: e.total_hours or 0,
        'cost': lambda e: e.total_cost or 0,
        'name': lambda e: e.project_name.lower()
    }.get(params.sort_by, lambda e: e.date or '')
    
    estimates.sort(key=sort_key, reverse=not params.ascending)
    
    # Paginate
    total = len(estimates)
    estimates = estimates[params.offset:params.offset + params.limit]
    
    if params.response_format == ResponseFormat.JSON:
        return json.dumps({
            "total": total,
            "offset": params.offset,
            "count": len(estimates),
            "has_more": total > params.offset + len(estimates),
            "estimates": [e.model_dump(exclude={'raw_content'}) for e in estimates]
        }, indent=2)
    
    lines = [
        f"## Estimates ({params.offset + 1}-{params.offset + len(estimates)} of {total})",
        ""
    ]
    
    for e in estimates:
        hours_str = f"{e.total_hours:,.0f}h" if e.total_hours else "N/A"
        lines.append(f"- **{e.project_name}** ({e.client}) — {hours_str} — ID: {e.id}")
    
    if total > params.offset + len(estimates):
        lines.append(f"\n*Use offset={params.offset + params.limit} for next page*")
    
    return "\n".join(lines)


@mcp.tool(
    name="estimation_statistics",
    annotations={
        "title": "Get Estimation Statistics",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def estimation_statistics(params: GetStatisticsInput) -> str:
    """Get aggregate statistics across all estimates.
    
    Provides min/max/avg for hours, cost, and screens.
    Can group by project type, client, or year.
    
    Args:
        params: GetStatisticsInput with optional group_by
    
    Returns:
        Statistical summary of estimates
    """
    global db
    if not db:
        return "Error: Database not initialized"
    
    stats = db.get_statistics(group_by=params.group_by)
    
    if params.response_format == ResponseFormat.JSON:
        return json.dumps(stats, indent=2)
    
    lines = [
        "## Estimation Statistics",
        "",
        f"**Total Estimates:** {stats['total_estimates']}",
        ""
    ]
    
    if stats['hours']['count']:
        lines.append("### Hours")
        lines.append(f"- **Range:** {stats['hours']['min']:,.0f} - {stats['hours']['max']:,.0f}")
        lines.append(f"- **Average:** {stats['hours']['avg']:,.0f}")
        lines.append(f"- **Median:** {stats['hours']['median']:,.0f}")
        lines.append("")
    
    if stats['cost']['count']:
        lines.append("### Cost")
        lines.append(f"- **Range:** ${stats['cost']['min']:,.0f} - ${stats['cost']['max']:,.0f}")
        lines.append(f"- **Average:** ${stats['cost']['avg']:,.0f}")
        lines.append("")
    
    if stats['screens']['count']:
        lines.append("### Screens")
        lines.append(f"- **Range:** {stats['screens']['min']} - {stats['screens']['max']}")
        lines.append(f"- **Average:** {stats['screens']['avg']:.1f}")
        lines.append("")
    
    # Grouped stats
    for group_key in ['by_project_type', 'by_client', 'by_year']:
        if group_key in stats:
            lines.append(f"### By {group_key.replace('by_', '').replace('_', ' ').title()}")
            for key, data in sorted(stats[group_key].items(), key=lambda x: -x[1]['count']):
                lines.append(f"- **{key}:** {data['count']} projects, {data['total_hours']:,.0f}h total")
            lines.append("")
    
    return "\n".join(lines)


# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Estimation Database MCP Server")
    parser.add_argument(
        "--data-dir",
        default=DEFAULT_DATA_DIR,
        help="Directory containing estimate files (Excel, PowerPoint)"
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "http"],
        default="stdio",
        help="Transport type"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for HTTP transport"
    )
    
    args = parser.parse_args()
    
    # Set data directory via environment
    os.environ["ESTIMATION_DATA_DIR"] = args.data_dir
    
    if args.transport == "http":
        mcp.run(transport="streamable_http", port=args.port)
    else:
        mcp.run()
