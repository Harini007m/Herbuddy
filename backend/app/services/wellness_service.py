import os
from datetime import date
from sqlalchemy.orm import Session
from .. import models
from ..routers import tracking

def calculate_daily_wellness_score(user_id: str, score_date: date, db: Session) -> models.WellnessScore:
    base_score = 10.0
    
    # 1. Fetch Cycle Phase & Day
    avg_cycle, avg_period, logs = tracking.calculate_cycle_metrics(user_id, db)
    
    # Find the most recent cycle start date relative to score_date
    recent_cycle = None
    if logs:
        # Filter cycles that started on or before the score_date
        past_logs = [log for log in logs if log.start_date <= score_date]
        if past_logs:
            recent_cycle = max(past_logs, key=lambda l: l.start_date)
            
    phase = "unknown"
    phase_deduction = 0.0
    cycle_day = None
    
    if recent_cycle:
        day, computed_phase = tracking.get_day_and_phase(score_date, recent_cycle.start_date, avg_cycle, avg_period)
        if computed_phase:
            phase = computed_phase.lower()
            cycle_day = day
            if phase == "menstrual":
                phase_deduction = 1.0
            elif phase == "luteal":
                phase_deduction = 0.5

    # 2. Fetch Symptom Logs for today
    symptoms = db.query(models.SymptomLog).filter(
        models.SymptomLog.user_id == user_id,
        models.SymptomLog.log_date == score_date,
        models.SymptomLog.soft_deleted_at == None
    ).all()
    
    symptoms_deduction = 0.0
    logged_symptoms = []
    for s in symptoms:
        severity = s.severity # 1 (mild), 2 (moderate), 3 (severe)
        logged_symptoms.append({"label": s.symptom_type.label, "severity": severity})
        if severity == 3:
            symptoms_deduction += 1.5
        elif severity == 2:
            symptoms_deduction += 1.0
        else:
            symptoms_deduction += 0.5

    # 3. Fetch Medication Logs active today
    medications = db.query(models.MedicationLog).filter(
        models.MedicationLog.user_id == user_id,
        models.MedicationLog.start_date <= score_date
    ).all()
    
    active_meds = []
    medication_bonus = 0.0
    for med in medications:
        if med.end_date is None or med.end_date >= score_date:
            active_meds.append(med.name)
            medication_bonus = 0.5  # Cap the bonus at +0.5 total even for multiple medications
            
    # Calculate final score
    final_score = base_score - phase_deduction - symptoms_deduction + medication_bonus
    final_score = max(1.0, min(10.0, final_score))
    
    inputs_breakdown = {
        "base_score": base_score,
        "cycle_day": cycle_day,
        "phase": phase,
        "phase_deduction": phase_deduction,
        "symptoms_deduction": symptoms_deduction,
        "logged_symptoms": logged_symptoms,
        "medication_bonus": medication_bonus,
        "active_meds": active_meds
    }
    
    # Check if a score already exists
    existing = db.query(models.WellnessScore).filter(
        models.WellnessScore.user_id == user_id,
        models.WellnessScore.score_date == score_date
    ).first()
    
    if existing:
        existing.score_value = final_score
        existing.inputs = inputs_breakdown
        db.commit()
        db.refresh(existing)
        return existing
    else:
        new_score = models.WellnessScore(
            user_id=user_id,
            score_date=score_date,
            score_value=final_score,
            inputs=inputs_breakdown
        )
        db.add(new_score)
        db.commit()
        db.refresh(new_score)
        return new_score
