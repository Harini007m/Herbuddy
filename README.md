# HERBUDDY — AI-Powered Women's Healthcare Platform

HERBUDDY is an AI-powered reproductive health companion built to enable menstrual cycle tracking, symptom correlation, deterministic risk-indicator screening (PCOS, anemia, hormonal imbalance), and context-aware chat assistant queries with safety guardrails.

---

## Technical Stack & Architecture

- **Backend:** FastAPI (Python 3.11)
  - ORM & Database: SQLAlchemy with SQLite (Local Development) & PostgreSQL support.
  - Security: JWT-based authorization and salt-based password PBKDF2 hashing.
  - PDF compilation: `reportlab` document formatting library.
- **Frontend:** Next.js 16 (React 19)
  - Styling: Vanilla CSS with custom design tokens (Fraunces Display & Inter Body).
  - Visualization: Custom responsive SVG Phase Arc widget.
  - Client state: AuthGuard gate with skippable onboarding profile wizard.

---

## Quick Start (How to Run Locally)

### 1. Start the Backend API
1. Navigate to the `backend` folder:
   ```bash
   cd backend
   ```
2. Activate your virtual environment (if using one):
   ```bash
   # Windows PowerShell
   .\venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure your `.env` file (copied from `.env.example`).
5. Run the FastAPI development server:
   ```bash
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
   * *Swagger API docs are available at: http://localhost:8000/docs*

### 2. Start the Frontend Client
1. Navigate to the `frontend` folder:
   ```bash
   cd ../frontend
   ```
2. Install npm dependencies:
   ```bash
   npm install
   ```
3. Run the Next.js development server:
   ```bash
   npm run dev
   ```
   * *The web interface will open at: http://localhost:3000 (or http://localhost:3001 if port 3000 is occupied).*

---

## Core Features Built (Demo Checklist)

1. **Auth & Setup**: Signup/Login panel with skippable onboarding health questions. Added a mock Forgot Password email dispatch helper.
2. **Dashboard**: Current cycle day counter and phase classification (Menstrual, Follicular, Ovulatory, Luteal) mapped to the signature SVG Phase Arc progress widget.
3. **Logs**: Record period starting/end dates and daily symptoms (mild, moderate, severe) with computed write-time cycle phases.
4. **Insights (Risk Screen)**: Evaluates logged metrics to score risk bands (Low, Moderate, Elevated) with expandable factors and disclaimers.
5. **AI Assistant**: Context-aware chat prompts. Includes a hard-coded red-flag detector that intercepts urgent keywords (e.g. severe pain, hemorrhages, fainting) to output emergency medical directions.
6. **Reports**: Compiles period calendars, symptom frequencies, and risk bands into printable PDF reports.
7. **Privacy & Data**: Download JSON copies of your tracked history or request hard account deletes.

---

## Out of Scope / Roadmap (V2)

- **Mobile App**: Deferring Flutter native client integration to next milestone.
- **Push Notifications**: Firebase Cloud Messaging (FCM) integration scheduled for phase 3.
- **OAuth login**: Google Sign-In button is built as a UI placeholder.
- **Offline / Cloud sync**: Sync-on-reconnect SQLite caching pipeline is a V2 milestone.
