from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, timedelta
from decimal import Decimal
from pydantic import BaseModel, field_validator
from ..database import get_db
from .. import models
from ..auth_utils import get_current_user

router = APIRouter(prefix="/advanced", tags=["Advanced Features"])

# --- PYDANTIC SCHEMAS ---
class LabResultCreate(BaseModel):
    test_type: str
    value: float
    unit: str
    reference_range: Optional[str] = None
    test_date: date

class LabResultResponse(BaseModel):
    id: str
    test_type: str
    value: float
    unit: str
    reference_range: Optional[str] = None
    test_date: date
    source: str

    model_config = {"from_attributes": True}

    @field_validator('value', mode='before')
    @classmethod
    def coerce_decimal_to_float(cls, v):
        if isinstance(v, Decimal):
            return float(v)
        return v

class MedicationLogCreate(BaseModel):
    name: str
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    start_date: date
    end_date: Optional[date] = None
    notes: Optional[str] = None

class MedicationLogResponse(BaseModel):
    id: str
    name: str
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    start_date: date
    end_date: Optional[date] = None
    notes: Optional[str] = None
    
    class Config:
        from_attributes = True

class PatternInsightResponse(BaseModel):
    id: str
    pattern_type: str
    description: str
    confidence: float = None
    supporting_data: List = []
    
    class Config:
        from_attributes = True

# --- LAB RESULTS ENDPOINTS ---
@router.get("/labs", response_model=List[LabResultResponse])
def get_labs(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(models.LabResult).filter(models.LabResult.user_id == current_user.id).order_by(models.LabResult.test_date.desc()).all()

@router.post("/labs", response_model=LabResultResponse, status_code=status.HTTP_201_CREATED)
def create_lab(lab_data: LabResultCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_lab = models.LabResult(
        user_id=current_user.id,
        test_type=lab_data.test_type,
        value=lab_data.value,
        unit=lab_data.unit,
        reference_range=lab_data.reference_range,
        test_date=lab_data.test_date
    )
    db.add(db_lab)
    db.commit()
    db.refresh(db_lab)
    return db_lab

@router.delete("/labs/{lab_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lab(lab_id: str, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_lab = db.query(models.LabResult).filter(models.LabResult.id == lab_id, models.LabResult.user_id == current_user.id).first()
    if not db_lab:
        raise HTTPException(status_code=404, detail="Lab result not found")
    db.delete(db_lab)
    db.commit()

# --- MEDICATIONS ENDPOINTS ---
@router.get("/medications", response_model=List[MedicationLogResponse])
def get_meds(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(models.MedicationLog).filter(models.MedicationLog.user_id == current_user.id).order_by(models.MedicationLog.start_date.desc()).all()

@router.post("/medications", response_model=MedicationLogResponse, status_code=status.HTTP_201_CREATED)
def create_med(med_data: MedicationLogCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_med = models.MedicationLog(
        user_id=current_user.id,
        name=med_data.name,
        dosage=med_data.dosage,
        frequency=med_data.frequency,
        start_date=med_data.start_date,
        end_date=med_data.end_date,
        notes=med_data.notes
    )
    db.add(db_med)
    db.commit()
    db.refresh(db_med)
    return db_med

@router.delete("/medications/{med_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_med(med_id: str, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_med = db.query(models.MedicationLog).filter(models.MedicationLog.id == med_id, models.MedicationLog.user_id == current_user.id).first()
    if not db_med:
        raise HTTPException(status_code=404, detail="Medication entry not found")
    db.delete(db_med)
    db.commit()

# --- PATTERN INSIGHT CLUSTERING ENDPOINT ---
@router.get("/patterns", response_model=List[PatternInsightResponse])
def get_patterns(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    # 1. Fetch user's symptom logs & cycle logs
    symptoms = db.query(models.SymptomLog).filter(
        models.SymptomLog.user_id == current_user.id,
        models.SymptomLog.soft_deleted_at == None
    ).all()
    
    cycles = db.query(models.CycleLog).filter(
        models.CycleLog.user_id == current_user.id,
        models.CycleLog.soft_deleted_at == None
    ).order_by(models.CycleLog.start_date.asc()).all()

    insights = []

    # 2. Run timing correlation analysis (Clustering logic)
    # Check if a specific symptom (e.g. Cramps or Fatigue) consistently precedes cycle starts by 1-3 days
    if len(cycles) >= 2 and len(symptoms) >= 3:
        correlations = {} # symptom_label -> list of days before next cycle
        
        for symptom in symptoms:
            # Find the next cycle start date relative to the symptom log date
            next_cycle = None
            for cycle in cycles:
                if cycle.start_date > symptom.log_date:
                    next_cycle = cycle
                    break
            
            if next_cycle:
                days_before = (next_cycle.start_date - symptom.log_date).days
                # If symptom is logged 1 to 4 days before next period start, cluster it
                if 1 <= days_before <= 4:
                    label = symptom.symptom_label or f"Symptom #{symptom.symptom_type_id}"
                    correlations.setdefault(label, []).append({
                        "symptom_date": str(symptom.log_date),
                        "cycle_start": str(next_cycle.start_date),
                        "days_before": days_before
                    })

        # Build insights for symptoms that repeat this pattern at least 2 times
        for label, occurrences in correlations.items():
            if len(occurrences) >= 2:
                desc = f"Observed pattern: {label} occurred 1-4 days prior to your cycle start date across {len(occurrences)} cycles."
                
                # Check if this insight already exists in db to avoid duplicates
                existing = db.query(models.PatternInsight).filter(
                    models.PatternInsight.user_id == current_user.id,
                    models.PatternInsight.description == desc
                ).first()
                
                if not existing:
                    new_insight = models.PatternInsight(
                        user_id=current_user.id,
                        pattern_type="symptom_timing_correlation",
                        description=desc,
                        confidence=0.85,
                        supporting_data=occurrences
                    )
                    db.add(new_insight)
                    db.commit()
                    db.refresh(new_insight)
                    insights.append(new_insight)
                else:
                    insights.append(existing)

    # Fallback default pattern if no data correlations found yet
    if not insights:
        # Fetch existing patterns from DB
        db_insights = db.query(models.PatternInsight).filter(models.PatternInsight.user_id == current_user.id).all()
        if db_insights:
            return db_insights
            
    return insights
