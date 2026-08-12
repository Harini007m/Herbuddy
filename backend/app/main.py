from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base, SessionLocal
from . import models
from .routers import auth, tracking, risk, assistant, reports, advanced

app = FastAPI(title="HERBUDDY API", version="1.0")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://192.168.31.33:3000",
        "http://192.168.31.33:3001"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router)
app.include_router(tracking.router)
app.include_router(risk.router)
app.include_router(assistant.router)
app.include_router(reports.router)
app.include_router(advanced.router)

# Seed database on startup
@app.on_event("startup")
def startup_event():
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    # Migration helper for report_variant column
    try:
        from sqlalchemy import text
        db.execute(text("ALTER TABLE reports ADD COLUMN report_variant VARCHAR(50) DEFAULT 'patient'"))
        db.commit()
    except Exception:
        db.rollback()
    # Migration helper for assistant_conversations.summary column
    try:
        from sqlalchemy import text
        db.execute(text("ALTER TABLE assistant_conversations ADD COLUMN summary TEXT"))
        db.commit()
    except Exception:
        db.rollback()
    try:
        # Check if SymptomTypes exist, if not seed them
        if db.query(models.SymptomType).count() == 0:
            default_types = [
                # Physical
                models.SymptomType(category="physical", label="Cramps", is_red_flag=False),
                models.SymptomType(category="physical", label="Fatigue", is_red_flag=False),
                models.SymptomType(category="physical", label="Dizziness", is_red_flag=False),
                models.SymptomType(category="physical", label="Headache", is_red_flag=False),
                models.SymptomType(category="physical", label="Backache", is_red_flag=False),
                models.SymptomType(category="physical", label="Severe Abdominal Pain", is_red_flag=True),
                # Mood
                models.SymptomType(category="mood", label="Mood Swings", is_red_flag=False),
                models.SymptomType(category="mood", label="Anxiety", is_red_flag=False),
                models.SymptomType(category="mood", label="Irritability", is_red_flag=False),
                models.SymptomType(category="mood", label="Sadness", is_red_flag=False),
                # Skin
                models.SymptomType(category="skin", label="Acne", is_red_flag=False),
                models.SymptomType(category="skin", label="Oily Skin", is_red_flag=False),
                models.SymptomType(category="skin", label="Dry Skin", is_red_flag=False),
                # Sleep
                models.SymptomType(category="sleep", label="Insomnia", is_red_flag=False),
                models.SymptomType(category="sleep", label="Fatigued Sleep", is_red_flag=False),
                models.SymptomType(category="sleep", label="Excessive Sleep", is_red_flag=False),
                # Digestion
                models.SymptomType(category="digestion", label="Bloating", is_red_flag=False),
                models.SymptomType(category="digestion", label="Nausea", is_red_flag=False),
                models.SymptomType(category="digestion", label="Appetite Changes", is_red_flag=False),
                models.SymptomType(category="digestion", label="Constipation", is_red_flag=False)
            ]
            db.add_all(default_types)
            db.commit()
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Welcome to the HERBUDDY API. Ready for client connections."}
