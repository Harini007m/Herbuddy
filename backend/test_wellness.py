import sys
import os
from datetime import date
from sqlalchemy import text

# Add backend directory to PYTHONPATH
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.append(backend_dir)

from app.database import engine, SessionLocal, Base
from app import models
from app.services import wellness_service

def setup_db():
    print("Setting up DB tables for wellness tests...")
    Base.metadata.create_all(bind=engine)

def test_wellness_scoring_rules():
    print("\n=== TESTING DAILY WELLNESS SCORE RULES ===")
    db = SessionLocal()
    try:
        # 1. Create Test User
        test_user = db.query(models.User).filter(models.User.email == "test_wellness@herbuddy.com").first()
        if not test_user:
            test_user = models.User(
                email="test_wellness@herbuddy.com",
                password_hash="test",
                auth_provider="password"
            )
            db.add(test_user)
            db.commit()
            db.refresh(test_user)
            
        today = date.today()
        
        # Clear any existing wellness scores/symptoms/medications for this user
        db.query(models.WellnessScore).filter(models.WellnessScore.user_id == test_user.id).delete()
        db.query(models.SymptomLog).filter(models.SymptomLog.user_id == test_user.id).delete()
        db.query(models.MedicationLog).filter(models.MedicationLog.user_id == test_user.id).delete()
        db.query(models.CycleLog).filter(models.CycleLog.user_id == test_user.id).delete()
        db.commit()
        
        # Test Case A: Baseline score (No symptoms, no cycle, no meds)
        score_record = wellness_service.calculate_daily_wellness_score(test_user.id, today, db)
        assert float(score_record.score_value) == 10.0, f"Expected baseline 10.0, got {score_record.score_value}"
        print("[SUCCESS] Baseline score starts at 10.0.")
        
        # Test Case B: Deduct for Symptoms today (1 severe = -1.5)
        # Fetch the symptom type for Cramps (which was seeded on startup)
        symptom_type = db.query(models.SymptomType).filter(models.SymptomType.label == "Cramps").first()
        if not symptom_type:
            symptom_type = models.SymptomType(category="physical", label="Cramps", is_red_flag=False)
            db.add(symptom_type)
            db.commit()
            db.refresh(symptom_type)
            
        severe_cramp = models.SymptomLog(
            user_id=test_user.id,
            symptom_type_id=symptom_type.id,
            log_date=today,
            severity=3  # Severe
        )
        db.add(severe_cramp)
        db.commit()
        
        score_record = wellness_service.calculate_daily_wellness_score(test_user.id, today, db)
        assert float(score_record.score_value) == 8.5, f"Expected 8.5 after severe cramp, got {score_record.score_value}"
        print("[SUCCESS] Severe symptom correctly deducts 1.5 points.")
        
        # Test Case C: Add medication bonus (+0.5)
        iron_supplement = models.MedicationLog(
            user_id=test_user.id,
            name="Iron Supplement",
            start_date=today,
            frequency="daily"
        )
        db.add(iron_supplement)
        db.commit()
        
        score_record = wellness_service.calculate_daily_wellness_score(test_user.id, today, db)
        assert float(score_record.score_value) == 9.0, f"Expected 9.0 after medication bonus, got {score_record.score_value}"
        print("[SUCCESS] Active medication correctly adds a 0.5 bonus.")
        
        # Test Case D: Deduct for Cycle Phase (Menstrual phase = -1.0)
        menstrual_cycle = models.CycleLog(
            user_id=test_user.id,
            start_date=today,
            flow_intensity="medium"
        )
        db.add(menstrual_cycle)
        db.commit()
        
        score_record = wellness_service.calculate_daily_wellness_score(test_user.id, today, db)
        # Expected: 10.0 (base) - 1.5 (severe symptom) + 0.5 (medication) - 1.0 (menstrual phase) = 8.0
        assert float(score_record.score_value) == 8.0, f"Expected 8.0 with menstrual phase, got {score_record.score_value}"
        print("[SUCCESS] Menstrual phase correctly deducts 1.0 point.")
        
        # Test Case E: Verify uniqueness and update constraint
        total_records = db.query(models.WellnessScore).filter(
            models.WellnessScore.user_id == test_user.id,
            models.WellnessScore.score_date == today
        ).count()
        assert total_records == 1, f"Expected exactly 1 wellness score record today, found {total_records}"
        print("[SUCCESS] Unique constraint overwriting verified.")
        
        # Clean up
        db.query(models.WellnessScore).filter(models.WellnessScore.user_id == test_user.id).delete()
        db.query(models.SymptomLog).filter(models.SymptomLog.user_id == test_user.id).delete()
        db.query(models.MedicationLog).filter(models.MedicationLog.user_id == test_user.id).delete()
        db.query(models.CycleLog).filter(models.CycleLog.user_id == test_user.id).delete()
        db.delete(test_user)
        db.commit()
        
    finally:
        db.close()

if __name__ == "__main__":
    setup_db()
    test_wellness_scoring_rules()
    print("\n=== ALL WELLNESS SCORE TESTS PASSED ===")
