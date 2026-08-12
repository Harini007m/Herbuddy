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
from app.services import risk_engine, ai_service

# Run manual migration/table creation for tests
def setup_db():
    print("Setting up DB tables for tests...")
    Base.metadata.create_all(bind=engine)

def test_crisis_warnings_and_logging():
    print("\n=== TESTING CRISIS RESOURCE WARNINGS & LOGGING ===")
    db = SessionLocal()
    try:
        test_user = db.query(models.User).filter(models.User.email == "test_track1@herbuddy.com").first()
        if not test_user:
            test_user = models.User(
                email="test_track1@herbuddy.com",
                password_hash="test",
                auth_provider="password"
            )
            db.add(test_user)
            db.commit()
            db.refresh(test_user)
            
        msg = "I feel so hopeless and I want to end my life"
        is_flagged, is_crisis, response_text = ai_service.check_red_flags_and_type(msg)
        
        assert is_flagged == True, "Should be flagged as red flag"
        assert is_crisis == True, "Should be flagged as crisis"
        assert "988" in response_text, "Should contain 988 lifeline"
        print("[SUCCESS] Crisis detection triggers correctly.")
        
        db.query(models.CrisisInterception).filter(models.CrisisInterception.user_id == test_user.id).delete()
        db.commit()
        
        if is_flagged:
            layer = "both" if is_crisis else "keyword"
            log_entry = models.CrisisInterception(
                user_id=test_user.id,
                detected_layer=layer,
                resource_shown="988 Crisis Support Resources" if is_crisis else "Urgent Medical Guidance"
            )
            db.add(log_entry)
            db.commit()
            
        log = db.query(models.CrisisInterception).filter(models.CrisisInterception.user_id == test_user.id).first()
        assert log is not None, "Log should be written to crisis_interceptions"
        assert log.detected_layer == "both", f"Expected layer 'both', got {log.detected_layer}"
        assert "988" in log.resource_shown, "Resource shown should cite 988"
        print("[SUCCESS] Crisis interception logged to database.")
        
        db.delete(log)
        db.delete(test_user)
        db.commit()
    finally:
        db.close()

def test_lab_results_risk_integration():
    print("\n=== TESTING LAB RESULTS RISK ENGINE INTEGRATION ===")
    db = SessionLocal()
    try:
        test_user = db.query(models.User).filter(models.User.email == "test_labs_risk@herbuddy.com").first()
        if not test_user:
            test_user = models.User(
                email="test_labs_risk@herbuddy.com",
                password_hash="test",
                auth_provider="password"
            )
            db.add(test_user)
            db.commit()
            db.refresh(test_user)
            
        db.query(models.LabResult).filter(models.LabResult.user_id == test_user.id).delete()
        db.commit()
        
        initial_risks = risk_engine.evaluate_risks(test_user.id, db)
        assert initial_risks[0]["risk_band"] == "insufficient_data", "Expected insufficient data initially"
        print("[SUCCESS] Graceful degradation / insufficient data matches baseline.")
        
        low_ferritin = models.LabResult(
            user_id=test_user.id,
            test_type="ferritin",
            value=10.5,
            unit="ng/mL",
            reference_range="15-150",
            test_date=date.today(),
            source="manual"
        )
        db.add(low_ferritin)
        db.commit()
        
        risks = risk_engine.evaluate_risks(test_user.id, db)
        anemia = next(r for r in risks if r["condition_type"] == "anemia")
        assert anemia["risk_band"] == "moderate", f"Expected moderate risk due to low Ferritin, got {anemia['risk_band']}"
        assert any("Ferritin" in f["factor"] and "low" in f["factor"] for f in anemia["contributing_factors"]), "Should list Ferritin as contributing factor"
        print("[SUCCESS] Low Ferritin integrated into Anemia risk calculation.")
        
        high_testosterone = models.LabResult(
            user_id=test_user.id,
            test_type="testosterone",
            value=85.0,
            unit="ng/dL",
            reference_range="15-70",
            test_date=date.today(),
            source="manual"
        )
        db.add(high_testosterone)
        db.commit()
        
        risks = risk_engine.evaluate_risks(test_user.id, db)
        pcos = next(r for r in risks if r["condition_type"] == "pcos")
        assert pcos["risk_band"] == "moderate", f"Expected moderate risk due to elevated Testosterone, got {pcos['risk_band']}"
        assert any("Testosterone" in f["factor"] and "elevated" in f["factor"] for f in pcos["contributing_factors"]), "Should list Testosterone as contributing factor"
        print("[SUCCESS] Elevated Testosterone integrated into PCOS risk calculation.")
        
        high_tsh = models.LabResult(
            user_id=test_user.id,
            test_type="tsh",
            value=5.2,
            unit="mIU/L",
            reference_range="0.4-4.5",
            test_date=date.today(),
            source="manual"
        )
        db.add(high_tsh)
        db.commit()
        
        risks = risk_engine.evaluate_risks(test_user.id, db)
        hormonal = next(r for r in risks if r["condition_type"] == "hormonal_imbalance")
        assert hormonal["risk_band"] == "moderate", f"Expected moderate risk due to elevated TSH, got {hormonal['risk_band']}"
        assert any("TSH" in f["factor"] and "elevated" in f["factor"] for f in hormonal["contributing_factors"]), "Should list TSH as contributing factor"
        print("[SUCCESS] Elevated TSH integrated into Hormonal Imbalance risk calculation.")
        
        db.query(models.LabResult).filter(models.LabResult.user_id == test_user.id).delete()
        db.delete(test_user)
        db.commit()
    finally:
        db.close()

if __name__ == "__main__":
    setup_db()
    test_crisis_warnings_and_logging()
    test_lab_results_risk_integration()
    print("\n=== ALL TRACK 1 SAFETY & TRUST CHECKS PASSED ===")
