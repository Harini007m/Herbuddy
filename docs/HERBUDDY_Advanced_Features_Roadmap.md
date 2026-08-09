# HERBUDDY — Advanced Features Roadmap
## Combined PRD · TRD · App Flow · UI/UX Brief · Backend Schema · Implementation Plan

**Version:** 1.1 (Phase 2+ / Post-Submission Roadmap)
**Owner:** Harini
**Scope:** This document covers **only** the advanced features beyond the v1 submission build. It assumes the v1 PRD, TRD, App Flow, UI/UX Brief, and Backend Schema (already submitted) as the foundation, and extends each in place.
**Last Updated:** August 9, 2026

---

# 1. PRD — Advanced Features

### 1.1 Purpose
v1 proved the core loop: track → assess risk (rule-based) → get AI guidance. This phase deepens accuracy, clinical credibility, and platform maturity without changing the product's core promise — early, explainable, non-alarming health awareness.

### 1.2 Feature Set & Goals

**AI & Predictive Intelligence**
- **ML-based cycle prediction** — improve next-period/fertile-window accuracy beyond average-based math as a user logs more history
- **ML-refined risk scoring** — a trained classifier that adjusts the existing rule weights rather than replacing them, so every score stays explainable
- **Symptom pattern clustering** — surface correlations the user hasn't consciously noticed (e.g., a symptom reliably preceding period onset)
- **Personalized AI assistant memory** — the assistant recalls prior conversations and logged trends, not just the current session

**Clinical & Health Depth**
- **Doctor-facing report mode** — a clinical-register export variant of the existing report, built for sharing with a provider
- **Lab result integration** — manual entry of lab values (e.g., ferritin, TSH, hormone panels) as an additional risk-engine input
- **Medication/supplement tracking** — log intake, correlate against symptom trends
- **Fertility & pregnancy planning module** — a distinct, opt-in module; explicitly separate from the core cycle/risk experience

**Personalization & Engagement**
- **Adaptive wellness recommendations** — recommendations that improve based on which past suggestions the user engaged with
- **Cycle-phase-aware notifications** — reminder timing personalized to the user's own logging patterns
- **Multi-language support**

**Platform & Infrastructure**
- **Real-time multi-device sync** with real conflict resolution
- **Wearable integration** (sleep, heart rate, temperature)
- **Offline-first architecture**
- **Audit logging & compliance dashboard**

**Trust & Safety Depth**
- **Expanded red-flag detection** — classifier-based instead of keyword-based, same hard-coded safe fallback
- **Clinician review loop** — periodic human review of AI outputs and risk-rule accuracy

### 1.3 Non-Goals (this phase)
- Replacing the rule-based risk engine outright (ML always augments, never replaces, for explainability)
- Prescriptive/diagnostic claims of any kind — still an awareness platform, not a diagnostic one
- Building fertility/pregnancy tracking as anything but a clearly separated, opt-in module

### 1.4 Success Metrics
- Prediction error reduction (predicted vs. actual period start) vs. v1 baseline
- % of risk assessments where ML adjustment and rule-based baseline agree (divergence tracked, not hidden)
- Clinician-review pass rate on sampled AI assistant conversations
- Opt-in rate and retention for lab-integration and fertility-module users (separate cohorts)

---

# 2. TRD — Advanced Features

### 2.1 ML-Based Cycle Prediction
- Model: lightweight time-series approach (e.g., weighted moving average with seasonality, or a small regression model) — deliberately not a deep model; interpretability and small-data performance matter more than raw accuracy given per-user data is sparse (a handful of cycles)
- Cold start: falls back to v1's average-based math until a user has a minimum history threshold (e.g., 3+ logged cycles), matching the existing TRD fallback behavior
- Training scope: **per-user model**, not a global model on raw personal data — avoids cross-user data pooling concerns; a global model may only be trained on aggregated/anonymized data if pursued later

### 2.2 ML-Refined Risk Scoring
- Architecture: rule-based engine remains the system of record; ML output is a **secondary adjustment layer** that nudges the rule-based weight table within bounded limits, logged alongside the rule-based score
- `risk_assessments.contributing_factors` (existing JSONB field) extended to include an `ml_adjustment` object showing the delta and its basis — preserves the versioned-explainability principle from v1
- Divergence handling: if ML and rule-based scores disagree beyond a threshold, default to showing the **more conservative (higher-attention)** result, never silently averaged down

### 2.3 Symptom Pattern Clustering
- Batch job (not real-time): periodically scans a user's `symptom_logs` for statistically notable timing correlations (e.g., symptom X occurring in the same 3-day window across ≥3 cycles)
- Output stored as a new `pattern_insights` record type, surfaced as a distinct card, separate from formal risk assessments — patterns are observational, not risk signals, and must not be visually conflated with the risk-band system

### 2.4 AI Assistant Memory
- Extends existing `assistant_conversations`/`assistant_messages` tables: adds a lightweight **summarization pass** that condenses older conversations into a compact context object, refreshed periodically, so the assistant can reference history without re-reading full transcripts each call (token budget management)
- Memory content still subject to the same guardrail layer — memory never bypasses the red-flag interceptor

### 2.5 Doctor-Facing Reports
- New `report_variant` field on `reports` (`'patient' | 'clinical'`)
- Clinical variant: strips conversational copy, uses clinical terminology, includes `ruleset_version`/methodology footnotes for transparency to a provider

### 2.6 Lab Result Integration
- New `lab_results` table: `user_id, test_type, value, unit, reference_range, test_date, source ('manual')`
- Risk engine extended to accept optional lab inputs as additional weighted factors — engine must degrade gracefully (as v1 does for missing data) when no lab data exists

### 2.7 Medication/Supplement Tracking
- New `medication_logs` table: `user_id, name, dosage, frequency, start_date, end_date, notes`
- Correlated against `symptom_logs` the same way cycle-phase correlation works today — reuses existing correlation pattern, not a new subsystem

### 2.8 Fertility & Pregnancy Module
- Built as a **separate module/route namespace**, opt-in via `health_profiles.health_goals`
- Distinct data model (ovulation-focused, not period-focused) — does not overload existing `cycle_logs` semantics

### 2.9 Adaptive Recommendations
- New `recommendation_events` table logs impressions + engagement (viewed/dismissed/acted-on) per suggestion
- Simple engagement-weighted ranking (not a complex bandit algorithm) picks future suggestions — keep this explainable too

### 2.10 Notifications, Multi-Language, Multi-Device Sync, Wearables, Offline-First, Audit Dashboard
- **Notifications:** scheduling logic reads from user's historical logging timestamps (already stored) rather than fixed times
- **Multi-language:** standard i18n library integration on frontend; backend stays language-agnostic (returns keys, not hardcoded strings, for system-generated copy)
- **Multi-device sync:** introduce `device_id` + `updated_at` vector on syncable tables; move from last-write-wins to a simple conflict-surfacing UI ("this entry was edited on two devices — choose which to keep") rather than silent merge logic, which is safer for health data
- **Wearables:** new `wearable_readings` table (`user_id, metric_type, value, recorded_at, source_device`) ingested via provider APIs (e.g., Google Fit/Apple Health), feeding into symptom correlation as an additional signal, never a replacement for self-reported logs
- **Offline-first:** local queue + sync worker on both Next.js (IndexedDB) and Flutter (local SQLite) clients, syncing against the `updated_at` vector above
- **Audit dashboard:** builds directly on the `audit_logs` table already in the v1 schema — an internal-only admin view, not user-facing

### 2.11 Expanded Red-Flag Detection
- Replace keyword-matching with a small, purpose-trained classifier for urgent-symptom phrasing (broader coverage, less brittle to phrasing variation)
- Classifier sits **in front of** the existing hard-coded safe-fallback response — architecture unchanged, only the trigger mechanism improves; the fallback response itself is never generated by the LLM

### 2.12 Clinician Review Loop
- Sampling job pulls a random subset of `assistant_messages` (anonymized) + risk assessment outputs into a review queue
- Review outcomes logged and feed back into: (a) guardrail keyword/classifier tuning, (b) rule-weight adjustments in the risk engine — a manual, versioned process, not automated retraining

---

# 3. App Flow — Advanced Features

### 3.1 New/Extended Screens

| Screen | Entry Point | Purpose |
|---|---|---|
| **Pattern Insights** | New card on Insights tab | Shows clustered symptom-timing correlations, visually distinct from risk cards |
| **Assistant Memory Indicator** | Small inline note in Assistant chat | "I remember you mentioned X last month" — transparent about what's being recalled |
| **Doctor Report Toggle** | Reports → Generate screen | Toggle between "For me" / "For my doctor" before generating |
| **Lab Results** | New tab under Track → Labs | Add/view manual lab entries |
| **Medications** | New tab under Track → Medications | Add/view medication/supplement logs |
| **Fertility Mode** | Opt-in from Profile → Health Goals | Separate mini-flow: ovulation tracking, distinct dashboard state |
| **Sync Conflict Resolver** | Triggered automatically on detected conflict | "This was edited on two devices" comparison screen |
| **Wearable Connect** | Profile → Connected Devices | OAuth-style connect flow to Health/Fit providers |
| **Admin Audit Dashboard** | Separate admin-only route, not in main nav | Internal use only |

### 3.2 Updated Flow: Risk Assessment (with ML layer)
1. User views Insights → Risk Detail (unchanged from v1)
2. **New:** a small "refined by pattern analysis" tag appears when the ML adjustment layer has modified the base rule-based score
3. Tapping the tag shows a plain-language explanation of what changed and why (not raw model internals) — keeps the "never a black box" principle from v1 intact

### 3.3 Updated Flow: AI Assistant (with memory + expanded guardrails)
1. Same chat flow as v1
2. **New:** first message in a new conversation may include a brief context recall ("Last time we talked about your fatigue — has that changed?") — always visibly sourced, never presented as if the assistant "just knows"
3. Red-flag path unchanged in UX (hard interrupt, fixed safety response) — only the detection mechanism behind it changes

---

# 4. UI/UX Design Brief — Advanced Features

### 4.1 Extending the Existing System
All advanced features **inherit** the v1 token system (phase-arc motif, warm-neutral palette, Fraunces/Inter/Plex Mono type roles) — no new visual language is introduced. New surfaces are differentiated by **placement and labeling**, not by new colors or components, to avoid diluting the phase-arc as the product's one signature element.

### 4.2 New Pattern: Distinguishing "Insight" from "Risk"
Pattern Insights (Section 3.1) must be visually distinct from Risk cards to prevent users from misreading an observational pattern as a health risk:
- Risk cards: use `--color-risk-*` tokens, include the existing disclaimer language
- Pattern Insight cards: use a neutral `--color-surface` card with a small `--color-accent-action` icon only — no risk-band coloring at all, softer framing copy ("You might notice…" rather than "Risk: …")

### 4.3 Doctor-Facing Report Styling
Deliberately **breaks** from the warm consumer palette — clinical variant uses a plain, high-contrast, print-optimized layout (black text, white background, minimal color) since it leaves the app's emotional context and enters a medical setting. This is an intentional exception to the "one consistent system" rule, justified by audience change.

### 4.4 Sync Conflict Resolver
Must avoid feeling alarming (this is a data question, not an error) — use the same calm visual language as risk-band "moderate" state, side-by-side comparison layout, plain-language timestamps ("edited on your phone at 3:02 PM" vs. "edited on web at 3:05 PM").

### 4.5 Accessibility Additions
- Wearable/lab data entry forms must support the same touch-target and contrast minimums as v1 core forms
- Admin audit dashboard exempt from the "warm consumer" tone requirement (internal tool) but still meets baseline contrast/focus-state accessibility standards

---

# 5. Backend Schema — Advanced Features (New/Modified Tables)

```sql
-- Symptom pattern clustering output
CREATE TABLE pattern_insights (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    pattern_type    TEXT NOT NULL,          -- 'symptom_timing_correlation'
    description     TEXT NOT NULL,
    confidence      NUMERIC(4,3),           -- internal, not shown raw to users
    supporting_data JSONB NOT NULL DEFAULT '[]',
    generated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Lab results (manual entry)
CREATE TABLE lab_results (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    test_type       TEXT NOT NULL,          -- e.g. 'ferritin', 'tsh', 'estrogen'
    value           NUMERIC(10,3) NOT NULL,
    unit            TEXT NOT NULL,
    reference_range TEXT,
    test_date       DATE NOT NULL,
    source          TEXT NOT NULL DEFAULT 'manual',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Medication / supplement tracking
CREATE TABLE medication_logs (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name        TEXT NOT NULL,
    dosage      TEXT,
    frequency   TEXT,                       -- 'daily' | 'as_needed' | custom text
    start_date  DATE NOT NULL,
    end_date    DATE,
    notes       TEXT,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Adaptive recommendation engagement tracking
CREATE TABLE recommendation_events (
    id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id            UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    recommendation_key TEXT NOT NULL,       -- identifies the recommendation shown
    event_type         TEXT NOT NULL,       -- 'viewed' | 'dismissed' | 'acted_on'
    occurred_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Wearable data ingestion
CREATE TABLE wearable_readings (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    metric_type   TEXT NOT NULL,            -- 'sleep_hours' | 'resting_hr' | 'temperature'
    value         NUMERIC(10,3) NOT NULL,
    recorded_at   TIMESTAMPTZ NOT NULL,
    source_device TEXT NOT NULL,            -- 'google_fit' | 'apple_health' | ...
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Fertility module (separate namespace from cycle_logs)
CREATE TABLE fertility_logs (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id           UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    log_date          DATE NOT NULL,
    basal_temp        NUMERIC(4,2),
    ovulation_test    TEXT,                 -- 'negative' | 'positive' | 'peak'
    cervical_mucus    TEXT,
    intent            TEXT NOT NULL,        -- 'trying_to_conceive' | 'avoiding' | 'monitoring'
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Extend existing risk_assessments for ML layer (additive, non-breaking)
ALTER TABLE risk_assessments
    ADD COLUMN ml_model_version TEXT,
    ADD COLUMN ml_adjustment    JSONB;      -- { "delta": ..., "basis": "..." }

-- Extend existing reports for clinical variant
ALTER TABLE reports
    ADD COLUMN report_variant TEXT NOT NULL DEFAULT 'patient'; -- 'patient' | 'clinical'

-- Multi-device sync support (additive columns on syncable tables)
ALTER TABLE cycle_logs   ADD COLUMN device_id TEXT, ADD COLUMN sync_version INTEGER NOT NULL DEFAULT 1;
ALTER TABLE symptom_logs ADD COLUMN device_id TEXT, ADD COLUMN sync_version INTEGER NOT NULL DEFAULT 1;
```

**Design notes:**
- Every new table follows v1 conventions: UUID PK, `user_id` CASCADE delete, `created_at` timestamptz
- `risk_assessments` and `reports` are extended **additively** (new nullable/defaulted columns), not restructured — preserves backward compatibility with v1 rows
- `fertility_logs` is intentionally a separate table from `cycle_logs` rather than a shared/overloaded schema, per the PRD's non-goal of keeping fertility tracking cleanly opt-in and separate

---

# 6. Implementation Plan — Advanced Features

### 6.1 Sequencing Principle
Build in order of **(a) lowest risk to the already-working v1 system, (b) highest credibility gain.** ML/ranking features that touch the trusted risk engine come after simpler additive features that can't break what's already demoed and working.

### 6.2 Suggested Phases

**Phase A — Additive, low-risk (safe to build without touching existing logic) [COMPLETED ✅]**
1. [x] Lab results logging (new table, new form, read-only input into risk engine as optional signal)
2. [x] Medication/supplement tracking (same pattern)
3. [x] Doctor-facing report variant (new field + alternate render template)
4. [x] Pattern Insights (new read-only analysis job, clearly separate UI surface)

*Phase A Validation Verification Output:*
```
--- STARTING ADVANCED PHASE A VERIFICATION CHECKS ---
Migrated 'reports' table with 'report_variant' column.

Verifying manual Lab Results table...
 -> Logged Lab Result: ferritin = 22.500 ng/mL
[SUCCESS] Lab results logging verified.

Verifying Medication & Supplement logging table...
 -> Logged Medication: Iron Supplement (65mg), frequency: daily
[SUCCESS] Medication logging verified.

Verifying Doctor-Facing Clinical PDF Report compile...
 -> Generated Clinical Report Variant: clinical
[SUCCESS] Doctor-facing clinical report variant compilation verified.

Verifying Symptom Pattern Clustering analysis engine...
 -> Number of pattern clusters found: 0
[SUCCESS] Pattern Insights clustering logic verified.

Verifying cascade deletions across all advanced tables...
[SUCCESS] Cascade deletes verified.

--- ALL ADVANCED PHASE A CHECKS PASSED SUCCESSFULLY ---
```


**Phase B — Assistant depth**
5. Conversation summarization/memory layer
6. Expanded red-flag classifier (built and validated **alongside** the existing keyword list before switching over — never ship the new detector without A/B validating it catches everything the old one did)

**Phase C — Prediction & risk ML layer (highest care required)**
7. ML-based cycle prediction (per-user, with the existing average-based math kept as the guaranteed fallback)
8. ML-refined risk scoring (adjustment layer only, rule-based engine remains system of record; ship with the divergence-logging behavior from Section 2.2 from day one, not as an afterthought)

**Phase D — Platform maturity**
9. Multi-language support
10. Adaptive recommendations (engagement tracking first, ranking logic second)
11. Wearable integration
12. Multi-device sync + conflict resolution UI
13. Offline-first client work
14. Audit dashboard
15. Clinician review loop tooling

**Phase E — Scoped expansion**
16. Fertility & pregnancy module (deliberately last — it's the largest net-new surface area and the most explicitly separated from the core product)

### 6.3 What Must Never Regress
Every phase must preserve, unmodified in behavior:
- The rule-based risk engine as the explainable system of record
- The hard-coded red-flag safety fallback (detection method may evolve; the guaranteed non-LLM-generated safety response must not)
- The "insufficient data" graceful-degradation behavior for new users
- Full account/data deletion cascading correctly across every new table added

### 6.4 Validation Approach Per Phase
- Each new ML/classifier component ships behind the existing rule-based/keyword baseline running in parallel first (shadow mode), compared before it's allowed to affect what the user sees
- Any feature touching `risk_assessments` or the red-flag path requires a passing test table (same format as your v1 `test_demo.py` pre-demo suite) before merging
