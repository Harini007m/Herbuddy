# App Flow Document
## HERBUDDY — AI-Powered Women's Healthcare Platform

**Version:** 1.0
**Status:** Draft
**Owner:** Harini
**Related Documents:** HERBUDDY PRD v1.0, HERBUDDY TRD v1.0
**Last Updated:** August 9, 2026

---

## 1. Purpose

This document maps the end-to-end user journey through HERBUDDY, screen by screen, across onboarding, daily use, insight/risk features, the AI assistant, and account management. It is meant to guide UI/UX design and frontend implementation.

---

## 2. Flow Map (Overview)

```
Launch
  │
  ▼
Splash / Auth Check
  │
  ├── New User ──► Onboarding Flow ──► Home Dashboard
  │
  └── Returning User ──► Login ──► Home Dashboard
                                        │
        ┌───────────────┬──────────────┼──────────────┬────────────────┐
        ▼               ▼               ▼               ▼                ▼
   Cycle & Log      Insights &      AI Assistant    Reports         Settings /
   Screens          Risk Screens     Screens         Screens         Account
```

---

## 3. Onboarding Flow (New Users)

1. **Splash Screen** → app logo/loading
2. **Welcome / Value Prop Screen** → brief carousel: "Track your cycle," "Understand your body," "Get early health insights"
3. **Sign Up Screen** → email/password or Google sign-in
4. **Health Profile Setup** (multi-step, skippable):
   - Age
   - Last period date (if known)
   - Average cycle length (if known) — else "I'm not sure" option
   - Health goals (checklist: track cycle, understand symptoms, monitor a condition, general wellness)
   - Known conditions (optional, skippable): PCOS, anemia, thyroid, none, prefer not to say
5. **Notification Permission Prompt** → allow/skip
6. **Onboarding Complete** → lands on **Home Dashboard**

**Design note:** every optional field must be clearly skippable — onboarding should not block users who don't have their history handy.

---

## 4. Returning User Flow

1. **Splash Screen** → checks stored auth token
2. **Auto-login** (valid token) → **Home Dashboard**
3. **Login Screen** (expired/no token) → email/password or Google → **Home Dashboard**
4. **Forgot Password Flow** → email entry → reset link → new password → back to Login

---

## 5. Home Dashboard

Central hub, shows:
- Current cycle day / phase indicator (e.g., "Day 14 · Ovulation window")
- Predicted next period countdown
- Quick-log button (log symptom / log period, one-tap access)
- "Today's insight" card (a rotating wellness tip or gentle nudge, e.g., "Log today's symptoms")
- Risk-awareness summary card (only shown if a risk assessment exists — tap to view detail)
- Bottom navigation: **Home | Track | Assistant | Reports | Profile**

---

## 6. Cycle & Symptom Tracking Flow

### 6.1 Log Period
1. Tap **Quick-log → Log Period** (from Home or Track tab)
2. **Period Log Screen** → select start date, flow intensity (light/medium/heavy), optional end date
3. Save → confirmation toast → returns to Home/Track with updated calendar

### 6.2 Log Symptoms
1. Tap **Quick-log → Log Symptom**
2. **Symptom Log Screen** → select symptom(s) from categorized list (physical, mood, skin, sleep, digestion)
3. For each selected symptom → severity slider (mild/moderate/severe) + optional note
4. Save → confirmation → returns to Track tab, entry appears on today's date

### 6.3 Track Tab (Calendar View)
- Monthly calendar with color-coded days (period days, predicted period, fertile window, logged symptom days)
- Tap any date → **Day Detail Screen** (shows all logs for that day, edit/delete options)
- Toggle: Calendar view ↔ List/history view

---

## 7. Insights & Risk Assessment Flow

1. From Home card or bottom nav **Track → Insights** sub-tab
2. **Insights Overview Screen**:
   - Cycle regularity trend (chart)
   - Most frequent symptoms this month
   - "Risk Awareness" section (per condition: PCOS / Anemia / Hormonal Imbalance)
3. Tap a condition card → **Risk Detail Screen**:
   - Risk band (Low / Moderate / Elevated) with plain-language explanation
   - Contributing factors list (e.g., "Cycle length varied by 10+ days in 3 of last 4 cycles")
   - Disclaimer: "This is an awareness signal, not a diagnosis"
   - CTA: "Learn more" (educational content) and "Find care" (general guidance to consult a doctor)
4. Option to view **Risk History** → trend of risk band over time

**Design note:** risk-band colors should be calm, not alarming (avoid harsh red for "elevated" — use tone that informs without inducing panic).

---

## 8. AI Assistant Flow

1. Tap **Assistant** tab (bottom nav) or "Ask HERBUDDY" shortcut from Home/Insights
2. **Chat Screen** → free-text input, suggested starter questions shown on first open (e.g., "Why do I feel tired this week?", "What does my risk result mean?")
3. User sends message → assistant responds using conversational + user-context-aware answer
4. **Red-flag path:** if input matches concerning symptoms (e.g., severe pain, fainting, very heavy bleeding) → assistant returns a fixed, prominent "please seek medical care" response with nearby-care guidance, instead of open-ended generation
5. Conversation persists in history; user can scroll back or start a **New Conversation**
6. Settings icon in chat → clear conversation history

---

## 9. Reports Flow

1. Tap **Reports** tab
2. **Reports Overview Screen** → list of previously generated reports + "Generate New Report" button
3. **Generate Report Screen** → select date range (last 30/60/90 days or custom)
4. Tap **Generate** → loading state → **Report Preview Screen** (summary of cycle regularity, symptom trends, risk history)
5. Actions: **Download PDF**, **Share Link** (generates expiring secure link), **Delete Report**

---

## 10. Profile & Settings Flow

1. Tap **Profile** tab
2. **Profile Screen** shows:
   - Basic info (name, email, edit health profile)
   - Notification preferences
   - Privacy & Data (export my data, delete my account)
   - App preferences (units, reminders frequency)
   - Help/Support & About
   - Logout
3. **Edit Health Profile** → same fields as onboarding, editable anytime
4. **Delete Account Flow** → confirmation screen explaining permanent deletion → re-enter password → final confirm → account + data deleted → returns to Welcome screen

---

## 11. Notification-Triggered Flows

| Notification | Tap Destination |
|---|---|
| "Your period is expected tomorrow" | Home Dashboard |
| "Log today's symptoms" | Symptom Log Screen |
| "Your monthly insight is ready" | Insights Overview Screen |
| "New wellness tip" | Home Dashboard (tip card expanded) |

---

## 12. Error & Edge-Case Flows

- **No internet connection:** logging screens allow offline entry, queue and sync when reconnected (banner: "You're offline — changes will sync automatically")
- **Insufficient data for prediction:** Home shows "Log a few more cycles for accurate predictions" instead of a blank/incorrect prediction
- **Insufficient data for risk assessment:** Insights screen shows "Not enough data yet" state instead of a false low-risk result
- **Assistant service unavailable:** Chat screen shows a graceful fallback message, not a broken/empty state

---

## 13. Screen Inventory (Summary List)

1. Splash
2. Welcome / Onboarding Carousel
3. Sign Up
4. Login
5. Forgot Password
6. Health Profile Setup (multi-step)
7. Notification Permission Prompt
8. Home Dashboard
9. Track Tab (Calendar View)
10. Track Tab (List View)
11. Day Detail
12. Log Period
13. Log Symptom
14. Insights Overview
15. Risk Detail
16. Risk History
17. AI Assistant Chat
18. Reports Overview
19. Generate Report
20. Report Preview
21. Profile / Settings
22. Edit Health Profile
23. Notification Preferences
24. Privacy & Data
25. Delete Account Confirmation
