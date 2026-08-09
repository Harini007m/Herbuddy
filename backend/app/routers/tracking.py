from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import date, timedelta, datetime
from typing import List, Optional
from ..database import get_db
from .. import models, schemas, auth_utils

router = APIRouter(tags=["tracking"])

def calculate_cycle_metrics(user_id: str, db: Session):
    # Fetch user profile for default values
    profile = db.query(models.HealthProfile).filter(models.HealthProfile.user_id == user_id).first()
    avg_cycle = (profile.average_cycle_length if profile and profile.average_cycle_length else 28) or 28
    avg_period = (profile.average_period_length if profile and profile.average_period_length else 5) or 5

    # Fetch actual cycle logs
    logs = db.query(models.CycleLog).filter(
        models.CycleLog.user_id == user_id,
        models.CycleLog.soft_deleted_at == None
    ).order_by(models.CycleLog.start_date.asc()).all()

    if len(logs) >= 2:
        # Calculate average cycle length from real intervals
        intervals = []
        for i in range(1, len(logs)):
            delta = (logs[i].start_date - logs[i-1].start_date).days
            if 15 <= delta <= 45:  # filter outliers
                intervals.append(delta)
        if intervals:
            avg_cycle = int(sum(intervals) / len(intervals))

    if logs:
        # Calculate average period length
        durations = []
        for log in logs:
            if log.end_date:
                duration = (log.end_date - log.start_date).days + 1
                if 1 <= duration <= 15:
                    durations.append(duration)
        if durations:
            avg_period = int(sum(durations) / len(durations))

    return avg_cycle, avg_period, logs

def get_day_and_phase(log_date: date, start_date: date, avg_cycle: int, avg_period: int):
    day = (log_date - start_date).days + 1
    if day < 1:
        return None, None
    
    # Cap cycle day if it exceeds avg_cycle but next cycle hasn't been logged yet
    # Or just keep it as is. Usually, it stays in luteal.
    if day <= avg_period:
        phase = "menstrual"
    elif day < avg_cycle - 15:
        phase = "follicular"
    elif day <= avg_cycle - 13:
        phase = "ovulatory"
    else:
        phase = "luteal"
        
    return day, phase

# --- Cycle Endpoints ---

@router.get("/cycles", response_model=List[schemas.CycleLogResponse])
def get_cycles(current_user: models.User = Depends(auth_utils.get_current_user), db: Session = Depends(get_db)):
    return db.query(models.CycleLog).filter(
        models.CycleLog.user_id == current_user.id,
        models.CycleLog.soft_deleted_at == None
    ).order_by(models.CycleLog.start_date.desc()).all()

@router.post("/cycles", response_model=schemas.CycleLogResponse, status_code=status.HTTP_201_CREATED)
def create_cycle(
    cycle_data: schemas.CycleLogCreate,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    # Ensure start date is valid
    if cycle_data.end_date and cycle_data.end_date < cycle_data.start_date:
        raise HTTPException(status_code=400, detail="End date must be on or after start date")

    new_cycle = models.CycleLog(
        user_id=current_user.id,
        start_date=cycle_data.start_date,
        end_date=cycle_data.end_date,
        flow_intensity=cycle_data.flow_intensity,
        notes=cycle_data.notes,
        source="manual"
    )
    db.add(new_cycle)
    db.commit()
    db.refresh(new_cycle)
    return new_cycle

@router.patch("/cycles/{cycle_id}", response_model=schemas.CycleLogResponse)
def update_cycle(
    cycle_id: str,
    cycle_data: schemas.CycleLogCreate,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    cycle = db.query(models.CycleLog).filter(
        models.CycleLog.id == cycle_id,
        models.CycleLog.user_id == current_user.id,
        models.CycleLog.soft_deleted_at == None
    ).first()
    if not cycle:
        raise HTTPException(status_code=404, detail="Cycle log not found")

    cycle.start_date = cycle_data.start_date
    cycle.end_date = cycle_data.end_date
    if cycle_data.flow_intensity is not None:
        cycle.flow_intensity = cycle_data.flow_intensity
    if cycle_data.notes is not None:
        cycle.notes = cycle_data.notes

    if cycle.end_date and cycle.end_date < cycle.start_date:
        raise HTTPException(status_code=400, detail="End date must be on or after start date")

    db.commit()
    db.refresh(cycle)
    return cycle

@router.delete("/cycles/{cycle_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cycle(
    cycle_id: str,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    cycle = db.query(models.CycleLog).filter(
        models.CycleLog.id == cycle_id,
        models.CycleLog.user_id == current_user.id
    ).first()
    if not cycle:
        raise HTTPException(status_code=404, detail="Cycle log not found")

    cycle.soft_deleted_at = date.today() # soft delete
    db.commit()
    return None

@router.get("/cycles/prediction")
def get_prediction(current_user: models.User = Depends(auth_utils.get_current_user), db: Session = Depends(get_db)):
    avg_cycle, avg_period, logs = calculate_cycle_metrics(current_user.id, db)
    
    if not logs:
        return {
            "has_prediction": False,
            "message": "Log a cycle to start getting predictions.",
            "average_cycle_length": avg_cycle,
            "average_period_length": avg_period
        }

    last_log = logs[-1] # Most recent cycle start date
    predicted_start = last_log.start_date + timedelta(days=avg_cycle)
    predicted_end = predicted_start + timedelta(days=avg_period - 1)
    
    # Ovulation typically happens 14 days before next period
    ovulation_date = predicted_start - timedelta(days=14)
    # Fertile window is usually 5 days before ovulation plus ovulation day
    fertile_start = ovulation_date - timedelta(days=4)
    fertile_end = ovulation_date + timedelta(days=1)
    
    countdown = (predicted_start - date.today()).days

    # Determine current day & phase based on last logged cycle
    current_day, current_phase = get_day_and_phase(date.today(), last_log.start_date, avg_cycle, avg_period)

    return {
        "has_prediction": True,
        "predicted_next_start": predicted_start,
        "predicted_next_end": predicted_end,
        "predicted_ovulation_date": ovulation_date,
        "fertile_window_start": fertile_start,
        "fertile_window_end": fertile_end,
        "countdown": countdown if countdown >= 0 else 0,
        "current_day": current_day,
        "current_phase": current_phase,
        "average_cycle_length": avg_cycle,
        "average_period_length": avg_period
    }

# --- Symptom Endpoints ---

@router.get("/symptoms/types", response_model=List[schemas.SymptomTypeResponse])
def get_symptom_types(db: Session = Depends(get_db)):
    return db.query(models.SymptomType).all()

@router.get("/symptoms", response_model=List[schemas.SymptomLogResponse])
def get_symptoms(current_user: models.User = Depends(auth_utils.get_current_user), db: Session = Depends(get_db)):
    symptoms = db.query(models.SymptomLog).filter(
        models.SymptomLog.user_id == current_user.id,
        models.SymptomLog.soft_deleted_at == None
    ).order_by(models.SymptomLog.log_date.desc()).all()

    # Enrich symptom response with labels and categories
    enriched = []
    for sym in symptoms:
        res = schemas.SymptomLogResponse.from_orm(sym)
        res.symptom_label = sym.symptom_type.label
        res.category = sym.symptom_type.category
        enriched.append(res)
    return enriched

@router.post("/symptoms", response_model=schemas.SymptomLogResponse, status_code=status.HTTP_201_CREATED)
def create_symptom(
    sym_data: schemas.SymptomLogCreate,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    symptom_type = db.query(models.SymptomType).filter(models.SymptomType.id == sym_data.symptom_type_id).first()
    if not symptom_type:
        raise HTTPException(status_code=404, detail="Symptom type not found")

    # Compute cycle day and phase relative to the most recent cycle start date
    avg_cycle, avg_period, logs = calculate_cycle_metrics(current_user.id, db)
    cycle_day, cycle_phase = None, None
    if logs:
        # Find the cycle log that is closest to but before or on log_date
        applicable_log = None
        for log in reversed(logs):
            if log.start_date <= sym_data.log_date:
                applicable_log = log
                break
        if applicable_log:
            cycle_day, cycle_phase = get_day_and_phase(sym_data.log_date, applicable_log.start_date, avg_cycle, avg_period)

    new_symptom = models.SymptomLog(
        user_id=current_user.id,
        symptom_type_id=sym_data.symptom_type_id,
        log_date=sym_data.log_date,
        severity=sym_data.severity,
        cycle_phase=cycle_phase,
        cycle_day=cycle_day,
        notes=sym_data.notes
    )
    db.add(new_symptom)
    db.commit()
    db.refresh(new_symptom)

    res = schemas.SymptomLogResponse.from_orm(new_symptom)
    res.symptom_label = symptom_type.label
    res.category = symptom_type.category
    return res

@router.delete("/symptoms/{symptom_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_symptom(
    symptom_id: str,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    symptom = db.query(models.SymptomLog).filter(
        models.SymptomLog.id == symptom_id,
        models.SymptomLog.user_id == current_user.id
    ).first()
    if not symptom:
        raise HTTPException(status_code=404, detail="Symptom log not found")

    symptom.soft_deleted_at = datetime.utcnow()
    db.commit()
    return None
