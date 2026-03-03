# Technology Stack Reference

## Default Stack for Greenfield Projects

When requirements don't specify technology, use these defaults:

- **Backend**: Node.js (NestJS) — fast to start, great ecosystem, JavaScript-aligned teams
- **Frontend**: React — industry standard, widest ecosystem, best hiring pool
- **Cloud**: AWS — broadest service catalog, most documentation and community
- **Database**: PostgreSQL — reliable, powerful SQL, excellent tooling

When the client has a **Microsoft/Azure ecosystem**, switch to: **.NET + React + Azure + PostgreSQL**

When the client is **Java-heavy**: **Spring Boot + React + AWS or Azure + PostgreSQL**

---

## Backend Options

### .NET / C# — Preferred for Microsoft/Enterprise Ecosystems

Best when: Client already runs Azure, has a .NET team, or needs enterprise-grade API patterns.

- **Project structure**: Clean Architecture (Domain → Application → Infrastructure → API, dependencies pointing inward) or Vertical Slice Architecture (feature-organized)
- **API**: ASP.NET Core minimal API or controller-based Web API
- **CQRS**: MediatR for command/query separation — keeps request handling clean
- **Validation**: FluentValidation — fluent rule chains, integrates with ASP.NET model binding
- **ORM (relational)**: Entity Framework Core — code-first migrations, LINQ queries
- **ORM (graph)**: Neo4j.Driver — Cypher sessions, use async client throughout
- **Background processing**: Hangfire (dashboard included), Azure Functions, or Worker Services
- **API documentation**: Swashbuckle — generates OpenAPI from controller attributes
- **Testing**: xUnit + Moq for unit tests; WebApplicationFactory for integration tests

### Java / Spring Boot — Preferred for Large-Scale Enterprise

Best when: Client has Java expertise, regulated industry (banking, insurance), or existing Spring ecosystem.

- **Project structure**: Layered (Controller → Service → Repository) or Hexagonal Architecture
- **API**: @RestController with @Valid for request validation
- **ORM**: Spring Data JPA / Hibernate — repository interfaces, custom @Query for complex SQL
- **Validation**: Jakarta Bean Validation (Hibernate Validator) — @NotNull, @Size, custom constraints
- **Background processing**: Spring Batch for complex batch jobs, @Scheduled for cron jobs, Spring AMQP/Kafka listeners for async
- **API documentation**: SpringDoc OpenAPI — @Operation annotations, auto-generates Swagger UI
- **Testing**: JUnit 5 + Mockito; @SpringBootTest for integration, @MockBean for dependencies

### Node.js / NestJS — Preferred for Rapid Development and Real-Time Features

Best when: JavaScript-heavy team, rapid MVP, real-time features (WebSockets), or microservices with lightweight footprint.

- **Framework**: NestJS (enterprise-grade DI, modules, decorators), Express (lightweight), Fastify (performance-focused)
- **Project structure**: NestJS modules — each feature has its own module with controller + service + repository
- **Validation**: class-validator + class-transformer (native to NestJS DTOs); Zod for runtime type-safe parsing
- **ORM**: Prisma (type-safe, schema-first, excellent migration tooling — preferred), TypeORM, Sequelize
- **Background processing**: BullMQ (Redis-backed queues, supports priorities and retries), AWS Lambda for serverless jobs
- **API documentation**: @nestjs/swagger — @ApiProperty decorators on DTOs auto-generate the spec
- **Testing**: Jest + Supertest for e2e; TestingModule for wiring up DI in unit tests

---

## Frontend Options

### React — PREFERRED, Default Choice

Best when: New project, JS-capable team, need the broadest ecosystem and hiring pool.

- **State management**: Redux Toolkit for complex global state; Zustand for simple/medium state; React Query for server state caching and background refetch
- **Project structure**: Feature-based folders — each feature has its own `components/`, `hooks/`, `api/`, `types/`
- **Routing**: React Router v6 — nested routes, loader/action pattern for data fetching
- **Forms**: React Hook Form + Zod/Yup for schema validation; `Controller` for complex input components
- **HTTP**: Axios with interceptors for auth token injection and global error handling; or fetch + React Query
- **Styling**: Tailwind CSS (utility-first, responsive, preferred); styled-components (CSS-in-JS); CSS Modules (scoped classes)
- **Visualization**: Recharts (charts), D3.js (custom/complex), GoJS (graph/diagram rendering)

### Angular — When Client Requires or Existing Codebase Exists

Best when: Client mandates Angular, large team needing strong conventions, or extending an existing Angular app.

- **State management**: NgRx (actions → reducers → effects → selectors) for complex state; Angular signals + services for simpler cases
- **Module structure**: Core module (singletons: auth service, HTTP interceptors), Shared module (reusable components/pipes), Feature modules (lazy-loaded via loadChildren)
- **HTTP**: HttpClient with centralized interceptors — attach JWT in request, handle 401 in response interceptor
- **Forms**: Reactive Forms (FormGroup + FormControl) for complex validation; Template-driven for simple forms
- **Visualization**: GoJS for graph/diagram rendering; Chart.js or ngx-charts for data visualization
- **Testing**: Jasmine + Karma (built-in) or Jest; TestBed for DI wiring; fakeAsync for async testing

---

## Cloud Platforms

### AWS — PREFERRED, Default Choice

Best when: No client constraint, greenfield project, or need the broadest service catalog.

Key services to name explicitly in architecture docs:
- Compute: EC2, ECS (container), EKS (Kubernetes), Lambda (serverless)
- Storage: S3, EFS
- Databases: RDS (PostgreSQL/MySQL), Aurora (high-availability), DynamoDB (NoSQL)
- Messaging: SQS (queues), SNS (pub/sub), EventBridge (event bus)
- Auth: Cognito (user pools), IAM (service auth)
- Networking: VPC, ALB/NLB, API Gateway, CloudFront (CDN)
- Secrets: Secrets Manager, Parameter Store
- Monitoring: CloudWatch, X-Ray (tracing)

### Azure — For Microsoft-Centric Clients

Best when: Client has Azure AD, existing Azure resources, or Microsoft enterprise agreement.

Key services:
- Compute: App Service, Container Apps, Azure Functions, AKS
- Storage: Blob Storage, Azure Files
- Databases: Azure SQL, PostgreSQL Flexible Server, Cosmos DB
- Messaging: Service Bus (queues + topics), Event Hubs (streaming), Event Grid (routing)
- Auth: Azure AD (B2B/enterprise SSO), Azure AD B2C (customer-facing auth)
- Networking: VNet, Application Gateway, APIM (API Management), Azure CDN
- Secrets: Key Vault
- Monitoring: Application Insights, Log Analytics, Azure Monitor

---

## Databases

### PostgreSQL — PREFERRED for Relational Data

Best for: Complex queries, strong consistency, ACID transactions, team familiarity.
Watch for: Very high write throughput (consider Aurora, Citus, or sharding).

### Neo4j — For Relationship-Heavy Domains

Best for: Knowledge graphs, tag/equipment validation, relationship traversal, network analysis.
When modeling: Think nodes (entities) + typed directional relationships + properties on both.
Avoid when: Domain is simple and tabular — graph overhead isn't justified.

### MongoDB / DynamoDB — Document/NoSQL

Best for: Flexible schemas, event sourcing, high-write throughput, variable document structure.
Avoid when: You need joins or complex multi-document transactions.

### Hybrid (SQL + Neo4j)

Best for: Systems with rich relational data AND deep relationship traversal (e.g., equipment with maintenance records in SQL, tag relationships in Neo4j).
Key challenge: Keeping both stores in sync — use event-driven updates or dual-write with outbox pattern.
