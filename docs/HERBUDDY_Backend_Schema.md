# Backend Schema
## HERBUDDY — AI-Powered Women's Healthcare Platform

**Version:** 1.0
**Status:** Draft
**Owner:** Harini
**Related Documents:** HERBUDDY PRD v1.0, HERBUDDY TRD v1.0
**Database:** PostgreSQL 15+
**Last Updated:** August 9, 2026

---

## 1. Schema Design Principles

- Every health-data table scopes to `user_id` with `ON DELETE CASCADE` — supports full account deletion (PRD FR-12) with no orphaned records
- `soft_deleted_at` is included on user-facing records so individual entries can be recovered/undone briefly, but account deletion itself performs a **hard delete** (per TRD Section 7)
- Risk and AI-assistant logic is **versioned** (`ruleset_version`, `model_version`) so past outputs remain explainable even after logic changes
- UUID primary keys throughout (avoids sequential ID enumeration on sensitive health data)
- All timestamps stored in UTC (`timestamptz`)

---

## 2. Entity Relationship Overview

```
users ──1:N── cycle_logs
users ──1:N── symptom_logs ──N:1── symptom_types
users ──1:N── risk_assessments
users ──1:N── assistant_conversations ──1:N── assistant_messages
users ──1:N── reports
users ──1:1── notification_preferences
users ──1:1── health_profiles
```

---

## 3. Table Definitions

### 3.1 `users`

```sql
CREATE TABLE users (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email               CITEXT UNIQUE NOT NULL,
    password_hash       TEXT NOT NULL,
    auth_provider       TEXT NOT NULL DEFAULT 'password', -- 'password' | 'google'
    email_verified_at   TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_login_at       TIMESTAMPTZ,
    is_active           BOOLEAN NOT NULL DEFAULT true
);

CREATE INDEX idx_users_email ON users (email);
```

### 3.2 `health_profiles`

```sql
CREATE TABLE health_profiles (
    user_id                 UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    age                     SMALLINT,
    average_cycle_length    SMALLINT,       -- user-reported estimate, days
    average_period_length   SMALLINT,       -- days
    known_conditions        TEXT[],         -- e.g. {'pcos','thyroid'} — optional, self-reported
    health_goals            TEXT[],         -- e.g. {'track_cycle','monitor_condition'}
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

### 3.3 `cycle_logs`

```sql
CREATE TABLE cycle_logs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    start_date      DATE NOT NULL,
    end_date        DATE,
    flow_intensity  TEXT,                    -- 'light' | 'medium' | 'heavy' | 'spotting'
    notes           TEXT,
    source           TEXT NOT NULL DEFAULT 'manual', -- 'manual' | 'predicted_confirmed'
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    soft_deleted_at TIMESTAMPTZ,

    CONSTRAINT chk_cycle_dates CHECK (end_date IS NULL OR end_date >= start_date)
);

CREATE INDEX idx_cycle_logs_user_date ON cycle_logs (user_id, start_date DESC)
    WHERE soft_deleted_at IS NULL;
```

### 3.4 `symptom_types` (reference/lookup table)

```sql
CREATE TABLE symptom_types (
    id          SMALLSERIAL PRIMARY KEY,
    category    TEXT NOT NULL,     -- 'physical' | 'mood' | 'skin' | 'sleep' | 'digestion'
    label       TEXT NOT NULL,     -- 'Cramps', 'Fatigue', 'Acne', etc.
    is_red_flag BOOLEAN NOT NULL DEFAULT false  -- flags symptoms that trigger assistant escalation
);
```

### 3.5 `symptom_logs`

```sql
CREATE TABLE symptom_logs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    symptom_type_id SMALLINT NOT NULL REFERENCES symptom_types(id),
    log_date        DATE NOT NULL,
    severity        SMALLINT NOT NULL CHECK (severity BETWEEN 1 AND 3), -- 1 mild, 2 moderate, 3 severe
    cycle_phase     TEXT,          -- computed at write time: 'menstrual'|'follicular'|'ovulatory'|'luteal'
    cycle_day       SMALLINT,      -- computed at write time
    notes           TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    soft_deleted_at TIMESTAMPTZ
);

CREATE INDEX idx_symptom_logs_user_date ON symptom_logs (user_id, log_date DESC)
    WHERE soft_deleted_at IS NULL;
CREATE INDEX idx_symptom_logs_type ON symptom_logs (symptom_type_id);
```

### 3.6 `risk_assessments`

```sql
CREATE TABLE risk_assessments (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id               UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    condition_type        TEXT NOT NULL,   -- 'pcos' | 'anemia' | 'hormonal_imbalance'
    risk_band             TEXT NOT NULL,   -- 'low' | 'moderate' | 'elevated' | 'insufficient_data'
    score_raw             NUMERIC(5,2),    -- internal weighted score, not shown raw to users
    contributing_factors  JSONB NOT NULL DEFAULT '[]', -- [{ "factor": "...", "weight": 0.3 }, ...]
    ruleset_version       TEXT NOT NULL,   -- e.g. 'pcos-rules-v1.2'
    generated_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_risk_user_condition_time
    ON risk_assessments (user_id, condition_type, generated_at DESC);
```

### 3.7 `assistant_conversations`

```sql
CREATE TABLE assistant_conversations (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title       TEXT,             -- auto-derived from first message, editable
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    archived_at TIMESTAMPTZ
);

CREATE INDEX idx_assistant_conv_user ON assistant_conversations (user_id, created_at DESC);
```

### 3.8 `assistant_messages`

```sql
CREATE TABLE assistant_messages (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id  UUID NOT NULL REFERENCES assistant_conversations(id) ON DELETE CASCADE,
    role             TEXT NOT NULL,       -- 'user' | 'assistant' | 'system_redflag'
    content          TEXT NOT NULL,
    triggered_redflag BOOLEAN NOT NULL DEFAULT false,
    model_version    TEXT,                -- e.g. 'herbuddy-assistant-v1'
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_assistant_msg_conv ON assistant_messages (conversation_id, created_at);
```

### 3.9 `reports`

```sql
CREATE TABLE reports (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    period_start  DATE NOT NULL,
    period_end    DATE NOT NULL,
    file_url      TEXT NOT NULL,          -- object storage path
    share_token   TEXT UNIQUE,            -- nullable; set when a share link is generated
    share_expires_at TIMESTAMPTZ,
    generated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_reports_user ON reports (user_id, generated_at DESC);
CREATE UNIQUE INDEX idx_reports_share_token ON reports (share_token) WHERE share_token IS NOT NULL;
```

### 3.10 `notification_preferences`

```sql
CREATE TABLE notification_preferences (
    user_id                 UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    period_reminder         BOOLEAN NOT NULL DEFAULT true,
    symptom_log_reminder    BOOLEAN NOT NULL DEFAULT true,
    wellness_tips           BOOLEAN NOT NULL DEFAULT true,
    insight_ready_alert     BOOLEAN NOT NULL DEFAULT true,
    reminder_frequency      TEXT NOT NULL DEFAULT 'daily', -- 'daily' | 'every_other_day' | 'off'
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

### 3.11 `audit_logs` (security/compliance — Section 7 of TRD)

```sql
CREATE TABLE audit_logs (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id      UUID REFERENCES users(id) ON DELETE SET NULL,
    actor_type   TEXT NOT NULL,      -- 'user' | 'system' | 'admin'
    action       TEXT NOT NULL,      -- 'risk_assessment_viewed', 'account_deleted', etc.
    metadata     JSONB,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_audit_logs_user_time ON audit_logs (user_id, created_at DESC);
```

---

## 4. Key Relationships & Constraints Summary

| Parent | Child | On Delete | Notes |
|---|---|---|---|
| `users` | `health_profiles` | CASCADE | 1:1 |
| `users` | `cycle_logs` | CASCADE | 1:N |
| `users` | `symptom_logs` | CASCADE | 1:N |
| `users` | `risk_assessments` | CASCADE | 1:N, append-only (never updated, only superseded by new rows) |
| `users` | `assistant_conversations` | CASCADE | 1:N |
| `assistant_conversations` | `assistant_messages` | CASCADE | 1:N |
| `users` | `reports` | CASCADE | 1:N |
| `users` | `notification_preferences` | CASCADE | 1:1 |
| `symptom_types` | `symptom_logs` | RESTRICT (lookup table) | N:1 |

**Design note:** `risk_assessments` is intentionally **append-only** rather than updated in place — each new assessment is a new row. This preserves the risk-history trend view (App Flow Section 7) and keeps every past result explainable against the `ruleset_version` that produced it.

---

## 5. Computed / Derived Fields

These are computed at write-time or read-time by the application layer, not stored redundantly beyond what's noted:

- `symptom_logs.cycle_phase` / `cycle_day` — computed against the user's most recent `cycle_logs` entries at the time of logging, stored for historical accuracy (so a later change to cycle-length assumptions doesn't rewrite past phase labels)
- Next-period prediction, fertile window — **not stored**; computed on read from `cycle_logs` history (keeps prediction logic swappable per TRD Section 3.2 without a data migration)
- `risk_assessments.score_raw` — internal only, never exposed via API; only `risk_band` and `contributing_factors` are returned to clients

---

## 6. Data Retention & Deletion

```sql
-- Account deletion: hard-delete cascade (triggered by application, not just relying on FK cascade blindly —
-- app layer confirms password + generates an audit_logs entry before this runs)
DELETE FROM users WHERE id = :user_id;
-- CASCADE handles health_profiles, cycle_logs, symptom_logs, risk_assessments,
-- assistant_conversations (+ messages via nested cascade), reports, notification_preferences

-- Object storage cleanup (reports/report PDFs) handled by application layer
-- after DB delete confirms, since file_url references live outside Postgres
```

- Soft-deleted individual entries (`soft_deleted_at`) are purged permanently after a grace period (e.g., 30 days) via a scheduled job — not kept indefinitely
- `audit_logs.user_id` uses `ON DELETE SET NULL` rather than CASCADE, so deletion events themselves remain auditable without retaining the user's other data

---

## 7. Indexing Strategy Summary

- All user-scoped tables indexed on `(user_id, <date/time column> DESC)` — the dominant query pattern is "this user's recent history"
- Partial indexes (`WHERE soft_deleted_at IS NULL`) keep indexes lean and exclude soft-deleted rows from the common-path queries
- `share_token` uniquely indexed for O(1) lookup on report share links
- No indexes on `risk_assessments.score_raw` or other internal-only fields — not queried by the API layer

---

## 8. Open Schema Questions

- Should `symptom_types` support user-defined custom symptoms (v2), requiring a `user_id NULLABLE` column to distinguish system-defined vs. custom entries?
- Does `assistant_messages.content` need field-level encryption beyond at-rest DB encryption, given the sensitivity of health conversations?
- Will multi-device sync require a `device_id`/`sync_version` column on logging tables, or is last-write-wins (per TRD Section 7 infra notes) sufficient for v1?
