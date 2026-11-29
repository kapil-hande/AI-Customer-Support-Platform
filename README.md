# AI Customer Support & Ticket Intelligence Platform

An AI-assisted support workspace that will classify incoming tickets, estimate urgency and sentiment, route work to the right team, retrieve relevant knowledge, and draft responses for an agent to review. AI output is advisory; agents remain responsible for customer-facing replies.

## Architecture

```mermaid
flowchart LR
  Browser[React + Vite] -->|JWT access token / JSON| API[Django REST Framework]
  API --> Auth[JWT auth and role permissions]
  API --> Domain[Ticket and support domain]
  Domain --> DB[(MySQL)]
  Domain --> AI[AI orchestration service]
  AI --> KB[Knowledge-base retrieval]
  AI --> Provider[LLM provider API]
  API --> Analytics[Aggregated analytics]
```

The browser communicates only with the Django API. Provider credentials and AI prompts stay on the backend. The backend validates model output against application-owned enums and stores analysis separately from the ticket's current state. The API, not the model, enforces ownership and role permissions.

## Tech stack

- **Frontend:** React, Vite, JavaScript, Axios, React Router, CSS; Recharts will be added with the analytics phase.
- **Backend:** Python, Django, Django REST Framework, Simple JWT, drf-spectacular.
- **Database:** MySQL in production; SQLite is an optional local development/test database.
- **AI:** Backend-only provider adapter (OpenAI or Gemini to be selected and integrated in Phase 3).
- **Deployment:** Gunicorn and Docker Compose are planned for the production-readiness phase.

## Database design

The initial authentication phase creates `User`, `CustomerProfile`, `AgentProfile`, and `Department`. The following ER diagram describes the planned ticket and intelligence domain; ticket-related tables will be introduced in later phases.

```mermaid
erDiagram
  USER ||--o| CUSTOMER_PROFILE : has
  USER ||--o| AGENT_PROFILE : has
  DEPARTMENT ||--o{ AGENT_PROFILE : staffs   
  USER ||--o{ TICKET : creates    
  CATEGORY ||--o{ TICKET : classifies
  DEPARTMENT ||--o{ TICKET : routes
  USER o|--o{ TICKET : assigned_agent
  TICKET ||--o{ TICKET_MESSAGE : contains
  USER ||--o{ TICKET_MESSAGE : authors
  TICKET ||--o{ TICKET_ASSIGNMENT : assignment_history
  USER ||--o{ TICKET_ASSIGNMENT : assigned_to
  USER ||--o{ TICKET_ASSIGNMENT : assigned_by  
  TICKET ||--o{ AI_ANALYSIS : analyzed_as   
  TICKET ||--o{ INTERNAL_NOTE : has
  USER ||--o{ INTERNAL_NOTE : writes
  CATEGORY o|--o{ KNOWLEDGE_ARTICLE : groups
  USER ||--o{ KNOWLEDGE_ARTICLE : creates

  USER {
    bigint id PK
    string email UK
    string role
    string first_name
    string last_name
    boolean is_active
  }
  CUSTOMER_PROFILE {
    bigint id PK
    bigint user_id FK,UK
    string phone
  }
  AGENT_PROFILE {
    bigint id PK
    bigint user_id FK,UK
    bigint department_id FK
    boolean is_available
  }
  DEPARTMENT {
    bigint id PK
    string name UK
    string slug UK
    boolean is_active
  }
  TICKET {
    bigint id PK
    string ticket_number UK
    bigint customer_id FK
    bigint category_id FK
    bigint assigned_agent_id FK
    bigint department_id FK
    string priority
    string sentiment
    string status
    datetime created_at
    datetime updated_at
  }
  TICKET_MESSAGE {
    bigint id PK
    bigint ticket_id FK
    bigint author_id FK
    text body
    datetime created_at
  }
  TICKET_ASSIGNMENT {
    bigint id PK
    bigint ticket_id FK
    bigint agent_id FK
    bigint assigned_by_id FK
    datetime assigned_at
  }
  AI_ANALYSIS {
    bigint id PK
    bigint ticket_id FK
    string model
    json result
    datetime created_at
  }
  INTERNAL_NOTE {
    bigint id PK
    bigint ticket_id FK
    bigint author_id FK
    text body
    datetime created_at
  }
  CATEGORY {
    bigint id PK
    string name UK
    string slug UK
  }
  KNOWLEDGE_ARTICLE {
    bigint id PK
    bigint category_id FK
    bigint created_by_id FK
    string title
    text content
    json tags
    datetime updated_at
  }
```

Planned indexes cover ticket status/priority, customer and assigned-agent timelines, ticket message chronology, knowledge category, and article update time. Foreign-key deletion behavior will preserve audit history where appropriate; ticket messages, assignment events, analyses, and notes will not be silently removed when an agent account is deactivated.

## API design

All endpoints are JSON under `/api/`. Protected endpoints require a short-lived `Authorization: Bearer <access-token>` header. Refresh tokens are held in an HTTP-only cookie and are never returned to JavaScript.

| Area | Planned endpoints | Access |
|---|---|---|
| Auth | `POST /auth/register/`, `POST /auth/token/`, `POST /auth/token/refresh/`, `POST /auth/session/`, `POST /auth/logout/`, `GET /auth/me/` | Public registration creates customers only; agents/admins are provisioned by admins |
| Tickets | `GET/POST /tickets/`, `GET/PATCH /tickets/{id}/`, status and assignment actions | Customer ownership; assigned agents; admin-wide access |
| Messages | `GET/POST /tickets/{id}/messages/` | Ticket participants; internal notes are a separate agent/admin resource |
| Categories / departments | `GET /categories/`, admin CRUD; `GET /departments/`, admin CRUD | Read access as appropriate; admin writes |
| Knowledge base | `GET /knowledge-base/`, admin CRUD | Authenticated search; admin management |
| AI | `POST /ai/tickets/{id}/analyze/`, `POST /ai/tickets/{id}/suggest-response/` | Agent/admin; validated, auditable suggestions |
| Analytics | `GET /analytics/overview/`, category/priority/sentiment/agent breakdowns | Admin; agent-specific views are scoped |
| Health / schema | `GET /health/`, `GET /schema/`, `GET /docs/` | Health and API documentation |

Collection endpoints will use page-number pagination, validated field filters, search, and deterministic ordering. Invalid enum values return field-level `400` errors; inaccessible objects return `404` or `403` according to the endpoint's information-disclosure policy.

## Planned folder structure

```text
AI-Customer-Support-Platform/
├── backend/
│   ├── config/                  # settings, URLs, ASGI/WSGI
│   ├── users/                   # roles, profiles, auth
│   ├── tickets/                 # ticket, message, assignment, note domain
│   ├── knowledge_base/          # articles and retrieval
│   ├── intelligence/            # validated AI analysis and provider adapter
│   ├── analytics/               # scoped aggregates
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/components/
│   ├── src/context/
│   ├── src/pages/
│   ├── src/services/
│   └── src/styles.css
├── docs/                         # API collection and architecture assets
├── .env.example
└── README.md
```

## Development roadmap

1. **Foundation and authentication (Phase 1, implemented here):** Django/DRF project, custom role-aware user model, customer registration, JWT login with HTTP-only refresh cookie, current-user endpoint, API health, connected React auth shell, and auth tests.
2. **Support domain:** categories, ticket lifecycle, messages, assignment audit trail, internal notes, role/ownership permissions, list filters, and ticket API tests.
3. **AI intelligence:** provider adapter, schema-constrained and validated classification, deterministic priority safeguards, sentiment, summary, keyword extraction, graceful provider failure, and analysis tests.
4. **Knowledge and response suggestions:** article search/retrieval, source-grounded prompts, customer/message context, regenerate/edit/send agent workflow, and hallucination/authorization tests.
5. **Dashboards and analytics:** role-scoped React dashboards, ticket workbench, filters, charts, responsive states, and analytics endpoints.
6. **Production readiness:** Docker Compose with MySQL, production settings, Gunicorn, Postman collection, sample/development seed command, deployment guidance, full regression suite, and operational hardening.

## Phase 1: Foundation and authentication

### Implemented

- Django 5.2, DRF, Simple JWT, CORS, and OpenAPI configuration.
- Custom email-based user model with customer, agent, and admin roles; customer and agent profiles; and departments.
- Customer-only self-registration; elevated accounts must be created through trusted admin provisioning.
- Short-lived access JWT and rotated refresh JWT stored in an HTTP-only cookie.
- Quiet session restoration distinguishes a missing/expired session from an API outage without generating expected unauthorized console errors.
- React login, registration, protected dashboard shell, role display, and API connection status.
- API documentation and focused registration, role-escalation, token, refresh, and permission tests.

### Local setup (Windows PowerShell)

Backend, from `backend`:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Set SECRET_KEY. For a local quick start, set DB_ENGINE=django.db.backends.sqlite3 in .env.
python manage.py migrate
python manage.py test
python manage.py runserver
```

Frontend, from `frontend`:

```powershell
npm install
Copy-Item .env.example .env.local
npm run dev
```

The React app uses `VITE_API_BASE_URL` (default `http://127.0.0.1:8000/api`). The backend `.env.example` is configured for MySQL; SQLite is supported only as a local development/test convenience. In production, set a unique `SECRET_KEY`, `DEBUG=False`, explicit hosts/CORS origins, MySQL credentials, and HTTPS.

### Test cases

| Case | Expected result |
|---|---|
| Register with valid email/password | `201`; customer role and profile created; password hashed |
| Register while submitting `role=admin` | `201`; role remains customer |
| Login with valid credentials | `200`; access token returned; refresh cookie is HTTP-only |
| Login with invalid credentials | `401`; stable JSON error response |
| Refresh with refresh cookie | `200`; new access token; rotated refresh cookie |
| Session restore without a cookie | `200`; `{"authenticated":false}` |
| Registration with missing names or invalid email/password | `400`; field validation errors |
| Request current user without a token | `401` |
| Request current user with access token | `200`; role/profile identity returned |
| Logout with a valid or invalid cookie | `204`; refresh cookie revoked/cleared |
| API health request | `200` with `{"status":"ok"}` |
| Configured frontend origin calls API | CORS allows the configured origin |

## Not yet implemented

Ticket CRUD, ticket AI classification, LLM provider integration, knowledge-base retrieval, analytics charts, Docker, sample tickets, and production deployment configuration are deliberately staged for later phases. No static tickets or AI results are presented as live backend data.
