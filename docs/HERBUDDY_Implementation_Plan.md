# Implementation Plan
## HERBUDDY — AI-Powered Women's Healthcare Platform

**Version:** 1.0
**Status:** Draft
**Owner:** Harini
**Related Documents:** PRD v1.0 · TRD v1.0 · App Flow v1.0 · UI/UX Design Brief v1.0 · Backend Schema v1.0
**Last Updated:** August 9, 2026

---

## 1. Approach

Build in five phases, each shippable and demoable on its own, in the order the app actually needs them: **auth + data model → core tracking → predictions/insights → risk engine → AI assistant → reports/polish**. Every phase ends with something a real user could open and use, not just backend plumbing.

Each phase below lists: what gets built, which docs it draws from, and the exit criteria that mark it "done."

---

## 2. Phase 0 — Project Setup (Week 1)

**Goal:** empty-but-working skeleton, deployable from day one.

- Repo structure: `backend/` (FastAPI), `web/` (Next.js), `mobile/` (Flutter) — or web-first if mobile is deferred (see Open Question in App Flow doc)
- PostgreSQL instance provisioned (dev + staging); run the schema from the Backend Schema doc (Sections 3.1–3.11) as the first migration
- CI/CD skeleton: lint + test on push, auto-deploy `main` to staging
- Base design tokens (Section 2 of UI/UX brief) implemented as CSS variables / Flutter theme — colors, type scale, spacing — before any screen is built, so nothing gets built against ad hoc styles

**Exit criteria:** empty app deploys to staging; DB migrations run clean; design tokens render on a blank "Hello HerBuddy" screen in the correct fonts/colors.

---

## 3. Phase 1 — Auth & Onboarding (Weeks 2–3)

**Goal:** a user can create an account and land on an empty Home Dashboard.

| Build | Reference |
|---|---|
| `users`, `health_profiles` tables | Backend Schema 3.1, 3.2 |
| `POST /auth/register`, `/auth/login`, `/auth/refresh` | TRD Section 5 |
| Sign Up, Login, Forgot Password screens | App Flow Sections 3–4 |
| Health Profile Setup (multi-step, skippable) | App Flow Section 3 |
| JWT issuance + refresh flow | TRD Section 3.1 |

**Exit criteria:** new user can sign up, skip or fill health profile, and reach Home Dashboard (even if Home is a placeholder). Returning user auto-logs-in via stored token.

---

## 4. Phase 2 — Core Tracking (Weeks 4–6)

**Goal:** the app's daily-use loop works end to end: log a period, log symptoms, see them on a calendar.

| Build | Reference |
|---|---|
| `cycle_logs`, `symptom_logs`, `symptom_types` tables (seed symptom list) | Backend Schema 3.3–3.5 |
| `GET/POST/PATCH/DELETE /cycles`, `/symptoms` | TRD Section 5 |
| Log Period, Log Symptom screens | App Flow Section 6.1–6.2 |
| Track Tab — calendar view + list view + Day Detail | App Flow Section 6.3 |
| Home Dashboard — phase arc (signature element), quick-log buttons | UI/UX Section 2.3–2.4, App Flow Section 5 |
| Cycle-phase computation at write-time (`cycle_phase`, `cycle_day` on symptom logs) | Backend Schema Section 5 |
| Offline logging + sync-on-reconnect | TRD Section 6, App Flow Section 12 |

**Exit criteria:** a user can log a period and symptoms, see them reflected instantly on the calendar and Home phase arc, edit/delete past entries, and log offline with sync recovery.

---

## 5. Phase 3 — Predictions & Insights (Weeks 7–8)

**Goal:** the app starts giving something back — predicted dates and pattern insight — from the data logged in Phase 2.

| Build | Reference |
|---|---|
| Cycle prediction module (rule-based: rolling average of last N cycles) | TRD Section 3.2, 6.1 |
| `GET /cycles/prediction` | TRD Section 5 |
| "Not enough data yet" fallback state | App Flow Section 12 |
| Insights Overview screen — regularity trend chart, frequent symptoms | App Flow Section 7 |
| Symptom-to-cycle-phase correlation logic | TRD Section 3.2 |

**Exit criteria:** Home shows an accurate next-period prediction once ≥3 cycles are logged, and gracefully shows a data-needed state before that. Insights screen renders real trend data from a test account.

---

## 6. Phase 4 — Risk Assessment Engine (Weeks 9–11)

**Goal:** PCOS / anemia / hormonal-imbalance risk-banding goes live, rule-based and fully explainable.

| Build | Reference |
|---|---|
| Clinical-reference-backed rule weight tables per condition (needs the risk-scoring rubric — separate doc) | TRD Section 3.3, 6.1 |
| `risk_assessments` table, versioned `ruleset_version` | Backend Schema 3.6 |
| `GET /risk-assessment`, `/risk-assessment/history` | TRD Section 5 |
| Risk Detail + Risk History screens | App Flow Section 7 |
| Risk-band color system + delayed-reveal animation (context before color) | UI/UX Section 2.1, 3 |
| Disclaimer + "Find care" CTA copy | UI/UX Section 4 |

**Exit criteria:** risk bands generate correctly against known test-case inputs (build a small validation set per condition before trusting real output), always paired with disclaimer + contributing factors, never shown as a bare numeric score.

**⚠️ Gate before this phase starts:** the risk-scoring rubric (indicator lists + weights for PCOS/anemia/hormonal imbalance) needs to exist and be reviewed against public clinical screening guidelines before any code is written — this is the highest-stakes logic in the app and shouldn't be improvised in the sprint.

---

## 7. Phase 5 — AI Assistant (Weeks 12–14)

**Goal:** conversational assistant live, with the red-flag guardrail as a hard requirement before any public exposure.

| Build | Reference |
|---|---|
| `assistant_conversations`, `assistant_messages` tables | Backend Schema 3.7–3.8 |
| Hugging Face model integration (hosted inference) | TRD Section 3.4, 6.2 |
| Context injection (recent cycle/symptom summary, not raw records) | TRD Section 3.4, 6.2 |
| Red-flag symptom interceptor (hard-coded escalation path) | TRD Section 3.4, App Flow Section 8 |
| Chat screen, conversation history, clear-history control | App Flow Section 8 |
| Golden-set red-flag test suite — **must hit 100% pass rate before deploy** | TRD Section 9 |

**Exit criteria:** assistant answers general questions using user context; every red-flag test case in the golden set correctly triggers the fixed "seek care" response with zero exceptions. This gate is non-negotiable — do not ship past this phase without it passing.

---

## 8. Phase 6 — Reports, Notifications & Account Controls (Weeks 15–16)

**Goal:** the app becomes something a user can act on outside the app (doctor visits) and fully control (privacy).

| Build | Reference |
|---|---|
| `reports` table, PDF generation, share-link with expiry | Backend Schema 3.9, TRD Section 3.5 |
| Reports Overview, Generate, Preview screens | App Flow Section 9 |
| `notification_preferences` table + scheduled reminder jobs | Backend Schema 3.10, TRD Section 3.6 |
| Profile/Settings, Edit Health Profile, Notification Preferences screens | App Flow Section 10 |
| Data export + account deletion flow (hard delete, `audit_logs` entry) | Backend Schema Section 6, App Flow Section 10.4 |

**Exit criteria:** user can generate/download a report, control notification preferences, export their data, and fully delete their account with real cascade deletion verified in staging.

---

## 9. Phase 7 — Hardening & Launch Readiness (Weeks 17–18)

**Goal:** everything the earlier phases deferred for speed gets closed out before real users touch it.

- Full accessibility pass against UI/UX Section 5 (contrast, touch targets, screen-reader labels, reduced motion)
- Security pass: encryption at rest/in transit verified, access-control boundary tests, dependency vulnerability scan (TRD Section 7, 9)
- Load testing on logging + prediction endpoints (TRD Section 9)
- Cross-platform parity check, web vs. mobile (TRD Section 9)
- Final review of all AI assistant guardrails and risk-engine disclaimers by someone outside the build (fresh eyes on the highest-risk copy/logic)

**Exit criteria:** every item in this list signed off; no open P0/P1 bugs; golden-set AI safety tests still passing after final integration.

---

## 10. Sequencing Logic (Why This Order)

- **Auth before tracking** — nothing else works without a `user_id` to scope data to
- **Tracking before predictions** — predictions need real logged data to be meaningful; building them first would mean testing against fake data indefinitely
- **Predictions before risk engine** — risk assessment depends on cycle-regularity data that the prediction module already computes
- **Risk engine before AI assistant** — the assistant's context injection (TRD 3.4) pulls from cycle/symptom/risk summaries; building the assistant first means re-wiring it once risk data exists
- **Reports last among features** — reports aggregate cycle + symptom + risk data, so they're the natural capstone, not a parallel track
- **Hardening always last, never skipped** — accessibility, security, and safety-testing are treated as a phase with exit criteria, not a checklist squeezed into other phases, specifically because this is health data and an AI assistant giving health-adjacent guidance

---

## 11. Immediate Next Steps (This Week)

1. Stand up Phase 0 (repo, DB, CI/CD, design tokens)
2. Draft the **risk-scoring rubric** in parallel (it's the long-lead-time item — gate for Phase 4 — so starting research now avoids blocking Weeks 9–11)
3. Confirm platform priority (web-first vs. mobile-first vs. parallel) — affects whether Flutter work starts in Phase 1 or is deferred

---

## 12. Timeline Summary

| Phase | Weeks | Deliverable |
|---|---|---|
| 0 — Setup | 1 | Deployable skeleton |
| 1 — Auth & Onboarding | 2–3 | Account creation → Home |
| 2 — Core Tracking | 4–6 | Log & view cycles/symptoms |
| 3 — Predictions & Insights | 7–8 | Predicted dates, trend charts |
| 4 — Risk Assessment | 9–11 | PCOS/anemia/hormonal risk bands |
| 5 — AI Assistant | 12–14 | Guarded conversational assistant |
| 6 — Reports & Account Controls | 15–16 | PDF reports, privacy controls |
| 7 — Hardening & Launch Readiness | 17–18 | Accessibility, security, safety sign-off |

**Total estimated timeline: ~18 weeks** for a single/small-team build to a launch-ready v1, per the phased roadmap in the PRD (Phases 1–4 there map to Phases 1–6 here, broken into finer implementation-level slices).
