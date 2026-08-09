# Product Requirements Document (PRD)
## HERBUDDY — AI-Powered Women's Healthcare Platform

**Version:** 1.0
**Status:** Draft
**Owner:** Harini
**Last Updated:** August 9, 2026

---

## 1. Overview

### 1.1 Product Summary
HERBUDDY is an AI-powered women's healthcare platform designed to help users track menstrual cycles, monitor symptoms, assess reproductive health risks, and receive personalized wellness recommendations. By combining structured health tracking, predictive analytics, and an intelligent AI assistant, HERBUDDY gives users early awareness of potential conditions such as PCOS, anemia, and hormonal imbalances — while promoting preventive healthcare and long-term uterine wellness.

### 1.2 Problem Statement
Menstrual and reproductive health issues are widely under-tracked and under-discussed. Many conditions like PCOS, anemia, and hormonal imbalances go undiagnosed for years because:
- Symptoms are dismissed as "normal" period discomfort
- Users lack a consolidated way to track cycles and symptoms over time
- There is limited accessible, personalized guidance between doctor visits
- Existing period trackers focus on logging dates, not on health insight or risk detection

### 1.3 Vision
To be a proactive, intelligent companion for women's reproductive health — turning everyday cycle and symptom data into meaningful, early, and personalized health insight.

### 1.4 Goals & Objectives
- Enable consistent, low-friction tracking of cycles, symptoms, and lifestyle factors
- Use predictive analytics to identify patterns that may indicate PCOS, anemia, or hormonal imbalance
- Provide an AI assistant that answers health questions and offers personalized guidance
- Generate clear, shareable health reports that support (not replace) clinical consultation
- Encourage long-term preventive care habits over reactive, symptom-triggered care

### 1.5 Non-Goals
- HERBUDDY is not a diagnostic medical device and does not replace a licensed healthcare provider
- No prescription, medication dosing, or treatment administration features in v1
- No support for pregnancy tracking / obstetric care in v1 (future consideration)

---

## 2. Target Users & Personas

| Persona | Description | Key Needs |
|---|---|---|
| **The Tracker** | Ages 16–30, wants a simple, reliable cycle tracker | Accurate predictions, reminders, easy daily logging |
| **The Concerned User** | Notices irregular cycles/symptoms, unsure if it's serious | Risk insight, clear explanations, "should I see a doctor" guidance |
| **The Proactive Planner** | Health-conscious, wants long-term wellness data | Trends over time, reports, lifestyle recommendations |
| **The Newly Diagnosed** | Recently diagnosed with PCOS/anemia/hormonal issue | Ongoing monitoring, symptom correlation, educational content |

---

## 3. Core Features

### 3.1 Cycle Tracking
- Log period start/end dates, flow intensity, cycle length
- Predictive calendar for next period, fertile window, ovulation estimate
- Cycle history and variability trends (regular vs. irregular pattern detection)

### 3.2 Symptom Monitoring
- Daily/periodic logging of symptoms: cramps, mood, acne, fatigue, bloating, headaches, appetite changes, sleep quality, etc.
- Severity scale per symptom
- Symptom-to-cycle-phase correlation (e.g., recurring symptoms in luteal phase)

### 3.3 Reproductive Health Risk Assessment
- Rule-based + ML-assisted screening for risk indicators of:
  - **PCOS** (irregular cycles, weight changes, acne, hair growth patterns, etc.)
  - **Anemia** (fatigue, heavy flow, pallor, dizziness indicators)
  - **Hormonal imbalance** (mood swings, cycle irregularity, skin/hair changes)
- Risk output presented as an **awareness signal**, not a diagnosis, with a clear "consult a doctor" recommendation when risk indicators are elevated

### 3.4 AI Health Assistant
- Conversational assistant for health questions ("Why am I cramping more this month?")
- Context-aware responses using the user's own logged data
- Educational content on menstrual and reproductive health
- Clear guardrails: assistant does not diagnose or prescribe; escalates to "see a doctor" for red-flag symptoms

### 3.5 Personalized Wellness Recommendations
- Nutrition, hydration, exercise, and rest suggestions based on cycle phase and logged symptoms
- Preventive care nudges (e.g., iron-rich foods if anemia indicators present)

### 3.6 Health Reports
- Auto-generated summary reports (weekly/monthly) of cycle regularity, symptoms, and risk trends
- Exportable/shareable report for doctor consultations (PDF)

### 3.7 Notifications & Reminders
- Period and fertile window reminders
- Symptom logging reminders
- Wellness tips

### 3.8 Privacy & Account Controls
- Secure account creation and authentication
- Full user control over data visibility, export, and deletion

---

## 4. User Flow (High-Level)

1. **Onboarding** → Account creation → Basic health profile (age, cycle history if known, health goals)
2. **Daily Use** → Log period/symptoms → View predicted calendar → Receive relevant wellness tips
3. **Insight Generation** → System analyzes trends → Flags risk indicators if patterns emerge
4. **AI Assistant** → User asks questions → Assistant responds using context + general knowledge
5. **Reporting** → User requests/receives report → Optionally shares with a healthcare provider

---

## 5. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-1 | User can create/manage an account securely | Must-have |
| FR-2 | User can log period dates, flow, and duration | Must-have |
| FR-3 | System predicts next cycle, ovulation, and fertile window | Must-have |
| FR-4 | User can log symptoms with severity | Must-have |
| FR-5 | System correlates symptoms with cycle phase over time | Should-have |
| FR-6 | System generates a risk-awareness score for PCOS/anemia/hormonal imbalance | Must-have |
| FR-7 | AI assistant answers health queries using user context | Must-have |
| FR-8 | System delivers personalized wellness recommendations | Should-have |
| FR-9 | User can generate and export a health report (PDF) | Should-have |
| FR-10 | User receives reminders/notifications | Should-have |
| FR-11 | User can edit/delete logged data at any time | Must-have |
| FR-12 | User can export or permanently delete all their data | Must-have |

---

## 6. Non-Functional Requirements

- **Privacy & Security:** End-to-end encryption of health data at rest and in transit; compliance-minded design (treat data with HIPAA/GDPR-equivalent care even if not formally certified in v1)
- **Accuracy:** Predictive models clearly communicate confidence levels; no overstated certainty
- **Accessibility:** Simple, inclusive UI/UX; support for users with varying health literacy
- **Performance:** Core tracking actions (logging, viewing calendar) should respond in <1s
- **Reliability:** Offline logging with sync-on-reconnect for mobile use
- **Ethical AI:** AI assistant must never present outputs as a diagnosis; always includes a disclaimer and "consult a doctor" pathway for concerning patterns

---

## 7. Suggested Tech Stack

| Layer | Suggested Technology |
|---|---|
| Frontend (Web) | Next.js |
| Mobile | Flutter |
| Backend/API | FastAPI |
| AI/ML Assistant & Models | Hugging Face models (fine-tuned/prompted for health Q&A), rule-based risk-scoring engine |
| Database | PostgreSQL (structured health logs) |
| Auth | JWT-based auth with encrypted storage |
| Notifications | Push notification service (FCM) |
| Reports | Server-side PDF generation |

---

## 8. Success Metrics (KPIs)

- Daily/weekly active logging rate (% of users logging symptoms consistently)
- Cycle prediction accuracy (predicted vs. actual period start)
- % of users who view/interact with AI assistant per month
- % of flagged-risk users who report consulting a doctor (self-reported)
- User retention at 30/60/90 days
- Report generation/export usage rate

---

## 9. Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Users misinterpret risk score as a diagnosis | Clear disclaimers, always pair risk flags with "consult a doctor" guidance |
| Sensitive health data breach | Strong encryption, minimal data retention, user-controlled deletion |
| Low data quality from inconsistent logging | Gentle reminders, low-friction logging UX, allow retrospective/batch entry |
| AI assistant giving inappropriate medical advice | Strict prompt guardrails, escalation logic for red-flag symptoms, no prescriptive language |
| Model bias (risk scoring not generalizing across body types/ethnicities) | Use diverse training/reference data where possible; frame outputs as awareness signals, not verdicts |

---

## 10. Roadmap (Phased)

**Phase 1 — MVP**
Cycle tracking, symptom logging, basic predictive calendar, account system

**Phase 2**
Risk assessment engine (PCOS/anemia/hormonal imbalance), AI assistant v1, wellness recommendations

**Phase 3**
Health report generation/export, notifications, symptom-cycle correlation insights

**Phase 4 (Future)**
Doctor/clinic integration, community/education features, pregnancy & fertility planning module

---

## 11. Open Questions

- Will risk-assessment logic be purely rule-based initially, or ML-based from day one?
- What data sources/datasets will back the PCOS/anemia risk model?
- Is doctor/clinician review of generated reports in scope for v1?
- What is the target platform priority — web first, mobile first, or parallel?
