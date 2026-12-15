# **GateFlow – Phase 0: Project Planning & Architecture**

Phase 0

Planning & Design

Python + FastAPI

Excellent! We're going to approach GateFlow as an actual backend engineering project, not just a tutorial application.

Our goal is to build a custom API Gateway that can sit in front of multiple independent backend services and centrally manage their traffic, authentication, rate limits, and performance.

**Our selected technology decisions are fixed for this project:**

| Component            | Decision                  |
| -------------------- | ------------------------- |
| Architecture         | Separate FastAPI services |
| Gateway              | FastAPI                   |
| Language             | Python 3.12+              |
| Database             | PostgreSQL                |
| Cache / Rate limiter | Redis                     |
| ORM                  | SQLAlchemy 2.0            |
| Database migrations  | Alembic                   |
| HTTP communication   | HTTPX                     |
| Deployment           | Docker Compose            |
| Testing              | Pytest                    |
| Monitoring           | Prometheus + Grafana      |

## **Phase 0 objectives**

By the end of this phase, we'll have:

1. A clearly defined project scope.
2. Functional and non-functional requirements.
3. System architecture.
4. Request lifecycle design.
5. Database entity design.
6. API endpoint specifications.
7. A development milestone plan.

We won't write application code yet. First, we need to understand exactly what we're building.

# **Step 1 – Understand the problem we're solving**

## **1.1 The problem**

Imagine a company has three backend services:

- User Service
- Product Service
- Order Service

Each service runs independently.

Without an API Gateway, the frontend must communicate with all three services directly.

[API Gateway pattern : Why? When to use ? | by Abhinav Vinci | Medium](https://images.openai.com/static-rsc-4/oDQRfwdnrc-AL22frUXyANDiy6qAeveCfAZY57MrNHRf0ITSfgcKumD66P0bEJDNB_czNYyHO3JAnP1JvtaN3JeVAQkhF0xIFhuULgeLqZYYTGZzHiWVJj3gHXh3lIncjdknSeBtr_7P9WuhX76lEPzvPZtfNwNYaeDpJUiNLDo?purpose=inline)

[medium.com](https://medium.com/%40vinciabhinav7/api-gateway-pattern-why-when-to-use-fcd77e5b057e?utm_source=chatgpt.com)

This creates several engineering problems:

| Problem                    | Explanation                                           |
| -------------------------- | ----------------------------------------------------- |
| Authentication duplication | Every service implements authentication separately.   |
| Rate limiting              | Each service needs its own traffic restrictions.      |
| Service exposure           | Internal backend services may be directly accessible. |
| Monitoring                 | Logs and metrics are distributed across services.     |
| Client complexity          | Frontend needs to know multiple service addresses.    |

## **1.2 Our solution**

We'll introduce GateFlow between the client and backend services.

[What is an API Gateway and Why is it Useful?](https://images.openai.com/static-rsc-4/Q2kn3Mu2LVo2xcBGIJ8AbGB9PYnTzQBN59aadTi8Hr0WBKbIHkQgSgU0sTL43oWbK5K2sc3mgOspWBWDMAMgq_CBbuNgVtD5yhT1TvKVOd45m0I3whnTH_aHQ5OVjxoyqCqisrm0SrWE0yUDjULPDMXZQNCwUpBQOppFA5diTJM?purpose=inline)

[freecodecamp.org](https://www.freecodecamp.org/news/what-are-api-gateways/?utm_source=chatgpt.com)

Now all incoming traffic passes through GateFlow.

For example:

```
GET /api/users/10
GET /api/products
POST /api/orders
```

GateFlow determines which service receives each request.

The gateway also performs centralized security checks, traffic management, and monitoring.

**Important architectural decision:** GateFlow will be an independent application. The User, Product, and Order services will remain independent applications too.

# **Step 2 – Define project requirements**

In software engineering, requirements describe what a system must do and the conditions under which it must operate.

We divide them into two categories.

## **2.1 Functional requirements**

These describe the actual features of GateFlow.

| ID    | Requirement                              | Priority |
| ----- | ---------------------------------------- | -------- |
| FR-01 | Route requests to registered services    | Critical |
| FR-02 | Support multiple instances of a service  | High     |
| FR-03 | Authenticate clients using API keys      | Critical |
| FR-04 | Validate JWT tokens                      | High     |
| FR-05 | Apply rate limits per API key            | Critical |
| FR-06 | Apply IP-based rate limits               | High     |
| FR-07 | Cache eligible GET responses             | Medium   |
| FR-08 | Perform backend health checks            | High     |
| FR-09 | Distribute requests using load balancing | High     |
| FR-10 | Log incoming requests                    | High     |
| FR-11 | Expose gateway metrics                   | Medium   |
| FR-12 | Handle backend failures gracefully       | Critical |

### **Example requirement**

FR-05: Apply rate limits per API key.

Suppose Client A has an API key with a limit of 100 requests per minute.

```
Client A:
    Limit: 100 requests/minute
    Used: 40
    Remaining: 60
```

If Client A sends another 61 requests during the same window, the excess requests should receive:

```
HTTP/1.1 429 Too Many Requests
```

This is an example of a functional requirement because it defines specific system behavior.

## **2.2 Non-functional requirements**

These define the quality attributes of the system.

| Category        | Requirement                          |
| --------------- | ------------------------------------ |
| Performance     | Minimize gateway processing overhead |
| Scalability     | Support multiple backend instances   |
| Reliability     | Handle unavailable services          |
| Security        | Never expose API secrets in logs     |
| Maintainability | Use modular application architecture |
| Availability    | Detect unhealthy backend instances   |
| Observability   | Record request metrics and errors    |
| Testability     | Support unit and integration testing |

For this project, we'll prioritize security, reliability, and maintainability over premature optimization.

# **Step 3 – Design the system architecture**

This is one of the most important parts of the project.

Before implementation, we need to understand how the individual components communicate.

## **3.1 High-level architecture**

We'll divide GateFlow into four logical layers.

**Layer 1 – Client Layer**

Web applications, mobile applications, external API consumers

**Layer 2 – API Gateway (GateFlow)**

Request Router

Authentication

Rate Limiter

Load Balancer

Response Cache

Monitoring

FastAPI + HTTPX

**Layer 3 – Backend Services**

User Service

FastAPI

Product Service

FastAPI

Order Service

FastAPI

**Layer 4 – Infrastructure**

PostgreSQL

Redis

Prometheus

Grafana

### **Responsibilities of each component**

| Component       | Responsibility                          |
| --------------- | --------------------------------------- |
| Client          | Sends HTTP requests                     |
| GateFlow        | Central request processing              |
| User Service    | User-related operations                 |
| Product Service | Product-related operations              |
| Order Service   | Order-related operations                |
| PostgreSQL      | Persistent application and gateway data |
| Redis           | Rate limits, caching, temporary state   |
| Prometheus      | Collects metrics                        |
| Grafana         | Displays metrics                        |

### **Important architectural concept: Control Plane vs Data Plane**

Professional API gateways often separate these two responsibilities.

**Control Plane**

Manages gateway configuration:

- Register backend services.
- Configure routes.
- Manage API keys.
- Configure rate limits.
- Register service instances.

**Data Plane**

Processes actual incoming API requests:

- Authenticate clients.
- Apply rate limits.
- Select backend instances.
- Forward requests.
- Return responses.

For GateFlow, we'll initially implement both in one FastAPI application, but keep their code modules logically separate.

This is a useful architectural foundation for future scaling.

# **Step 4 – Design the request lifecycle**

Now let's understand what happens when a request enters GateFlow.

Consider this request:

```
GET /api/products/101
X-API-Key: gf_live_abc123
```

The gateway should process it in a defined sequence.

## **GateFlow request lifecycle**

1. **Receive request**

   GateFlow receives the HTTP request.
2. **Request validation**

   Check the HTTP method, URL, and required headers.
3. **Authentication**

   Validate the API key or JWT token.
4. **Rate limiting**

   Check Redis to determine whether the client can make another request.
5. **Route resolution**

   Identify the backend service associated with `/api/products`.
6. **Load balancing**

   Select a healthy Product Service instance.
7. **Cache lookup**

   Check whether an eligible response already exists in Redis.
8. **Proxy request**

   If there is no cache hit, forward the request using HTTPX.
9. **Response processing**

   Return the backend response and cache it if appropriate.
10. **Monitoring**

    Record request duration, status code, and other metrics.

There is one important implementation detail here: metrics and request logging should cover failures too. We should use a request lifecycle mechanism that records the outcome even when authentication, routing, or backend communication fails.

Also, retries must be carefully controlled. We should not blindly retry POST requests because that can create duplicate orders or payments.

# **Step 5 – Design the database**

Our gateway needs persistent information about registered services, clients, and routing configurations.

We'll use PostgreSQL.

## **5.1 Proposed database entities**

[50 System Design Patterns Every Engineer Should Know in 90 Minutes \[2026 Edition\]](https://images.openai.com/static-rsc-4/rEG676APFMOewY576UO7MKYIqhx4xob0EYY_qUVwPaHDDcYk6Sz2tVlHiAg-95Lhxqe4l2kHJQ3K3hkosfntEAuFpM3O5jtQLeM9XeI7wi7qJaw0XwoLCgi5vhAlw6B9YWmcYXTcvFcgddMBhixFSzJLdQ0CSignjD18KsYijTw?purpose=inline)

[designgurus.substack.com](https://designgurus.substack.com/p/50-system-design-patterns-every-engineer?utm_source=chatgpt.com)

Our initial gateway database will contain these tables:

| Table               | Purpose                      |
| ------------------- | ---------------------------- |
| api_clients         | Registered API consumers     |
| api_keys            | API keys issued to clients   |
| services            | Registered backend services  |
| service_instances   | Individual service instances |
| route_configs       | URL-to-service routing rules |
| rate_limit_policies | Rate-limit configurations    |
| request_logs        | Request history and outcomes |

### **Understanding the relationships**

```
api_clients
    |
    | 1:N
    v
api_keys

services
    |
    | 1:N
    v
service_instances

services
    |
    | 1:N
    v
route_configs

api_clients
    |
    | 1:N
    v
rate_limit_policies
```

### **Example records**

**api_clients**

| id | name               | status |
| -- | ------------------ | ------ |
| 1  | Web Application    | active |
| 2  | Mobile Application | active |

**services**

| id | name            | base_path     |
| -- | --------------- | ------------- |
| 1  | User Service    | /api/users    |
| 2  | Product Service | /api/products |
| 3  | Order Service   | /api/orders   |

**service_instances**

| id | service_id | address                | status  |
| -- | ---------- | ---------------------- | ------- |
| 1  | 2          | product-service-1:8002 | healthy |
| 2  | 2          | product-service-2:8002 | healthy |

This allows multiple instances of the same service.

### **Important database design decision**

We will use one PostgreSQL server initially, but logically separate the data:

- `gateflow_db`: Gateway configurations and API management.
- `users_db`: User Service data.
- `products_db`: Product Service data.
- `orders_db`: Order Service data.

Each service owns its own data. The gateway should not directly query the business databases of those services.

This introduces you to the database-per-service principle used in microservice architecture.

JWT validation can initially use a shared signing secret or public/private key configuration. We don't need a separate JWT table because the gateway can validate tokens cryptographically.

# **Step 6 – Define the API endpoints**

Before coding, let's define what APIs GateFlow and its services will expose.

## **6.1 Gateway APIs**

These are the APIs exposed by GateFlow itself.

| Method | Endpoint               | Purpose                  |
| ------ | ---------------------- | ------------------------ |
| GET    | `/health`              | Gateway health           |
| GET    | `/admin/services`      | List registered services |
| POST   | `/admin/services`      | Register a service       |
| GET    | `/admin/routes`        | List routing rules       |
| POST   | `/admin/routes`        | Create routing rule      |
| POST   | `/admin/api-keys`      | Generate API key         |
| DELETE | `/admin/api-keys/{id}` | Revoke API key           |
| GET    | `/admin/metrics`       | Gateway statistics       |

The `/admin` endpoints must be protected separately. They must never be publicly accessible without administrator authorization.

## **6.2 Proxied backend APIs**

These are the endpoints exposed through the gateway.

| Method | Endpoint             | Destination     |
| ------ | -------------------- | --------------- |
| GET    | `/api/users`         | User Service    |
| POST   | `/api/users`         | User Service    |
| GET    | `/api/products`      | Product Service |
| GET    | `/api/products/{id}` | Product Service |
| POST   | `/api/orders`        | Order Service   |
| GET    | `/api/orders/{id}`   | Order Service   |

## **6.3 Backend health endpoints**

Each service should expose:

```
GET /health
```

Example response:

```
{
  "status": "healthy",
  "service": "product-service"
}
```

GateFlow will periodically check these endpoints to determine which instances are available.

# **Step 7 – Define MVP and advanced features**

We should avoid implementing everything at once. We'll divide the project into two releases.

**Release 1 – Core Gateway**

MVP

This is the minimum working version.

- Three independent backend services.
- Centralized request routing.
- API key authentication.
- JWT validation.
- Redis-based rate limiting.
- Basic health checks.
- Docker Compose deployment.
- Automated tests.

**Success criteria:** A client can securely access all three backend services through one gateway.

**Release 2 – Advanced Gateway**

Advanced

Features added after the MVP works.

- Round-robin load balancing.
- Automatic unhealthy instance detection.
- Redis response caching.
- Circuit breaker.
- Request analytics.
- Prometheus metrics.
- Grafana dashboards.
- Load testing and optimization.

**Success criteria:** GateFlow can handle multiple service instances, recover gracefully from failures, and provide measurable performance insights.

# **Step 8 – Phase 0 deliverables**

Before moving to implementation, organize your project documentation.

Create this structure:

```
gateflow/
│
├── docs/
│   ├── 01-project-overview.md
│   ├── 02-requirements.md
│   ├── 03-system-architecture.md
│   ├── 04-request-lifecycle.md
│   ├── 05-database-design.md
│   ├── 06-api-specification.md
│   └── 07-development-roadmap.md
│
└── README.md
```

Here is the completion checklist:

**Phase 0 completion**

# **10%**

1 of 10 deliverables completed

Define project overview and problem statement

Document functional requirements

Document non-functional requirements

Finalize high-level architecture

Document control plane and data plane

Document request lifecycle

Design database entities and relationships

Define gateway and service endpoints

Separate MVP and advanced features

Prepare development roadmap

# **Step 9 – Engineering decisions to remember**

There are a few important decisions I want you to understand before implementation:

1. **Don't build a gateway that directly accesses backend databases.** It should communicate with services over HTTP.
2. **Don't store raw API keys.** Store secure hashes and show the original key only once when generated.
3. **Use Redis atomic operations for rate limiting.** Concurrent requests must not bypass limits.
4. **Don't blindly retry non-idempotent requests.** Duplicate order creation is a real production problem.
5. **Don't trust client-supplied forwarding headers.** Configure trusted proxy handling to prevent IP spoofing.
6. **Don't expose administrative APIs publicly.** Separate administrative authorization from ordinary API consumer authentication.
7. **Keep service configurations manageable.** Initially, PostgreSQL can act as the configuration source, with a strategy for refreshing in-memory routing configuration.

These are the kinds of engineering decisions that make a project stand out in backend interviews.

# **Phase 0 assessment**

Before we move to Phase 1, I want to check your understanding.

**Architecture knowledge check**

4 questions

**1. What is the primary responsibility of an API Gateway?**

Store all application data

Act as a centralized entry point for API traffic

Replace PostgreSQL

Execute frontend code

Correct

The gateway receives client requests and manages routing and cross-cutting concerns.

**2. Why should backend services own their respective databases?**

To avoid HTTP communication

To enforce service-level data ownership and isolation

To eliminate database migrations

To make Redis unnecessary

Correct

Database-per-service prevents services from tightly coupling to each other's internal data.

**3. What is the role of Redis in GateFlow?**

Primary permanent database

Frontend rendering

Rate limiting and caching

Compile Python code

Correct

Redis provides fast shared state for rate limiting and response caching.

**4. What should happen when a Product Service instance becomes unhealthy?**

Keep sending requests to it

Send all requests to PostgreSQL directly

Mark it unhealthy and route traffic to healthy instances

Delete the service

Correct

Health-aware load balancing avoids sending traffic to unavailable instances.

Submit answers

# **4/4 correct**

## **What comes next?**

**Phase 1 – Environment & Project Setup**

Next

[Docker Explained the Way I Finally Understood It — Part 2 | by Ravindranath Porandla | Apr, 2026 | Medium](https://images.openai.com/static-rsc-4/9_qlH8kt6_bHpJ3ye22kKzxGDYHgzFvyupvg5RVuCggTqI9k5mq8QfCAUB2PQbodbrqynfiUQuO_CAum_rPnjq3_9yeRqhWKV0wcK2Oz17HpRvxiA2cyS55qGTVYsaivFlHutM15U7g_IWNHNoR_5IDmBN0f6mhDV07iUPNfiQA?purpose=inline)

[medium.com](https://medium.com/%40ravindranathporandlaedu/docker-explained-the-way-i-finally-understood-it-part-2-148b68460c4e?utm_source=chatgpt.com)

We'll start implementing the actual project:

1. Set up the GitHub repository.
2. Configure Python and dependencies.
3. Establish the folder structure.
4. Create Docker Compose configuration.
5. Start PostgreSQL and Redis.
6. Create the first FastAPI application.
7. Verify service connectivity.

**Our first technical milestone:** Run GateFlow, PostgreSQL, and Redis together using one Docker Compose command.

**One recommendation:** Don't rush through Phase 0. Understanding the architecture now will save you significant debugging and restructuring later.

Once you've completed the Phase 0 checklist and assessment, tell me **"Phase 0 completed – Start Phase 1"** and we'll begin building GateFlow. 🚀