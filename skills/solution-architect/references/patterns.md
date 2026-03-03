# Cloud Services & Coding Patterns Quick Reference

## Cloud Services by Use Case

| Need | AWS | Azure |
|------|-----|-------|
| REST API hosting | ECS, EKS, Lambda, Elastic Beanstalk | App Service, Container Apps |
| Background jobs | Lambda, Step Functions, ECS Tasks | Azure Functions, WebJobs |
| Message queues | SQS, SNS, EventBridge | Service Bus, Storage Queues |
| Event streaming | Kinesis, MSK (Kafka) | Event Hubs |
| Relational data | RDS (PostgreSQL/MySQL), Aurora | Azure SQL, PostgreSQL Flexible |
| Document/NoSQL | DynamoDB, DocumentDB | Cosmos DB |
| File/blob storage | S3 | Blob Storage |
| Caching | ElastiCache (Redis) | Azure Cache for Redis |
| Authentication | Cognito, IAM | Azure AD, Azure AD B2C |
| Secrets | Secrets Manager, Parameter Store | Key Vault |
| Monitoring | CloudWatch, X-Ray | Application Insights, Log Analytics |
| Container registry | ECR | Azure Container Registry |
| API gateway | API Gateway | API Management (APIM) |
| CDN | CloudFront | Azure CDN / Front Door |

---

## .NET / C# Patterns

| Concern | Library / Pattern | Notes |
|---------|-------------------|-------|
| Architecture | Clean Architecture | Domain → Application → Infrastructure → API; dependencies point inward |
| CQRS | MediatR | Commands mutate state, Queries return data; IRequest<T> + IRequestHandler<T> |
| Validation | FluentValidation | AbstractValidator<T>; integrates with ASP.NET model binding pipeline |
| ORM (relational) | Entity Framework Core | Code-first migrations; use IQueryable projections to avoid N+1 |
| ORM (graph) | Neo4j.Driver | AsyncSession for Cypher; map results to domain models manually |
| Background jobs | Hangfire | Recurring + delayed jobs; dashboard at /hangfire |
| API documentation | Swashbuckle | AddSwaggerGen + UseSwaggerUI; annotate with [ProducesResponseType] |
| Testing (unit) | xUnit + Moq | Arrange/Act/Assert; mock IRepository interfaces |
| Testing (integration) | WebApplicationFactory | In-process test server; replace services with fakes via ConfigureTestServices |

---

## Java / Spring Patterns

| Concern | Library / Pattern | Notes |
|---------|-------------------|-------|
| Architecture | Layered or Hexagonal | Controller → Service → Repository; or Ports & Adapters |
| API layer | @RestController | @GetMapping, @PostMapping; @Valid on @RequestBody triggers validation |
| Business logic | @Service | Stateless; @Transactional on methods that span multiple repos |
| Data access | Spring Data JPA | Extend JpaRepository<T, ID>; use @Query for complex JPQL/SQL |
| Validation | Hibernate Validator | @NotNull, @Size, @Pattern; MethodValidationPostProcessor for service-level |
| Background | Spring Batch / @Scheduled | Batch for multi-step jobs; cron expressions on @Scheduled |
| Messaging | Spring AMQP / Spring Kafka | @RabbitListener / @KafkaListener; manual ack for reliability |
| API docs | SpringDoc OpenAPI | @Operation, @Schema on DTOs; UI at /swagger-ui.html |
| Testing | JUnit 5 + Mockito | @SpringBootTest for full context; @MockBean replaces beans in context |

---

## Node.js / NestJS Patterns

| Concern | Library / Pattern | Notes |
|---------|-------------------|-------|
| Architecture | NestJS modules | Feature module = Module + Controller + Service + Repository |
| ORM | Prisma | schema.prisma is source of truth; prisma generate produces typed client |
| Validation | class-validator + DTO | @IsString(), @IsEmail() on DTO; ValidationPipe in main.ts |
| Queue processing | BullMQ | @Processor decorator; Redis-backed; supports priority and retry backoff |
| Auth | Passport.js + JWT | AuthGuard('jwt'); @UseGuards on protected routes |
| API docs | @nestjs/swagger | @ApiProperty on DTO; SwaggerModule.setup() in main.ts |
| Config | @nestjs/config | ConfigService; validate with Joi or class-validator schema |
| Testing | Jest + Supertest | createTestingModule for unit; supertest(app.getHttpServer()) for e2e |

---

## React Patterns

| Concern | Library / Pattern | Notes |
|---------|-------------------|-------|
| Global state | Redux Toolkit | createSlice for reducers; RTK Query for data fetching + caching |
| Server state | React Query | useQuery for reads; useMutation for writes; auto cache invalidation |
| Forms | React Hook Form + Zod | useForm + zodResolver; Controller for Select/DatePicker/custom inputs |
| Routing | React Router v6 | <Outlet> for nested layouts; useLoaderData for route-level data fetching |
| Styling | Tailwind CSS | cn() utility for conditional classes; clsx + tailwind-merge |
| HTTP client | Axios + interceptors | requestInterceptor adds Authorization; responseInterceptor handles 401 refresh |
| Project structure | Feature folders | `src/features/orders/` contains components/, hooks/, api/, types/ |
| Testing | Vitest + Testing Library | renderWithProviders wraps in Redux + Router; use userEvent over fireEvent |

---

## Angular Patterns

| Concern | Library / Pattern | Notes |
|---------|-------------------|-------|
| State | NgRx | Actions → Reducers → Effects (side effects) → Selectors (memoized reads) |
| HTTP | HttpClient + Interceptors | inject(HttpClient); interceptors via withInterceptors() in provideHttpClient() |
| Forms | Reactive Forms | FormBuilder for FormGroup/FormControl; custom AsyncValidatorFn for server checks |
| Lazy loading | loadChildren / loadComponent | Route-level code splitting; preloadingStrategy for UX |
| Auth guard | CanActivateFn | inject(AuthService).isAuthenticated$; redirect to login on false |
| Signals | signal() + computed() | Use for component-local state; combine with toSignal(observable$) |
| Testing | Jest + Testing Library / Angular | TestBed.configureTestingModule; fakeAsync + tick for timer-based tests |
