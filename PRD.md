# Product Requirements Document (PRD)
## Scalable URL Shortener with Click Analytics

| Document field | Details |
|---|---|
| Product name | LinkLite — Scalable URL Shortener |
| Document type | Product Requirements Document |
| Version | 1.0 |
| Status | Development specification |
| Primary platform | Responsive web application |
| Target users | Individuals, students, creators, and small teams |
| Proposed stack | React, Python, FastAPI, PostgreSQL, Redis, Docker, AWS |
| Initial release | MVP followed by performance and cloud enhancements |

---

## 1. Product Overview

LinkLite is a full-stack web application that converts long URLs into compact, shareable links. When someone opens a short link, the application redirects them to the original destination and records a click event. Authenticated users can manage their links and view usage analytics through a dashboard.

The project is intended to demonstrate practical software engineering skills: API design, authentication, relational data modelling, unique identifier generation, indexing, caching, testing, containerization, deployment, and basic system design.

### 1.1 Problem statement

Long URLs can be difficult to share, remember, and present neatly. Users also have limited visibility into how often their shared links are opened. LinkLite addresses these problems by providing short links, link management, and basic click analytics in one application.

### 1.2 Product vision

Build a reliable, secure, and extensible URL-shortening service with fast redirects and understandable analytics. The initial version should be straightforward to run locally and inexpensive to deploy as a portfolio project, while its architecture should support later scaling.

### 1.3 Product goals

1. Allow a registered user to create a short link from a valid long URL.
2. Redirect visitors from a short link to its original destination.
3. Generate short codes that are unique and safe to use in URLs.
4. Show users their links and basic performance metrics.
5. Use Redis to reduce repeated database lookups on popular links.
6. Protect user accounts and prevent common misuse.
7. Provide a reproducible local development environment using Docker.
8. Demonstrate measurable engineering quality through tests, documentation, and deployment.

### 1.4 Non-goals for the initial release

- A public link directory or social network.
- Guaranteed protection against every malicious or phishing URL.
- Enterprise team workspaces, billing, or subscription management.
- Advanced attribution, marketing campaign management, or conversion tracking.
- Guaranteed geographic precision for click locations.
- A production-grade global multi-region infrastructure.
- Browser extensions or native mobile applications.

---

## 2. Target Users and Use Cases

### 2.1 User groups

| User | Needs |
|---|---|
| Registered user | Create, view, copy, and manage personal short links |
| Link recipient / visitor | Open a short link and reach the intended destination quickly |
| Project administrator | Review service health, configuration, and abuse reports where enabled |

### 2.2 Primary user stories

- As a visitor, I want a short link to redirect me to its destination without unnecessary delay.
- As a new user, I want to register so that I can manage my own links.
- As a registered user, I want to log in securely and remain authenticated.
- As a user, I want to paste a long URL and receive a short URL.
- As a user, I want repeated submissions of the same URL to follow a predictable duplicate-link policy.
- As a user, I want to copy a short URL easily.
- As a user, I want to see all links I created and their click counts.
- As a user, I want to open an analytics view for a link and understand its activity over time.
- As a user, I want to delete a link I no longer need.
- As an administrator, I want invalid or abusive requests to be limited or blocked.

---

## 3. Scope and Release Plan

### 3.1 MVP — required for first usable release

1. User registration and login.
2. Secure password hashing and authenticated API access.
3. URL validation and short-code generation.
4. Persisting short-code-to-destination mappings in PostgreSQL.
5. Redirect endpoint using HTTP 302.
6. User dashboard listing their links.
7. Copy-short-link action.
8. Basic click count and click-event recording.
9. Basic per-link analytics.
10. Input validation, error handling, and automated tests.
11. README and environment-variable example.

### 3.2 Release 1.1 — performance and operational improvements

- Redis cache for redirect lookups.
- Cache expiration and cache invalidation.
- Dockerfiles and Docker Compose for local services.
- Rate limiting for authentication and link creation.
- Structured application logging.
- Pagination and filtering in the dashboard.
- More complete analytics filters and charts.

### 3.3 Release 2 — cloud and advanced features

- Cloud deployment on AWS.
- CI/CD pipeline.
- Custom aliases.
- Optional link expiration.
- QR-code generation.
- Background processing for analytics events.
- Monitoring, alerting, backups, and operational runbooks.

Features in later releases must not delay the MVP.

---

## 4. Functional Requirements

Priority definitions: **P0** = essential for MVP; **P1** = important follow-up; **P2** = optional enhancement.

### FR-01: User registration — P0

- The system shall allow a user to register with an email address and password.
- The system shall normalize email addresses and enforce uniqueness.
- The system shall validate email format and password requirements.
- The system shall store only a secure password hash, never the plaintext password.
- The system shall return a clear validation message when an email is already registered.

**Acceptance criteria**
- A valid new email and acceptable password create an account.
- Registering the same email again returns a conflict response.
- The database does not contain the user's plaintext password.

### FR-02: User login and authentication — P0

- The system shall authenticate users using email and password.
- The backend shall issue a signed access token, such as a JWT, after successful authentication.
- Protected endpoints shall reject missing, invalid, or expired credentials.
- The frontend shall handle expired sessions and unauthorized responses safely.
- Token storage and cookie settings shall be selected with security in mind. If cookies are used, configure `HttpOnly`, `Secure` in production, and an appropriate `SameSite` policy; protect state-changing requests against CSRF as applicable.

**Acceptance criteria**
- Correct credentials permit login.
- Incorrect credentials do not reveal whether the email or password was wrong.
- Protected endpoints reject unauthenticated requests.

### FR-03: Create a short URL — P0

- An authenticated user shall be able to submit an HTTP or HTTPS URL.
- The backend shall trim surrounding whitespace and validate the URL scheme and syntax.
- The backend shall generate a short code using a collision-resistant approach.
- The short code shall be unique in the database.
- The backend shall save the original URL, short code, owner, and creation timestamp.
- The API shall return the short URL and relevant metadata.
- The frontend shall display the generated link and provide a copy action.

**Acceptance criteria**
- A valid URL produces a working short URL.
- Unsupported schemes such as `javascript:` are rejected.
- A short-code collision is handled by retrying generation rather than overwriting another record.
- A user cannot create a link on behalf of another user by changing request data.

### FR-04: Duplicate URL policy — P0

The MVP shall use the following predictable policy:

- For the same authenticated user, if the exact normalized destination URL already has an active short link, return the existing short link instead of creating a duplicate.
- Different users may create separate short links for the same destination.
- URL normalization must be conservative. Do not change query parameters, paths, or case-sensitive components in ways that could change destination behaviour.
- The backend shall enforce the policy safely under concurrent requests, using an appropriate database constraint or transaction strategy.

**Acceptance criteria**
- Re-submitting the same normalized URL for one user returns the existing link.
- Another user can create their own link for that destination.
- Concurrent duplicate submissions do not create unintended duplicate records.

### FR-05: Redirect — P0

- A visitor shall be able to open `/{short_code}` without logging in.
- The backend shall resolve the short code and respond with an HTTP 302 redirect to the stored destination.
- An unknown or deleted short code shall return a clear not-found page or response.
- The redirect handler shall avoid rendering the destination as trusted HTML.
- Redirects shall be fast and shall not wait for nonessential analytics processing where an asynchronous event pipeline is available.

**Acceptance criteria**
- A valid code returns a redirect with the correct `Location` header.
- An unknown code returns HTTP 404.
- A deleted link no longer redirects.
- The destination is retrieved from the stored mapping, not accepted from an untrusted redirect query parameter.

### FR-06: Link dashboard — P0

- An authenticated user shall see only links they own.
- The dashboard shall show the original URL, short URL, creation date, and click count.
- The user shall be able to copy a short URL.
- The dashboard shall support loading, empty, and error states.
- The list shall support pagination when the number of links grows.

**Acceptance criteria**
- A user never sees another user's private link-management records.
- A newly created link appears in the dashboard.
- Copy action copies the complete short URL.

### FR-07: Click tracking — P0

- Each successful redirect shall create a click event or increment a reliable click counter.
- A click event may include the link ID, timestamp, referrer, and a coarse device category when available.
- The system shall not collect unnecessary personal information.
- Raw IP addresses should not be stored by default. If IP-derived location is later introduced, document the purpose, retention, consent/legal basis, and privacy controls.
- The system shall define whether automated bots and health checks are excluded; the MVP may count all valid redirect requests and clearly label the metric accordingly.

**Acceptance criteria**
- A successful redirect updates the click count.
- Failed lookups do not increment the link's successful-click count.
- Analytics failures do not expose internal errors to visitors or unnecessarily prevent redirects.

### FR-08: Link analytics — P0 basic / P1 expanded

MVP analytics shall display:
- Total recorded clicks.
- Link creation date.
- A simple clicks-over-time chart if event data is available.

Follow-up analytics may include:
- Date-range filters.
- Referrer categories.
- Device categories.
- Country or region at coarse granularity, only if implemented with appropriate privacy controls.
- Bot-filtered versus all-request counts.

**Acceptance criteria**
- Analytics are scoped to links owned by the authenticated user.
- The displayed total is consistent with the defined click-counting policy.
- Empty analytics data displays a useful empty state.

### FR-09: Delete a link — P0

- An authenticated user shall be able to delete only their own link.
- Deletion shall invalidate the corresponding Redis cache entry.
- The system shall define whether click-event history is deleted or retained according to the project's data-retention policy.
- A deleted short code shall return 404.

**Acceptance criteria**
- The owner can delete their link.
- A different user cannot delete it.
- A previously cached link does not continue redirecting after deletion.

### FR-10: Rate limiting and abuse controls — P1

- Apply rate limits to registration, login, and link creation.
- Return HTTP 429 when a client exceeds the configured limit.
- Provide safe error messages and avoid exposing secrets or stack traces.
- Consider abuse reporting and destination blocking as later operational features.

### FR-11: Custom aliases and expiration — P2

- Users may optionally request a custom alias, subject to format validation and uniqueness.
- Users may optionally set an expiration timestamp.
- Expired links shall no longer redirect and shall show a clear expired-link response.
- These features are excluded from the MVP unless explicitly prioritized.

---

## 5. User Experience and Interface Requirements

### 5.1 Required screens

1. **Landing page** — product introduction and sign-in/register actions.
2. **Register page** — email, password, confirmation if implemented, validation feedback.
3. **Login page** — email, password, and authentication errors.
4. **Dashboard** — URL input, generated result, link list, click counts.
5. **Analytics page** — selected link details, total clicks, chart, and available breakdowns.
6. **Not-found / expired page** — clear message for invalid, deleted, or expired short links.

### 5.2 UX principles

- Responsive layout for desktop, tablet, and mobile.
- Clear labels and validation messages.
- Visible loading indicators for network operations.
- Accessible keyboard navigation and form labels.
- Do not expose internal exception messages.
- Provide confirmation before destructive deletion.
- Copy action should provide visible success or failure feedback.

### 5.3 Core user flow

1. User opens the application.
2. User registers or logs in.
3. User enters a long URL on the dashboard.
4. Frontend sends an authenticated request to the API.
5. Backend validates the URL, checks the duplicate policy, generates a code if needed, and stores the mapping.
6. Frontend displays the short link.
7. User copies and shares the short link.
8. A visitor opens the short link.
9. Backend resolves the code, records the click, and redirects the visitor.
10. User returns to the dashboard or analytics page to view activity.

---

## 6. Technical Architecture

### 6.1 High-level architecture

```text
                 +--------------------------+
                 |       Web Browser        |
                 |       React UI           |
                 +------------+-------------+
                              |
                         HTTPS / JSON
                              |
                 +------------v-------------+
                 |       FastAPI API        |
                 | Authentication / URLs   |
                 | Redirects / Analytics    |
                 +-----+---------------+----+
                       |               |
                 Cache lookup       SQL queries
                       |               |
                 +-----v----+    +-----v------+
                 |  Redis   |    | PostgreSQL |
                 |  Cache   |    | Source of  |
                 |          |    | Truth      |
                 +----------+    +------------+
                       |
                Optional later stage
                       |
                 +-----v------+
                 | Queue and  |
                 | Workers    |
                 | Analytics  |
                 +------------+
```

### 6.2 Proposed technology choices

| Layer | Technology | Responsibility |
|---|---|---|
| Frontend | React.js | User interface and client-side routing |
| Styling | CSS / Tailwind CSS / Bootstrap | Responsive interface |
| Backend | Python + FastAPI | REST API, validation, redirect logic |
| ORM / DB access | SQLAlchemy | Database models and queries |
| Database | PostgreSQL | Users, URL mappings, click events |
| Cache | Redis | Fast lookup of short-code mappings |
| Authentication | JWT or secure session cookie | Authenticated API access |
| Testing | Pytest, HTTPX, frontend test tools | Unit and integration tests |
| Containers | Docker, Docker Compose | Reproducible local environment |
| Version control | Git and GitHub | Source control and collaboration |
| Deployment | AWS or suitable free-tier services | Hosting and operational learning |

### 6.3 Redirect lookup strategy

1. Receive `GET /{short_code}`.
2. Validate the code's allowed character set and length.
3. Check Redis using a key such as `url:{short_code}`.
4. On a cache hit, retrieve the destination.
5. On a cache miss, query PostgreSQL using the unique indexed `short_code` column.
6. If no mapping exists, return 404.
7. If found, populate Redis with a bounded TTL.
8. Record the click event or enqueue it for background processing.
9. Return HTTP 302 with the destination in the `Location` header.

PostgreSQL remains the source of truth. Redis is an optimization and must not be the only place where a mapping is stored.

### 6.4 Short-code generation

Two reasonable approaches:

**Option A — random Base62 code**
- Generate a random code using Python's `secrets` module and an alphabet containing `a-z`, `A-Z`, and `0-9`.
- Start with a length such as 7 characters.
- Enforce a unique database constraint.
- If an insert fails due to a collision, generate another code and retry a bounded number of times.

**Option B — Base62 encoding of a database ID**
- Create a database record with a unique numeric ID.
- Encode the ID in Base62 to produce a compact code.
- This is easy to reason about, but sequential IDs can be guessed unless additional measures are used.

For the portfolio MVP, random Base62 with a database uniqueness constraint is a suitable default. Do not rely on probability alone to guarantee uniqueness.

### 6.5 Database design

The following is a starting schema. Exact field types and constraints should be finalized during implementation.

#### `users`

| Column | Suggested type | Constraints / purpose |
|---|---|---|
| id | UUID or BIGINT | Primary key |
| email | VARCHAR(255) | Unique, not null |
| password_hash | TEXT | Not null |
| created_at | TIMESTAMPTZ | Not null, default current time |

#### `urls`

| Column | Suggested type | Constraints / purpose |
|---|---|---|
| id | UUID or BIGINT | Primary key |
| user_id | UUID or BIGINT | Foreign key to users |
| original_url | TEXT | Not null |
| normalized_url | TEXT | Used for duplicate policy |
| short_code | VARCHAR(32) | Unique, not null |
| click_count | BIGINT | Not null, default 0 |
| created_at | TIMESTAMPTZ | Not null |
| expires_at | TIMESTAMPTZ | Nullable; later feature |
| is_active | BOOLEAN | Not null, default true |

#### `clicks`

| Column | Suggested type | Constraints / purpose |
|---|---|---|
| id | BIGINT | Primary key |
| url_id | UUID or BIGINT | Foreign key to urls |
| clicked_at | TIMESTAMPTZ | Not null |
| referrer | TEXT | Nullable; sanitize and limit length |
| device_type | VARCHAR(32) | Nullable, coarse category only |

#### Required indexes and constraints

- Unique index on `urls.short_code`.
- Index on `urls.user_id` for dashboard queries.
- Unique constraint on `(user_id, normalized_url)` if implementing the exact duplicate policy and only one active mapping is allowed.
- Index on `clicks(url_id, clicked_at)` for analytics queries.
- Foreign keys and appropriate deletion behaviour.
- Use transactions for operations that modify related records.

### 6.6 API requirements

Base path: `/api`

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| POST | `/auth/register` | No | Register a user |
| POST | `/auth/login` | No | Authenticate a user |
| POST | `/shorten` | Yes | Create or retrieve a short link |
| GET | `/urls` | Yes | List current user's links |
| GET | `/urls/{url_id}` | Yes | Get one owned link |
| DELETE | `/urls/{url_id}` | Yes | Delete one owned link |
| GET | `/analytics/{url_id}` | Yes | Get analytics for an owned link |
| GET | `/{short_code}` | No | Resolve and redirect |

The redirect route may be mounted outside `/api` so short links remain compact.

#### Example create-link request

```json
{
  "original_url": "https://example.com/articles/software-engineering"
}
```

#### Example create-link response

```json
{
  "id": "generated-url-id",
  "original_url": "https://example.com/articles/software-engineering",
  "short_code": "aZ81kLm",
  "short_url": "https://your-domain.example/aZ81kLm",
  "click_count": 0,
  "created_at": "2026-12-18T10:00:00Z"
}
```

The example values are illustrative. The implementation must use its configured public base URL and actual generated identifiers.

#### Suggested HTTP status codes

| Status | Meaning |
|---|---|
| 200 | Successful read, login, or existing-link result |
| 201 | Resource created |
| 302 | Successful redirect |
| 400 | Invalid request |
| 401 | Missing or invalid authentication |
| 403 | Authenticated but not permitted |
| 404 | Link or resource not found |
| 409 | Conflict, such as a uniqueness conflict not handled internally |
| 422 | Request validation failed |
| 429 | Rate limit exceeded |
| 500 | Unexpected server error |

---

## 7. Non-Functional Requirements

### NFR-01: Performance

- The redirect endpoint should be optimized for low latency.
- Redis should reduce repeated database reads for frequently accessed links.
- The application should use database connection pooling.
- Establish a measurable baseline using load tests rather than claiming performance without evidence.
- Suggested initial target for a local or small hosted demo: p95 redirect response time below 300 ms under a documented test load, excluding the visitor's network and destination-site load. Treat this as a goal to validate, not a guarantee.

### NFR-02: Reliability

- PostgreSQL shall remain the durable source of truth.
- Redis outages shall fall back to PostgreSQL where possible.
- Cache failures shall not cause valid links to become permanently unavailable.
- Database operations shall use transactions where required.
- Errors shall be logged with request identifiers without exposing secrets.

### NFR-03: Scalability

The architecture should allow:
- Multiple stateless FastAPI instances behind a load balancer.
- Redis caching for popular links.
- Database indexing and connection pooling.
- Read replicas or database capacity upgrades when justified by measurements.
- Queue-based click processing and aggregation at higher traffic.
- Independent scaling of API and worker processes.

Do not introduce distributed infrastructure before the MVP needs it. Add complexity in response to measured bottlenecks.

### NFR-04: Security

- Hash passwords with a modern password-hashing algorithm such as Argon2id or bcrypt using a maintained library.
- Keep signing keys, database credentials, and API secrets in environment variables or a secrets manager.
- Never commit `.env` files or credentials to GitHub.
- Validate all input on the backend; frontend validation is supplementary.
- Accept only HTTP and HTTPS destination URLs.
- Enforce ownership checks on all link-management and analytics endpoints.
- Use parameterized queries / ORM-safe operations.
- Configure CORS with explicit trusted origins.
- Apply rate limits to sensitive endpoints.
- Use HTTPS in production.
- Avoid logging passwords, access tokens, or unnecessary personal data.
- Protect against open-redirect bugs by redirecting only to the destination stored for the requested short code.
- If the product later fetches destination pages for previews or validation, implement SSRF protections, including blocking private, loopback, link-local, and metadata-service addresses after DNS resolution and re-checking redirects.

### NFR-05: Privacy and data retention

- Collect only information needed for product functionality.
- Document what analytics data is collected and why.
- Define a retention period for click events before production use.
- Avoid storing raw IP addresses by default.
- Provide a deletion policy for account and link data.
- Follow applicable privacy and data-protection requirements for the deployment region and user base.

### NFR-06: Maintainability

- Use modular backend routes, schemas, models, and services.
- Keep configuration outside source code.
- Use consistent naming, formatting, and type hints.
- Add tests for important business logic.
- Document setup, migrations, API endpoints, and deployment steps.
- Use Git branches and meaningful commits.

### NFR-07: Accessibility and compatibility

- Support current major desktop and mobile browsers.
- Use semantic HTML and accessible form labels.
- Ensure important workflows are keyboard accessible.
- Use readable contrast and responsive layouts.

---

## 8. Error Handling

| Situation | Expected behaviour |
|---|---|
| Malformed URL | Show validation error; do not create a record |
| Unsupported URL scheme | Reject request |
| Duplicate URL for same user | Return existing active short link |
| Short-code collision | Retry generation; do not overwrite existing mapping |
| Unknown short code | Return 404 page/response |
| Expired or inactive link | Return a clear unavailable-link response |
| Redis unavailable | Fall back to PostgreSQL |
| Database unavailable | Return controlled service error; log details securely |
| Invalid login | Generic authentication error |
| Expired access token | Request re-authentication |
| User accesses another user's link | Return 404 or 403 consistently without leaking data |
| Rate limit exceeded | Return 429 and a safe retry message |

---

## 9. Analytics Definitions

Metrics must be defined clearly so the dashboard does not imply more precision than the data supports.

- **Total clicks:** Number of successful short-link redirect requests recorded by the service.
- **Clicks over time:** Count of recorded click events grouped into a selected time interval.
- **Referrer:** The HTTP `Referer` header when supplied; it may be missing or stripped.
- **Device category:** A best-effort category inferred from the user-agent string; it is not guaranteed to identify a device accurately.
- **Unique visitors:** Not included in the MVP. If added, define the privacy-preserving method and its limitations.

At low traffic, the redirect handler may insert a click event and atomically increment `click_count`. At higher traffic, enqueue click events and aggregate them asynchronously. If using asynchronous processing, document that dashboard totals may be eventually consistent.

---

## 10. Testing and Quality Assurance

### 10.1 Backend unit tests

- URL validation accepts valid HTTP/HTTPS URLs.
- URL validation rejects unsupported schemes and malformed values.
- Short-code generator returns allowed characters and expected length.
- Collision handling retries safely.
- Passwords are hashed and verified correctly.
- Ownership checks prevent cross-user access.

### 10.2 Backend integration tests

- Registration and login.
- Authenticated link creation.
- Duplicate URL behaviour.
- Dashboard listing and pagination.
- Redirect success and 404 behaviour.
- Click count updates.
- Analytics authorization.
- Link deletion and cache invalidation.
- Redis cache hit, cache miss, and Redis-unavailable fallback.

### 10.3 Frontend tests

- Registration and login form validation.
- URL submission and success state.
- Error and loading states.
- Copy-link interaction.
- Dashboard empty state and populated state.
- Analytics display.
- Responsive layout and keyboard navigation.

### 10.4 End-to-end scenarios

1. Register a new user.
2. Log in.
3. Create a short link.
4. Copy and open the short link in a separate browser session.
5. Confirm redirect destination.
6. Confirm click count changes.
7. View analytics.
8. Delete the link.
9. Confirm the deleted code no longer redirects.

### 10.5 Performance and resilience tests

- Measure redirect latency with cache cold and warm.
- Test concurrent requests for the same short code.
- Test repeated creation of the same URL.
- Simulate Redis unavailability.
- Test database connection failures and recovery.
- Run a documented load test and record request rate, error rate, and p50/p95/p99 latency.

---

## 11. Deployment and Environments

### 11.1 Local development

Recommended local services:
- React development server.
- FastAPI application.
- PostgreSQL.
- Redis.
- Docker Compose to start supporting services consistently.

### 11.2 Environment configuration

Create `.env.example` with placeholder values such as:

```dotenv
APP_ENV=development
APP_SECRET_KEY=replace-this-with-a-long-random-secret
DATABASE_URL=postgresql+psycopg://app_user:app_password@localhost:5432/linklite
REDIS_URL=redis://localhost:6379/0
PUBLIC_BASE_URL=http://localhost:8000
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

- Do not commit real secrets.
- Validate required configuration at application startup.
- Use separate configuration for development, testing, and production.
- Use database migrations rather than relying on automatic table creation in production.

### 11.3 Containerization

- Provide a backend Dockerfile.
- Provide a frontend Dockerfile or production build configuration.
- Provide a Docker Compose file for the local application and dependencies.
- Add health checks for services where practical.
- Run containers as non-root users where practical.
- Persist PostgreSQL data using a named volume in local development.

### 11.4 Cloud deployment

AWS is an optional later milestone, not a prerequisite for completing the MVP. A possible learning deployment could use:
- A managed or virtual compute service for the FastAPI backend.
- A static hosting service or object storage/CDN for the React frontend.
- Managed PostgreSQL or a carefully configured database instance.
- Managed Redis if needed.
- A secrets manager and monitoring/logging service.

Before creating AWS resources:
- Review current pricing and free-plan eligibility.
- Set a billing budget and alerts.
- Select the required region.
- Avoid leaving unused databases, caches, load balancers, IP addresses, or compute resources running.
- Verify that all resources have been deleted when the experiment is complete.

---

## 12. Suggested Project Structure

```text
linklite/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Navbar.jsx
│   │   │   ├── URLForm.jsx
│   │   │   ├── URLCard.jsx
│   │   │   └── AnalyticsChart.jsx
│   │   ├── pages/
│   │   │   ├── Login.jsx
│   │   │   ├── Register.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   └── Analytics.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── Dockerfile
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── security.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── url.py
│   │   │   └── click.py
│   │   ├── schemas/
│   │   │   ├── user.py
│   │   │   └── url.py
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── urls.py
│   │   │   └── analytics.py
│   │   ├── services/
│   │   │   ├── shortener.py
│   │   │   ├── cache.py
│   │   │   └── analytics.py
│   │   ├── database.py
│   │   └── main.py
│   ├── tests/
│   ├── migrations/
│   ├── Dockerfile
│   └── requirements.txt
│
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
└── PRD.md
```

The structure is a recommendation. It can be adjusted as implementation needs become clearer.

---

## 13. Milestones and Implementation Sequence

| Phase | Work | Completion evidence |
|---|---|---|
| 1. Foundation | Repository, virtual environment, FastAPI app, React app, configuration | Both apps start locally |
| 2. Database | PostgreSQL connection, models, migrations, indexes | Tables and migrations work |
| 3. Core shortening | URL validation, short-code generation, duplicate policy, create API | API creates and returns a working code |
| 4. Redirect | Resolve code, HTTP 302, 404 handling | Browser reaches original destination |
| 5. Authentication | Registration, login, password hashing, token/session handling | Protected routes work |
| 6. Dashboard | URL form, link list, copy and delete actions | User can manage personal links |
| 7. Analytics | Click events, counts, analytics endpoint and chart | Redirect activity appears in dashboard |
| 8. Caching | Redis lookup, TTL, cache invalidation, fallback | Cache hit/miss tests pass |
| 9. Quality | Unit, integration, end-to-end, security and load tests | Test report and measured results |
| 10. Packaging | Dockerfiles, Compose, README | Fresh setup works from documented steps |
| 11. Deployment | Deploy frontend/backend and configure production services | Public demo and health checks work |
| 12. Polish | Monitoring, screenshots, architecture diagram, demo video | Portfolio-ready project presentation |

---

## 14. Success Metrics

The project is considered successful when:

### Product metrics
- A new user can register, log in, and create a short link.
- A visitor can open a valid short link and reach the correct destination.
- Users can see and manage only their own links.
- Recorded clicks appear in the relevant dashboard.
- Duplicate submissions follow the documented policy.

### Engineering metrics
- All critical unit and integration tests pass.
- Database uniqueness prevents duplicate short codes.
- Redis cache hit and miss paths are tested.
- Redis failure does not permanently break redirects.
- No secrets are committed to the repository.
- API documentation and local setup instructions are complete.
- Performance results are recorded with test conditions and latency percentiles.
- The deployed demo has a documented health-check and rollback approach.

### Portfolio evidence
- Public GitHub repository with clean commit history.
- Clear README with features, setup instructions, architecture, and screenshots.
- API documentation.
- Architecture and database diagrams.
- Tests and a short demo video.
- Honest performance measurements; do not claim scale or latency that has not been tested.

---

## 15. Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Short-code collision | Link creation failure or incorrect mapping | Unique DB constraint and retry |
| Redis stale entry | Deleted or changed link may still resolve | Cache invalidation and bounded TTL |
| Redis outage | Slower redirects | PostgreSQL fallback |
| Database bottleneck | Increased redirect latency | Indexes, pooling, caching, measurement |
| Click writes slow redirects | Poor visitor experience | Background queue when justified |
| Malicious destination URLs | User harm and reputational risk | Validation, abuse reporting, clear warnings; do not imply validation guarantees safety |
| Credential leakage | Account compromise | Environment secrets, `.gitignore`, secret scanning |
| Cross-user data access | Privacy breach | Authorization checks and tests |
| Free hosting limits | Demo downtime or data loss | Understand service limits and back up important data |
| Uncontrolled cloud spending | Unexpected charges | Budgets, alerts, resource cleanup |

---

## 16. Open Decisions

The following decisions should be confirmed before or during implementation:

1. **Public domain:** Use a local development URL initially; configure a public domain when deploying.
2. **Authentication transport:** JWT bearer token or secure cookie-based session. Choose one and implement its security requirements consistently.
3. **Click counting:** Count every successful redirect request in the MVP, or add bot filtering later with a documented policy.
4. **Analytics retention:** Decide how long detailed click events are retained before production use.
5. **Deletion semantics:** Decide whether deleting a link also deletes its click history.
6. **Database identifier:** UUID or BIGINT. Either is acceptable if used consistently.
7. **Hosting provider:** Choose after checking current pricing, regional availability, data persistence, and free-tier limitations.

---

## 17. Definition of Done

The MVP is complete when all of the following are true:

- [ ] A user can register and log in.
- [ ] Passwords are securely hashed.
- [ ] Authenticated users can create short links from valid HTTP/HTTPS URLs.
- [ ] Short codes are unique and collision handling is tested.
- [ ] Duplicate URL behaviour matches the documented policy.
- [ ] Public short links redirect correctly with HTTP 302.
- [ ] Unknown and deleted links return a clear 404 response.
- [ ] Users can list, copy, and delete only their own links.
- [ ] Successful redirects are counted according to the documented policy.
- [ ] Users can view basic analytics for their own links.
- [ ] Database indexes and constraints are present.
- [ ] Automated tests cover critical flows and authorization.
- [ ] Secrets are excluded from version control.
- [ ] README explains setup, configuration, testing, and deployment.
- [ ] The project runs locally from the documented instructions.

---

## 18. Portfolio and Interview Positioning

When presenting this project for an SDE internship:

- Explain why the short-code strategy was selected and how collisions are handled.
- Explain why `short_code` needs a unique index.
- Walk through the Redis cache-hit and cache-miss paths.
- Explain why PostgreSQL is the source of truth.
- Discuss how click tracking can affect redirect latency and when a queue is useful.
- Demonstrate authorization checks that prevent one user from accessing another user's links.
- Show tests, API documentation, and actual performance measurements.
- Be clear about the difference between features implemented, features tested, and future enhancements.

**Important:** Do not list AWS deployment, Redis caching, analytics breakdowns, rate limiting, or performance improvements as completed resume achievements until they have actually been implemented and verified.

---

## Appendix A: Initial MVP Build Checklist

Recommended implementation order:

1. Create the GitHub repository and project folders.
2. Set up FastAPI and React.
3. Configure PostgreSQL and database migrations.
4. Implement URL validation and short-code generation.
5. Implement create-link and redirect endpoints.
6. Add registration and login.
7. Add the dashboard and link ownership checks.
8. Add click counting and basic analytics.
9. Add Redis caching and invalidation.
10. Add tests and Docker Compose.
11. Write the README and capture screenshots.
12. Deploy only after local tests pass.

## Appendix B: Glossary

| Term | Meaning |
|---|---|
| Short code | Unique identifier used at the end of a short URL |
| Redirect | HTTP response that sends a visitor to another URL |
| HTTP 302 | Temporary redirect response |
| Cache hit | Requested mapping is found in Redis |
| Cache miss | Mapping is not in Redis and must be loaded from PostgreSQL |
| TTL | Time to live; how long a cache entry remains valid |
| Base62 | Encoding using 62 alphanumeric characters |
| JWT | JSON Web Token used to carry signed authentication claims |
| p95 latency | Response-time threshold within which 95% of measured requests complete |
| SSRF | Server-Side Request Forgery, where a server is tricked into making unintended requests |
