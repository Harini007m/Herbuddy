# UI/UX Design Brief
## HERBUDDY — AI-Powered Women's Healthcare Platform

**Version:** 1.0
**Status:** Draft
**Owner:** Harini
**Related Documents:** HERBUDDY PRD v1.0, HERBUDDY TRD v1.0, HERBUDDY App Flow v1.0
**Last Updated:** August 9, 2026

---

## 1. Design Premise

HERBUDDY is not a lifestyle app that happens to track periods — it's a health companion that happens to be pleasant to use. The design has to earn trust on two fronts at once: it needs to feel **calm and human** (this is intimate, sometimes worrying, personal data) and **credible** (risk signals, AI answers, and reports need to read as considered, not gamified).

The single design idea the whole product is built around:

> **The body moves in phases. The interface should move with it.**

Rather than a static app shell with a calendar bolted on, HERBUDDY's visual system is organized around the four cycle phases (menstrual, follicular, ovulatory, luteal) as a quiet, ambient thread that runs through color, the home dashboard, and the assistant — without turning into astrology-app kitsch or a mood-ring gimmick.

### 1.1 Explicitly avoid
- The "wellness app" clichés: soft pink gradients, flower-line-art, cursive script logos — this pattern trivializes what is often anxious, high-stakes health information
- Clinical-cold hospital UI: sterile white/blue, no warmth, no personality
- Alarmist color language: red/orange used casually for anything (risk states need to feel *informative*, not *scary*)
- Generic AI-app defaults: warm cream + terracotta (#D97757-adjacent) serif hero sections, or near-black + acid-green tech aesthetics — neither fits a health context and both read as templated

### 1.2 Audience & Tone Fit
Primary users are 16–35, health-conscious or newly concerned about symptoms, using this on mobile in private moments (bathroom, bed, between classes/work). The tone should read like **a knowledgeable friend, not a doctor's office and not an influencer** — direct, warm, never cutesy, never clinical-jargon-heavy.

---

## 2. Design Token System

### 2.1 Color

Base palette is desaturated and warm-neutral (skin-tone-inclusive, not "girly pink"), with the four cycle-phase colors used sparingly as functional accents — on the calendar, phase indicator, and subtle dashboard backgrounds — never as decoration.

| Token | Hex | Role |
|---|---|---|
| `--color-base` | `#FAF7F4` | App background — warm off-white, not stark white |
| `--color-surface` | `#FFFFFF` | Cards, sheets |
| `--color-ink` | `#2B2622` | Primary text — warm near-black, not pure black |
| `--color-ink-muted` | `#6E655D` | Secondary text, captions |
| `--color-line` | `#E7E0D9` | Hairlines, dividers, input borders |
| `--color-phase-menstrual` | `#B0524A` | Muted brick-rose — menstrual phase marker |
| `--color-phase-follicular` | `#A8A15C` | Muted olive-gold — follicular phase marker |
| `--color-phase-ovulatory` | `#4F8A7B` | Muted teal-green — ovulatory phase marker |
| `--color-phase-luteal` | `#7A6A9E` | Muted plum — luteal phase marker |
| `--color-risk-low` | `#5C8A6E` | Calm green — low risk band |
| `--color-risk-moderate` | `#B3893A` | Muted amber — moderate risk band |
| `--color-risk-elevated` | `#B0524A` | Same family as menstrual-phase rose, deliberately *not* alarm-red — signals attention, not danger |
| `--color-accent-action` | `#5B4A8A` | Primary buttons, links, active states — a confident plum, distinct from any phase color used passively |

**Rationale:** the four phase colors double as a soft, wearable palette across the whole app (illustration, empty states, chart lines) so the "cycle phases" idea is felt everywhere, not confined to one calendar widget. Risk-elevated deliberately shares a family with the menstrual color rather than fire-engine red — it needed to read as *"pay attention"* rather than *"emergency,"* per the PRD's requirement that risk signals never feel like a diagnosis or a scare.

### 2.2 Typography

| Role | Typeface | Notes |
|---|---|---|
| Display / headings | **Fraunces** (serif, soft-contrast, warm) | Used at restrained weights (400–500), never decorative-heavy — gives warmth without slipping into "wellness-brand script" |
| Body / UI | **Inter** or **General Sans** | Neutral, highly legible at small mobile sizes, wide language support |
| Data / numerals (cycle day counters, stats) | **IBM Plex Mono** (tabular figures) | Used only for numbers — cycle day, countdowns, chart axis labels — so data reads as *measured*, distinct from conversational copy |

Type scale (mobile-first, rem):
`12 / 14 / 16 / 20 / 26 / 34` — body defaults to 16px; the display face only appears at 20px+ (screen titles, the phase name on Home, report headers). It never sets body paragraphs.

### 2.3 Layout Concept

- **Mobile-first, single-column,** generous vertical rhythm (16–24px section spacing) — this is a private, often one-handed-use app; nothing should feel dense or clinical-chart-like
- **Card-based modularity:** each dashboard element (phase status, quick-log, insight card, risk card) is its own rounded card (`border-radius: 16px`) with soft 1px hairline border rather than heavy shadow — shadows read as "app template," hairlines read as considered
- **The phase indicator is the anchor**, not a stat block. On Home, it's a large, quiet arc/ring (not a full circular progress bar — a partial arc that reads as "a point in a cycle," not "percent complete of a task") showing current phase + day count, colored with the current phase token

```
┌─────────────────────────────┐
│   ╭───────────╮              │
│  ╱   Day 14     ╲             │  ← phase arc, teal (ovulatory)
│ │   Ovulatory     │            │
│  ╲               ╱             │
│   ╰───────────╯              │
│                               │
│  Next period in 15 days       │
│                               │
│  [ Log symptom ]  [ Log period]│
└─────────────────────────────┘
```

### 2.4 Signature Element

**The phase arc.** A single recurring motif — a soft, hand-drawn-feeling partial arc (not a hard circular progress ring) that appears on Home (large), in the calendar (small, per day), and as a loading/thinking indicator in the AI Assistant (a slowly rotating arc instead of a generic spinner). It's the one place the design takes a visible risk — everywhere else stays quiet and disciplined so the arc keeps its meaning instead of competing with other flourishes.

---

## 3. Motion & Interaction

Motion is used **sparingly and only where it encodes meaning**, per the "phases" premise:
- Phase arc **eases into position** on load (600ms, ease-out) — reinforces "this is a living, moving state," not a static badge
- Logging a symptom or period gives a **brief, quiet confirmation** (checkmark fade, not confetti/celebration — this is health logging, not a habit-streak game)
- Risk-band reveal on the Insights screen **fades in with a half-second delay after the explanation text**, so users read context before they see the color/label — avoids a jarring "red flash" moment
- Reduced-motion setting respected everywhere; all of the above degrade to instant-state with no animation

No page-load hero animations, no scroll-triggered reveals, no decorative particle/gradient effects — this is a utility-first health app used in quick, often stressed sessions; motion budget is spent entirely on the phase arc and logging confirmations.

---

## 4. Voice & Content Guidelines

- **Active voice, plain verbs:** "Log your period," not "Submit period data." A button labeled "Save" produces a confirmation that says "Saved" — never a mismatch.
- **Name things by what the user controls:** "Your cycle history," not "Cycle database." "Ask HerBuddy," not "Query the AI model."
- **Empty states are invitations, not apologies:** e.g., Insights with no data yet reads *"Log a few cycles and we'll start finding patterns for you"* — not *"No data available."*
- **Risk and assistant copy never diagnoses:** always pairs an observation with a next step. *"Your cycle length has varied more than usual the last 3 months. This can have several causes — it's worth mentioning to a doctor."* Never *"You may have PCOS."*
- **Errors state what happened and what to do**, in the interface's voice, without an apology-first tone: *"Couldn't sync your last entry — check your connection and try again"* rather than *"Oops! Something went wrong :("*
- **No forced positivity/gamification language** anywhere near symptom logging or risk results (no streaks, no "great job!" for logging pain) — encouragement is reserved for engagement-neutral areas like general wellness tips.

---

## 5. Accessibility & Quality Floor

- Minimum contrast: body text ≥ 4.5:1 against `--color-base`/`--color-surface`; verified for every phase/risk color used as text (not just background chips)
- Color is never the only signal: phase and risk states always pair color with a text label and/or icon (colorblind-safe)
- Touch targets ≥ 44×44px throughout (mobile-first, often used one-handed)
- Visible keyboard focus states on all interactive elements (web)
- Full support for iOS/Android system text-scaling without layout breakage
- `prefers-reduced-motion` respected app-wide (Section 3)
- Screen-reader labeling for the phase arc and risk-band charts (not just visual color/shape — e.g., "Day 14 of 28, ovulatory phase" as an accessible label, not just an SVG arc)

---

## 6. Platform-Specific Notes

- **Web (Next.js):** slightly more breathing room at wider viewports (max content width ~480px centered, even on desktop) — this reinforces the "personal, mobile-native" feeling rather than stretching into a generic dashboard-web-app layout
- **Mobile (Flutter):** native platform conventions respected for navigation (bottom tab bar, system back gesture) — the phase-arc/typography/color system is the consistent layer on top, not a custom cross-platform chrome that fights iOS/Android norms

---

## 7. Open Design Questions

- Should the phase-color system extend to light/dark mode, or is dark mode out of scope for v1 given the "warm, human" premise leans light by design?
- Does the AI Assistant need a distinct visual "persona" (avatar/icon) beyond the phase-arc thinking indicator, or does that risk anthropomorphizing medical guidance too much?
- Should report PDFs (for doctor-sharing) use this same warm system, or a more neutral/clinical print layout since they leave the app context and enter a medical setting?
