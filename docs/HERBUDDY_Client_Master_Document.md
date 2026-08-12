# HERBUDDY
## Product & Technical Master Document — Client Presentation Edition

**Version:** 2.0
**Prepared for:** Client Presentation
**Prepared by:** Harini
**Status:** Current build verified and documented (✅) + proposed differentiators for roadmap discussion (🆕)
**Last Updated:** August 10, 2026

---

## How to Read This Document

Every feature below is marked:
- **✅ Built & Verified** — live in the current codebase, tested
- **🆕 Proposed** — not yet built, included here to show product depth and a credible path to market differentiation

This distinction is intentional and should stay visible in the client conversation. A client trusts a roadmap more when they can see exactly where the working product ends and the vision begins — conflating the two is what makes pitches feel inflated.

---

# 1. Executive Summary

HERBUDDY is an AI-powered women's reproductive health platform that turns everyday cycle and symptom tracking into early, explainable health awareness — without pretending to be a diagnostic tool. The market is full of period trackers; almost none combine **structured symptom logging + an explainable rule-based risk engine + a safety-guardrailed AI assistant** in one coherent, clinically-careful product. That combination — not any single feature — is HERBUDDY's actual differentiation, and it's already working end-to-end.

**What's already real:** full auth and onboarding, cycle/symptom/lab/medication logging, a three-condition rule-based risk engine with explainable contributing factors, an AI assistant with conversation memory and a two-layer (keyword + classifier) safety interceptor, patient and clinical PDF reports, pattern-insight clustering, and full data portability/deletion — across web and native mobile.

**What we're proposing next** is scoped in three tracks: deepening clinical credibility (ML-assisted scoring, lab-informed risk, provider connections), original differentiators that don't exist in mainstream trackers (a symptom-aware daily wellness score, a partner/support-person mode, voice logging, community-verified content), and platform maturity (multi-language, wearables, offline-first).

---

# 2. PRD — Product Requirements Document

## 2.1 Problem Statement
Reproductive health conditions like PCOS, anemia, and hormonal imbalance are chronically under-diagnosed — not for lack of symptoms, but because symptoms are dismissed as "normal," tracked nowhere, and never assembled into a pattern a user or doctor can act on. Most period-tracker apps optimize for calendar convenience, not health insight. HERBUDDY is built the other way around: logging exists to feed insight, not just to fill a calendar.

## 2.2 Target Users

| Persona | Description | Core Need |
|---|---|---|
| **The Tracker** | Wants a reliable, low-friction cycle tracker | Accurate predictions, simple daily logging |
| **The Concerned User** | Noticing symptoms, unsure if serious | Risk clarity without panic, a clear "see a doctor" signal |
| **The Proactive Planner** | Health-conscious, wants long-term data | Trends, reports, correlation insight |
| **The Newly Diagnosed** | Recently diagnosed with PCOS/anemia/hormonal condition | Ongoing monitoring, symptom-to-treatment correlation |
| **🆕 The Support Partner** | Spouse/parent/close friend wanting to support someone's care | Shared visibility (consent-based), gentle context, not raw medical data |

## 2.3 Feature Set

### Core Platform — ✅ Built & Verified
- Secure auth (JWT, PBKDF2 password hashing), onboarding wizard capturing age and cycle baseline
- Editable health profile and goals; simulated forgot-password flow
- Phase Arc dashboard widget — automatic phase classification (Menstrual/Follicular/Ovulatory/Luteal), cycle day, next-period countdown
- Cycle logging (dates, flow intensity, notes)
- Symptom logging — 20+ preset symptoms across Physical, Mood, Skin, Sleep, Digestion categories, with severity levels
- Manual lab result logging (Ferritin, TSH, Estrogen, etc. — value, unit, reference range, date)
- Medication/supplement logging with start/end dates
- Rule-based risk engine — PCOS, Anemia, Hormonal Imbalance, with explainable weighted contributing factors (e.g., "irregular cycle duration — 60%, frequent severe cramps — 40%") and a versioned ruleset for auditability
- Pattern-insight clustering — surfaces recurring symptom-timing correlations, visually and semantically separate from risk output
- AI Assistant — context-aware (recent 30-day history + current phase), with a conversation memory/summarization layer and a visible, dismissible "here's what I remember" indicator
- **Two-layer safety interceptor** — keyword matching + zero-shot classifier (`facebook/bart-large-mnli`) catching medical emergencies and crisis-risk language; returns a guaranteed static, non-LLM-generated safety response; all interceptions logged for review
- Patient PDF reports (consumer-friendly) and Clinical PDF reports (grayscale, clinical terminology, ruleset-version footnoted) for provider sharing
- Full data export (JSON) and account deletion with verified cascade cleanup across all tables
- Native web (Next.js) and native mobile (Flutter) clients

### ✅ Built & Verified — Recently Closed Gaps
- **Lab-informed risk assessment** — lab thresholds (Ferritin < 15 ng/mL, TSH > 4.5 mIU/L, Testosterone > 75 ng/dL) now feed the risk-scoring equations as weighted inputs, not just a display field
- **Crisis resource integration** — self-harm/crisis-risk detections now return the 988 Suicide & Crisis Lifeline alongside the guaranteed static safety response, logged to `crisis_interceptions`

### 🆕 Proposed — Clinical Depth Track
- **ML-assisted risk scoring** — a trained adjustment layer on top of the existing rule-based engine (never replacing it), improving accuracy as data accumulates while keeping every score explainable
- **ML-based cycle prediction** — replaces average-based math with a lightweight per-user time-series model once sufficient history exists
- **Provider connection (opt-in)** — a secure, revocable link allowing a user to share their clinical report directly with a chosen provider's portal, instead of manual PDF handoff
- **Doctor-visit prep generator** — auto-compiles a short question list from flagged patterns/risk bands so a report becomes a conversation starter
- **AI-generated doctor-visit summary** — a plain-language "what's changed this month" draft, distinct from the full clinical PDF

### 🆕 Proposed — Original Differentiators (this is where HERBUDDY stops looking like "another tracker")
- **Daily Wellness Score** — a single, gentle, non-alarming composite signal (not a risk score) blending logged symptoms, cycle phase, and sleep/activity data if connected, giving users one glanceable "how are you doing today" number without turning it into a health-anxiety trigger
- **Support Partner Mode** — a user can invite one trusted person (partner, parent) to a limited, consent-gated view: cycle-phase context and gentle guidance ("she may be in her luteal phase — cravings and mood shifts are common") *without exposing raw symptom logs, risk assessments, or chat history.* This is a genuinely underserved need — most trackers treat the user as an island
- **Voice Logging** — quick symptom/period logging via short voice note ("I have cramps and I'm really tired today"), parsed into structured log entries — meaningfully reduces logging friction on bad days, which is exactly when logging matters most
- **Community-Verified Content Library** — short, medically-reviewed explainer content (not user-generated forum chaos) surfaced contextually — e.g., a user with an "elevated" PCOS risk band sees a linked, doctor-reviewed explainer on what that means and typical next steps
- **Cycle-Aware Calendar Sync** — optional integration with the user's existing calendar (Google/Outlook) to quietly flag upcoming events that fall in a historically symptom-heavy window, without exposing any health data to the calendar itself (one-way, label-only sync: "Busy" not "Period")
- **Regional & Cultural Customization** — symptom terminology, wellness recommendations, and educational content adapted to regional norms and languages, not a single US-English-centric default

### 🆕 Proposed — Platform Maturity Track
- Multi-language support
- Wearable integration (sleep, heart rate, temperature) as an additional correlation signal, never a replacement for self-report
- Real-time multi-device sync with explicit conflict resolution (not silent last-write-wins)
- Offline-first client architecture
- Internal audit-logging compliance dashboard

## 2.4 Non-Goals (Stated Explicitly for Client Clarity)
- HERBUDDY does not diagnose. Every risk output is an awareness signal paired with a recommendation to consult a professional.
- No prescription or treatment-dosing features, ever.
- Support Partner Mode never exposes raw health data — only consented, phase-level context. This boundary is a trust feature, not a limitation to apologize for.
- Community content is curated/reviewed, not open user-generated forum content — deliberately, to avoid misinformation risk in a health context.

## 2.5 Success Metrics
- Weekly active logging rate; 30/60/90-day retention
- Cycle prediction accuracy (predicted vs. actual)
- % of elevated-risk users who self-report consulting a provider
- Wellness Score engagement (opened, not just generated) — proposed
- Support Partner Mode adoption and retention lift among invited-partner cohorts — proposed
- Safety interceptor precision/recall on review-sampled conversations

---

# 3. TRD — Technical Requirements Document

## 3.1 Architecture (Current, Verified)

```
┌────────────────┐    ┌────────────────┐
│  Next.js Web     │    │  Flutter Mobile  │
└────────┬───────┘    └────────┬───────┘
         └───────────┬──────────┘
                      ▼ REST/JSON, JWT auth
           ┌─────────────────────┐
           │   FastAPI (modular    │
           │   monolith)             │
           └──────────┬───────────┘
   ┌────────┬─────────┼─────────┬────────────┐
   ▼        ▼          ▼          ▼            ▼
 Auth    Tracking   Risk Engine  AI Service   Advanced
Service   Service   (rule-based) (LLM + guard) (labs/meds/
                                                 patterns)
                      │
                      ▼
        ┌─────────────────────────┐
        │  PostgreSQL / SQLite       │
        │  (auto-detect + auto-      │
        │   create on startup)        │
        └─────────────────────────┘
```

- **Auto-migrating startup hook** — adds new tables/columns without dropping existing data (verified in the Phase A rollout)
- **CORS** explicitly scoped to known dev origins + local network IP for mobile testing
- **Auth** — JWT + PBKDF2 (dependency-light by design, avoids native-binding version conflicts across environments)

## 3.2 Risk Engine (Current)
- Rule-based, versioned (`ruleset_version`), three conditions (PCOS, Anemia, Hormonal Imbalance)
- Every output includes weighted `contributing_factors` — explainability is architectural, not a UI afterthought
- Gracefully returns `insufficient_data` rather than a false result for new/sparse-data users
- **Current limitation, stated plainly:** lab results are logged but not yet a risk-engine input — correctly scoped for the next phase, not a bug

### 🆕 Proposed: ML Adjustment Layer
- A trained model outputs a bounded adjustment to the existing rule-based weights, logged as `ml_adjustment` alongside the base score — the rule-based result remains the system of record
- On disagreement beyond a threshold, the system defaults to the **more conservative (higher-attention)** result — never silently averaged down
- Same principle applies when lab data is eventually integrated: it augments the weighted factor list, it doesn't replace the transparent scoring approach

## 3.3 AI Assistant (Current)
- Context: last 30 days of symptoms + current cycle phase, injected as a summarized context object, not raw record dumps (token-budget managed)
- **Memory layer**: prior conversations summarized and surfaced via a dismissible "I remember..." indicator — transparency by design, the assistant never claims to know something without showing its source
- **Safety interceptor, two layers:**
  1. Keyword matcher (fast, deterministic, catches known emergency phrasing)
  2. Zero-shot classifier (`facebook/bart-large-mnli`) catching paraphrased/varied emergency and crisis-risk language the keyword layer would miss
  - Divergence between the two layers is logged for ongoing tuning
  - **Guaranteed property:** the safety response itself is always a static, pre-written message — never LLM-generated — for both medical emergencies and self-harm/crisis language

### 🆕 Proposed: Crisis Resource Pairing
When the interceptor fires specifically on self-harm/crisis-risk language (as opposed to a physical medical emergency), the static response should be paired with region-appropriate crisis-line contact information, not just a general "seek help" message. This is a meaningful safety upgrade worth prioritizing early, given the classifier is already built to detect this category.

## 3.4 Reporting (Current)
- Patient variant: consumer-friendly, full color, calendar + symptom-frequency charts, wellness copy
- Clinical variant: grayscale, high-contrast, print-optimized, stripped of conversational copy, footnoted with active `ruleset_version` for provider transparency

### 🆕 Proposed: Provider Connection
- Secure, revocable share-link (schema already supports `share_token` at the reports level) extended to a lightweight provider-portal handoff — no new medical-record standard integration required for v1 of this feature; a scoped, revocable link is enough to be genuinely useful

## 3.5 Data Portability & Deletion (Current, Verified)
- JSON export of all logged data
- Verified cascade deletion across core, logging, memory, and advanced-feature tables on account deletion — tested against a mock user, not just assumed

## 3.6 🆕 Proposed Technical Additions for New Features

| Feature | Technical Approach |
|---|---|
| Daily Wellness Score | Deterministic weighted composite (symptom severity, cycle phase, optional sleep data) — same explainability principle as the risk engine; never framed or colored as a risk indicator |
| Support Partner Mode | New `partner_links` table (`owner_user_id, partner_user_id, consent_scope, status`); partner-facing API strictly filters to phase-level/derived data, with no code path that can return raw symptom/chat records to a partner token |
| Voice Logging | Client-side speech-to-text (native OS APIs on mobile, Web Speech API on web) → structured-extraction pass (small prompt-based parser) → pre-fills the existing log form for user confirmation before saving (never auto-saves unconfirmed parsed data) |
| Content Library | New `content_articles` table, editorially reviewed (not user-generated), surfaced contextually via existing risk/insight cards through a simple tag-match, not a recommendation model |
| Calendar Sync | One-way OAuth read/write scoped to free/busy only — the integration must be architecturally incapable of writing symptom or health labels into an external calendar |
| Regional Customization | Standard i18n content layer; risk-engine logic and safety interceptor remain identical across locales — only language and educational content localize, not the clinical logic itself |

## 3.7 Non-Functional Requirements (Unchanged Principles, Now with Track Record)
- Encryption at rest/in transit
- Row-level `user_id` scoping, no cross-user data leakage paths
- Explainability as an architectural constraint, not a reporting feature
- Every new subsystem must pass the same cascade-deletion and safety-regression bar the current one does

---

# 4. App Flow

## 4.1 Current Flow (Verified)
```
Splash → Auth Check
  ├─ New User → Onboarding (age, cycle baseline, goals, skippable) → Home
  └─ Returning → Login (or Forgot Password, simulated) → Home

Home (Phase Arc, countdown, quick-log)
  ├─ Track → Cycles | Symptoms | Lab Values | Medications (4-tab)
  ├─ Insights → Risk Cards (PCOS/Anemia/Hormonal) + Pattern Insight cards (visually distinct)
  ├─ Assistant → Chat (memory indicator, red-flag interceptor)
  ├─ Reports → Patient / Clinical toggle → generate/download
  └─ Profile → Edit profile, notification prefs, data export, delete account
```

## 4.2 🆕 Proposed Additions to the Flow

- **Home Dashboard** gains a Daily Wellness Score element — placed near, but visually distinct from, the Phase Arc (different shape/treatment so it's never mistaken for a risk or diagnostic number)
- **Profile → Support Partner** — new sub-flow: invite via email/link → partner accepts → owner reviews and confirms exactly what's shared (phase-level context only) → either party can revoke at any time from their own Profile screen
- **Track → Quick Log** gains a microphone icon → voice capture → parsed preview screen ("We heard: cramps, fatigue — is this right?") → user confirms → saves as a normal log entry
- **Insights → Risk Detail** gains an optional "Learn more" link into the reviewed Content Library when a relevant article exists, rather than sending users to an open web search
- **Reports → Generate** gains a "Send to my doctor" option alongside download, when a provider connection exists
- **Assistant → red-flag interception (crisis-risk path only)** appends crisis-line contact info beneath the existing static safety message

---

# 5. UI/UX Design Brief

## 5.1 Existing System (Unchanged, Now Proven in Production)
The phase-arc motif, warm-neutral base palette, phase-family color tokens, and Fraunces/Inter/Plex Mono type system are live and working across both web and native mobile — this consistency across platforms is worth stating explicitly to a client, since cross-platform visual parity is often where student/early builds fall apart.

## 5.2 Design Guidance for New Features

- **Daily Wellness Score** must be visually distinct from both the Phase Arc and the Risk cards — proposed treatment: a small horizontal gauge using only `--color-accent-action` and neutrals, never the phase or risk color families, so it can never be misread as a diagnostic signal
- **Support Partner Mode** — the partner's view is a deliberately reduced, calmer UI: no logging controls, no chat access, just a soft context card ("Likely in luteal phase — mood shifts and cravings are common this week"). This restraint *is* the design — resist the urge to give the partner a fuller dashboard
- **Voice logging confirmation screen** must always show the parsed result before saving — never a silent auto-save — consistent with the brief's existing "no forced positivity, no assumptions made on the user's behalf" content principle
- **Content Library articles** use the existing typography system but a plain long-form reading layout (no cards, no dashboard chrome) — this is a reading surface, treat it like one
- **Crisis-resource pairing** in the Assistant — presented calmly, same restrained visual language as the existing safety-response card, never with alarming color or iconography; the goal is clarity and immediate usefulness, not urgency-signaling

## 5.3 Accessibility (Reaffirmed)
All new surfaces inherit the existing contrast, touch-target, and `prefers-reduced-motion` standards already verified in the current build — no exceptions for new features, including partner-facing and content-library screens.

---

# 6. Backend Schema — New Tables for Proposed Features

```sql
-- Support Partner Mode
CREATE TABLE partner_links (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    partner_user_id   UUID REFERENCES users(id) ON DELETE CASCADE,
    partner_email     CITEXT NOT NULL,        -- for pending invites before acceptance
    consent_scope     TEXT NOT NULL DEFAULT 'phase_context_only',
    status            TEXT NOT NULL DEFAULT 'pending', -- 'pending' | 'active' | 'revoked'
    invited_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    accepted_at       TIMESTAMPTZ,
    revoked_at        TIMESTAMPTZ
);

-- Reviewed content library
CREATE TABLE content_articles (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title         TEXT NOT NULL,
    body          TEXT NOT NULL,
    tags          TEXT[] NOT NULL,     -- e.g. {'pcos','elevated_risk'}
    reviewed_by   TEXT,                -- reviewer attribution, editorial not user-generated
    published_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Daily Wellness Score (derived, recomputed — not user-editable)
CREATE TABLE wellness_scores (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    score_date    DATE NOT NULL,
    score_value   NUMERIC(4,1) NOT NULL,   -- e.g. 0.0–10.0 composite
    inputs        JSONB NOT NULL DEFAULT '{}', -- what fed the score, for transparency
    UNIQUE (user_id, score_date)
);

-- Provider connection for report sharing
CREATE TABLE provider_connections (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id          UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    provider_name    TEXT NOT NULL,
    connection_token TEXT UNIQUE NOT NULL,
    status           TEXT NOT NULL DEFAULT 'active', -- 'active' | 'revoked'
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    revoked_at       TIMESTAMPTZ
);

-- Crisis-resource pairing log (audit trail, not user-facing data)
CREATE TABLE crisis_interceptions (
    id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id        UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    detected_layer TEXT NOT NULL,   -- 'keyword' | 'classifier' | 'both'
    resource_shown TEXT,
    occurred_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

**Design notes:**
- `partner_links.consent_scope` is a text field, not a boolean, so scope can expand deliberately later without a schema change — but the API layer should hard-code the current allowed scope rather than trusting this field alone, to avoid a config error accidentally over-sharing data
- `wellness_scores` stores `inputs` as JSONB specifically so the score is never a black box, even internally — same explainability principle as `risk_assessments.contributing_factors`
- `crisis_interceptions` is intentionally separate from general `audit_logs` — this data is sensitive enough to warrant its own tighter access controls and retention policy discussion

---

# 7. Implementation Plan — Path to Client-Ready Roadmap

## 7.1 What to Present as "Done" (High Confidence)
Everything in Section 2.3's "✅ Built & Verified" list. This is a working, cross-platform, safety-tested product — lead the presentation with a live demo of this, not slides about the roadmap.

## 7.2 Recommended Build Sequence for Proposed Features

**Track 1 — Safety & Trust — ✅ Now Built**
1. ~~Crisis-resource pairing~~ — done; crisis-classifier path now returns the 988 Suicide & Crisis Lifeline on detected self-harm/crisis language, logged to `crisis_interceptions`
2. ~~Lab results → risk engine integration~~ — done; lab thresholds (e.g., Ferritin < 15 ng/mL, TSH > 4.5 mIU/L, Testosterone > 75 ng/dL) now feed the risk-scoring equations directly

**Track 2 — The Genuine Differentiators (this is what makes the pitch land)**
3. Daily Wellness Score — deterministic, explainable, reuses existing logged data — no new data collection required to ship v1 of this
4. Support Partner Mode — the single most original, defensible feature in this list; no mainstream tracker does consent-gated partner context well
5. Voice Logging — meaningfully reduces logging friction, directly serves retention

**Track 3 — Clinical Depth (higher effort, positions for provider/B2B conversations)**
6. Provider connection / report handoff
7. ML-assisted risk scoring (adjustment layer only, rule-based engine stays the system of record)
8. ML-based cycle prediction

**Track 4 — Platform Maturity (do once product-market fit signals justify the investment)**
9. Content library
10. Calendar sync
11. Multi-language, wearables, multi-device sync, offline-first

**Track 5 — Second-Wave Differentiators (proposed this round, not yet scoped into build order)**
12. Doctor-visit prep generator — auto-compiles a short question list from the user's flagged patterns/risk bands, so a report becomes a conversation starter, not just a data dump
13. AI-generated doctor-visit summary — the assistant drafts a plain-language "what's changed this month," distinct from the full clinical PDF, for a user to review before an appointment
14. Emergency contact auto-notify (opt-in, consent-gated) — for the most severe interceptions, a pre-configured contact receives a gentle notification; extends the existing `crisis_interceptions` trigger point rather than requiring new detection logic
15. Anonymized research opt-in — users can contribute de-identified data to aggregate menstrual-health research; a strong differentiation story for a client with any health-equity or research angle
16. Home-screen widget (mobile) — one-tap quick log without opening the app; among the highest-leverage friction-reducers in habit-tracking generally
17. Two-way Apple Health / Google Fit sync — writes cycle data back into the user's existing health ecosystem, not just passive reads in
18. Period product affordability finder — a directory of low-cost/free menstrual product resources; relevant if the client has a community-health or nonprofit angle
19. Body-map symptom logging — tap-to-log on a body diagram for pain/discomfort location, richer than a text symptom list
20. Perimenopause/menopause mode — an age-adaptive tracking mode; current model assumes a regular reproductive-age cycle, and this is a real, underserved adjacent user base

## 7.3 What to Say About Timeline (Client-Facing Honesty)
Don't commit to dates in the first meeting. Instead: "Track 1 is small — days, not weeks. Track 2 is where we'd want to align with you on priority before committing a timeline, since Support Partner Mode in particular has product decisions (consent UX, what exactly a partner can see) worth deciding together rather than us guessing." This positions the client as a collaborator on the most original feature, not just a spectator of a slide.

## 7.4 Risks to Name Proactively in the Pitch
- Any AI-assisted health feature invites regulatory questions (even informal ones) — be ready to state plainly that HERBUDDY is positioned as an awareness tool, not a diagnostic device, and that this framing is architectural (see Section 3.2), not just marketing language
- Support Partner Mode is powerful but requires careful consent UX — flag this as a "let's design this together" item, not a solved problem, so it doesn't read as an afterthought if questioned
- ML layers are explicitly scoped as *adjustments* to the explainable rule-based engine, never replacements — this is a selling point (auditability) as much as an engineering constraint, worth stating as a deliberate choice
