from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from .. import models, schemas, auth_utils
from ..services import risk_engine

router = APIRouter(prefix="/risk-assessment", tags=["risk"])

@router.get("", response_model=List[schemas.RiskAssessmentResponse])
def get_current_risk(
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    # Evaluate risks in real-time
    evaluations = risk_engine.evaluate_risks(current_user.id, db)
    
    # Store these evaluations in the database for tracking history
    stored_assessments = []
    for eval_data in evaluations:
        assessment = models.RiskAssessment(
            user_id=current_user.id,
            condition_type=eval_data["condition_type"],
            risk_band=eval_data["risk_band"],
            score_raw=eval_data["score_raw"],
            contributing_factors=eval_data["contributing_factors"],
            ruleset_version=eval_data["ruleset_version"]
        )
        db.add(assessment)
        stored_assessments.append(assessment)
    
    db.commit()
    for sa in stored_assessments:
        db.refresh(sa)

    return stored_assessments

@router.get("/history", response_model=List[schemas.RiskAssessmentResponse])
def get_risk_history(
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    # Return previous risk records sorted by time
    return db.query(models.RiskAssessment).filter(
        models.RiskAssessment.user_id == current_user.id
    ).order_by(models.RiskAssessment.generated_at.desc()).all()
