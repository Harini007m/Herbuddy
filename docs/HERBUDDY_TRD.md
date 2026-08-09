# Technical Requirements Document (TRD)
## HERBUDDY — AI-Powered Women's Healthcare Platform

**Version:** 1.0
**Status:** Draft
**Owner:** Harini
**Related Document:** HERBUDDY PRD v1.0
**Last Updated:** August 9, 2026

---

## 1. Purpose & Scope

This TRD translates the HERBUDDY PRD into concrete technical specifications: architecture, data models, APIs, ML/AI design, infrastructure, security, and testing requirements. It is intended for engineering implementation and technical review.

---

## 2. System Architecture

### 2.1 High-Level Architecture

```
┌──────────────────┐     ┌──────────────────┐
│   Web Client       │     │   Mobile Client    │
│   (Next.js)        │     │   (Flutter)         │
└─────────┬─────────┘     └─────────┬─────────┘
          │                          │
          └───────────┬──────────────┘
                       │  HTTPS / REST (JSON)
                       ▼
            ┌─────────────────────┐
            │   API Gateway / BFF   │
            │      (FastAPI)         │
            └──────────┬───────────┘
                        │
     ┌──────────────┬───┴────────────┬───────────────┐
     ▼               ▼                ▼                ▼
┌──────────┐  ┌──────────────┐  ┌─────────────┐  ┌──────────────┐
│  Auth      │  │ Cycle/Symptom  │  │ Risk Engine  │  │ AI Assistant   │
│  Service   │  │ Service         │  │ Service       │  │ Service (LLM)  │
└─────┬────┘  └──────┬───────┘  └──────┬──────┘  └──────┬───────┘
      │              │                  │                │
      └──────────────┴──────────────────┴────────────────┘
                             │
                             ▼
                  ┌───────────────────────┐
                  │   PostgreSQL (primary)  │
                  │   + Object Storage       │
                  │   (reports, exports)      │
                  └───────────────────────┘
```

### 2.2 Architectural Style
- **Backend:** Modular monolith at launch (FastAPI, organized as service modules: Auth, Tracking, Risk Engine, AI Assistant, Reporting, Notifications). Structured so modules can be extracted into microservices later if scale requires it.
- **Frontend:** Next.js (web) as the primary interface, Flutter for mobile, both consuming the same REST API.
- **AI Layer:** Separated as its own internal service boundary so the LLM/ML components can be swapped, versioned, or scaled independently of core CRUD logic.

---

## 3. Component Breakdown

### 3.1 Auth Service
- Email/password + optional OAuth (Google) sign-in
- JWT access token + refresh token flow
- Password hashing via bcrypt/argon2
- Account recovery flow (email-based reset)

### 3.2 Cycle & Symptom Tracking Service
- CRUD for cycle logs (start date, end date, flow intensity)
- CRUD for symptom logs (type, severity, timestamp, free-text note)
- Cycle prediction module:
  - Rule-based baseline (average of last N cycles) for v1
  - Upgradeable to a statistical/ML model (e.g., regression or lightweight time-series model) once sufficient historical data exists
- Symptom-cycle phase correlation logic (tags each symptom entry with computed cycle-day/phase at write time)

### 3.3 Risk Assessment Engine
- Input: aggregated cycle regularity data, symptom frequency/severity, user-reported profile data (age, known conditions, lifestyle factors — all optional)
- Logic: hybrid approach
  - **v1:** rule-based scoring (weighted checklist per condition, based on established clinical screening indicators for PCOS/anemia/hormonal imbalance)
  - **v2+:** ML classifier trained on aggregated/anonymized in-app data + public health datasets, used to refine weighting, not replace the rule-based explainability layer
- Output: a risk-band (e.g., low/moderate/elevated) per condition + human-readable explanation of contributing factors, never a numeric "diagnosis probability" without context
- Every risk output is generated with a paired disclaimer and recommendation object (e.g., `{ risk_band, explanation, recommended_action, disclaimer }`)

### 3.4 AI Assistant Service
- Wraps a Hugging Face-hosted or Hugging Face Inference API-served LLM (or an equivalent hosted model), fine-tuned/prompt-engineered for women's health Q&A
- **Context injection:** assistant calls retrieve the user's recent cycle/symptom summary (not raw records) to ground responses
- **Guardrail layer** (critical, sits between LLM and user):
  - System-prompt constraints: no diagnosis, no medication dosing, no treatment prescriptions
  - Red-flag symptom detector (e.g., severe pain, heavy bleeding, fainting) triggers a hard-coded "seek medical care" response, bypassing free-form generation
  - Output filtering/moderation pass before returning response to client
- Conversation history stored per-user for continuity, with user-controlled deletion

### 3.5 Reporting Service
- Aggregates cycle, symptom, and risk data over a selected period
- Generates PDF report (server-side rendering, e.g., WeasyPrint or a headless-browser-based renderer)
- Supports export (download) and optional secure share-link generation with expiry

### 3.6 Notification Service
- Scheduled jobs (cycle reminders, symptom logging nudges, wellness tips)
- Push notifications via FCM (mobile) and web push (browser, optional for v1)

---

## 4. Data Model (Core Entities)

| Entity | Key Fields |
|---|---|
| **User** | id, email, password_hash, created_at, profile (age, health_goals, opt-in flags) |
| **CycleLog** | id, user_id, start_date, end_date, flow_intensity, notes |
| **SymptomLog** | id, user_id, date, symptom_type, severity, cycle_phase (computed), notes |
| **RiskAssessment** | id, user_id, condition_type, risk_band, contributing_factors[], generated_at |
| **AssistantConversation** | id, user_id, messages[] (role, content, timestamp) |
| **Report** | id, user_id, period_start, period_end, file_url, generated_at |
| **NotificationPreference** | id, user_id, type, frequency, enabled |

All health-related tables reference `user_id` with cascading soft-delete to support full account/data deletion (FR-12 in PRD).

---

## 5. API Design (Representative Endpoints)

```
POST   /auth/register
POST   /auth/login
POST   /auth/refresh
DELETE /auth/account                     # full account + data deletion

GET    /cycles
POST   /cycles
PATCH  /cycles/{id}
DELETE /cycles/{id}
GET    /cycles/prediction                # next period / fertile window

GET    /symptoms
POST   /symptoms
PATCH  /symptoms/{id}
DELETE /symptoms/{id}

GET    /risk-assessment                  # latest risk bands per condition
GET    /risk-assessment/history

POST   /assistant/message                # send message, get AI response
GET    /assistant/history

POST   /reports/generate
GET    /reports/{id}
GET    /reports/{id}/download

GET    /notifications/preferences
PATCH  /notifications/preferences
```

All endpoints require a valid JWT (except `/auth/register`, `/auth/login`) and are scoped to the authenticated user only — no cross-user data access at the API layer.

---

## 6. AI/ML Requirements

### 6.1 Risk Scoring Model
- v1: deterministic, explainable, rule-based (auditable weight table, versioned)
- Requires clinical-reference-backed indicator lists for PCOS, anemia, and hormonal imbalance (to be reviewed against public health guidelines, not invented ad hoc)
- Every model/ruleset version stored with a version tag so historical assessments remain explainable even after logic updates

### 6.2 Conversational Assistant
- Base: Hugging Face-hosted instruction-tuned LLM
- Prompt-engineered system instructions enforcing: no diagnosis, no prescriptions, empathetic tone, redirect-to-professional-care for red flags
- Context window: recent N cycle/symptom summaries + conversation history (token-budget managed)
- Logging of assistant interactions for QA/safety review (with privacy safeguards — see Section 7)

### 6.3 Model Evaluation
- Golden-set test cases for red-flag symptom detection (must-pass before any assistant deployment)
- Periodic manual review sampling of assistant outputs for medical-safety compliance

---

## 7. Security & Privacy Requirements

- **Encryption:** TLS 1.2+ in transit; AES-256 at rest for the database and object storage
- **Data minimization:** AI assistant receives summarized context, not full raw health records, wherever possible
- **Access control:** Row-level scoping by `user_id`; no admin dashboard access to raw health data without explicit audit logging
- **Data retention & deletion:** Hard-delete pipeline for account deletion requests (not soft-delete-only) within a defined SLA (e.g., 30 days)
- **Anonymization:** Any data used for model training/improvement must be aggregated/de-identified, with explicit user opt-in
- **Compliance posture:** Design to HIPAA/GDPR-equivalent standards even prior to formal certification (informs architecture, not a substitute for legal review)
- **Audit logging:** All access to risk-assessment and AI-assistant subsystems logged for traceability

---

## 8. Infrastructure & DevOps

| Concern | Approach |
|---|---|
| Hosting | Cloud provider (e.g., AWS/GCP/Azure) — containerized services |
| CI/CD | Automated build/test/deploy pipeline (e.g., GitHub Actions) |
| Environments | Dev → Staging → Production, with isolated databases |
| Monitoring | Application performance monitoring + error tracking (e.g., Sentry) |
| Logging | Centralized structured logging, PII-redacted by default |
| Backups | Automated daily DB backups with encryption |
| Scaling | Horizontal scaling for API layer; async task queue (e.g., Celery/RQ) for report generation and notification jobs |

---

## 9. Testing Requirements

- **Unit tests:** Core services (cycle prediction math, risk scoring logic, auth flows)
- **Integration tests:** API contract tests across frontend–backend boundary
- **AI safety tests:** Red-flag detection golden set (must maintain 100% pass rate before deploy)
- **Security tests:** Auth/session handling, access-control boundary tests, dependency vulnerability scanning
- **Load testing:** API layer under concurrent logging/prediction requests
- **Cross-platform tests:** Web (Next.js) and mobile (Flutter) parity checks for core flows

---

## 10. Technical Risks & Mitigations

| Risk | Mitigation |
|---|---|
| LLM produces unsafe/medical-advice-like output | Hard guardrail layer + red-flag interceptor before LLM output reaches user |
| Cycle prediction inaccurate with sparse data | Fall back to general population averages until user has 3+ logged cycles; clearly label confidence |
| Health data breach | Encryption at rest/in transit, minimal retention, strict access control, regular security review |
| Risk model reinforces bias across body types/demographics | Rule-based transparency layer + periodic fairness review as ML components are introduced |
| Scaling AI assistant costs | Cache common Q&A patterns, rate-limit per user, monitor token usage |

---

## 11. Open Technical Questions

- Which cloud provider and managed DB service will be used?
- Will the AI assistant run via Hugging Face Inference Endpoints (managed) or self-hosted inference?
- What is the minimum data volume/timeframe required before enabling ML-based (vs. rule-based) risk scoring?
- Is a dedicated mobile push notification backend needed at MVP, or can it be deferred to Phase 3 per the PRD roadmap?
