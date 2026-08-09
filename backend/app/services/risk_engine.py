from datetime import date, timedelta
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from .. import models

RULES_VERSION = "herbuddy-rules-v1.0"

def evaluate_risks(user_id: str, db: Session) -> List[Dict[str, Any]]:
    # Get user profile
    profile = db.query(models.HealthProfile).filter(models.HealthProfile.user_id == user_id).first()
    known_conditions = (profile.known_conditions if profile and profile.known_conditions else []) or []

    # Get cycle logs
    cycles = db.query(models.CycleLog).filter(
        models.CycleLog.user_id == user_id,
        models.CycleLog.soft_deleted_at == None
    ).order_by(models.CycleLog.start_date.asc()).all()

    # Get symptom logs (last 90 days)
    ninety_days_ago = date.today() - timedelta(days=90)
    symptoms = db.query(models.SymptomLog).filter(
        models.SymptomLog.user_id == user_id,
        models.SymptomLog.log_date >= ninety_days_ago,
        models.SymptomLog.soft_deleted_at == None
    ).all()

    # Check if there is enough data
    # We need at least 1 cycle log OR at least 2 logged symptoms to draw any basic insights
    if not cycles and not symptoms:
        return [
            create_insufficient_data_response("pcos"),
            create_insufficient_data_response("anemia"),
            create_insufficient_data_response("hormonal_imbalance")
        ]

    # Calculate cycle statistics
    cycle_intervals = []
    cycle_variability = 0
    avg_cycle_len = 28
    if len(cycles) >= 2:
        for i in range(1, len(cycles)):
            interval = (cycles[i].start_date - cycles[i-1].start_date).days
            if 15 <= interval <= 45:
                cycle_intervals.append(interval)
        if cycle_intervals:
            avg_cycle_len = sum(cycle_intervals) / len(cycle_intervals)
            # Simple measure of variance (range)
            cycle_variability = max(cycle_intervals) - min(cycle_intervals)

    # Count relevant symptoms and flow intensities
    heavy_flow_count = sum(1 for c in cycles if c.flow_intensity == "heavy")
    fatigue_score = 0
    dizziness_score = 0
    acne_score = 0
    mood_score = 0
    bloating_score = 0

    for s in symptoms:
        label = s.symptom_type.label.lower()
        if "fatigue" in label:
            fatigue_score = max(fatigue_score, s.severity)
        elif "dizziness" in label:
            dizziness_score = max(dizziness_score, s.severity)
        elif "acne" in label:
            acne_score = max(acne_score, s.severity)
        elif "mood" in label or "anxiety" in label or "irritability" in label:
            mood_score = max(mood_score, s.severity)
        elif "bloating" in label:
            bloating_score = max(bloating_score, s.severity)

    results = []

    # 1. ANEMIA RISK ASSESSMENT
    anemia_score = 0.0
    anemia_factors = []
    if "anemia" in known_conditions:
        anemia_score = 100.0
        anemia_factors.append({"factor": "User has self-reported a prior clinical diagnosis of Anemia.", "weight": 1.0})
    else:
        # Check heavy flow
        if heavy_flow_count >= 2:
            anemia_score += 45.0
            anemia_factors.append({"factor": f"Frequent heavy flow intensity detected ({heavy_flow_count} cycles). Heavy menstrual bleeding is a primary risk factor for iron-deficiency anemia.", "weight": 0.45})
        elif heavy_flow_count == 1:
            anemia_score += 25.0
            anemia_factors.append({"factor": "Heavy flow intensity reported in a cycle. Heavy flow is linked to significant iron loss.", "weight": 0.25})

        # Check fatigue
        if fatigue_score >= 2:
            pts = 15.0 if fatigue_score == 2 else 25.0
            anemia_score += pts
            anemia_factors.append({"factor": f"Persistent {'moderate' if fatigue_score == 2 else 'severe'} fatigue logged. Low iron levels reduce oxygen transport, resulting in muscle and mental fatigue.", "weight": pts/100})

        # Check dizziness
        if dizziness_score >= 1:
            pts = 10.0 if dizziness_score == 1 else 20.0
            anemia_score += pts
            anemia_factors.append({"factor": f"Logged {'mild' if dizziness_score == 1 else 'moderate-to-severe'} dizziness or lightheadedness, which can occur with low hemoglobin levels.", "weight": pts/100})

    results.append(create_risk_object("anemia", anemia_score, anemia_factors))

    # 2. PCOS RISK ASSESSMENT
    pcos_score = 0.0
    pcos_factors = []
    if "pcos" in known_conditions:
        pcos_score = 100.0
        pcos_factors.append({"factor": "User has self-reported a prior clinical diagnosis of PCOS.", "weight": 1.0})
    else:
        # Irregular cycle interval
        if cycle_variability >= 8:
            pcos_score += 40.0
            pcos_factors.append({"factor": f"Significant cycle length variability detected ({cycle_variability} days variation). Irregular cycles indicate potential anovulation, a key criterion for PCOS.", "weight": 0.4})
        elif avg_cycle_len > 35 or avg_cycle_len < 21:
            pcos_score += 30.0
            pcos_factors.append({"factor": f"Average cycle length of {avg_cycle_len:.1f} days falls outside the standard 21-35 day range (oligomenorrhea/polymenorrhea).", "weight": 0.3})

        # Acne (hyperandrogenism indicator)
        if acne_score >= 2:
            pts = 15.0 if acne_score == 2 else 30.0
            pcos_score += pts
            pcos_factors.append({"factor": f"Logged {'moderate' if acne_score == 2 else 'severe'} acne. Excess androgen hormones often stimulate sebaceous glands, a typical PCOS symptom.", "weight": pts/100})

        # Bloating / weight goals
        if bloating_score >= 2:
            pcos_score += 15.0
            pcos_factors.append({"factor": "Moderate-to-severe bloating or metabolic distress symptoms logged.", "weight": 0.15})

    results.append(create_risk_object("pcos", pcos_score, pcos_factors))

    # 3. HORMONAL IMBALANCE RISK ASSESSMENT
    hormonal_score = 0.0
    hormonal_factors = []
    
    # Check general cycle irregularities
    if cycle_variability >= 6:
        hormonal_score += 35.0
        hormonal_factors.append({"factor": f"Cycle variation of {cycle_variability} days indicates fluctuating estrogen/progesterone ratios.", "weight": 0.35})
        
    # Check severe mood swings
    if mood_score >= 2:
        pts = 15.0 if mood_score == 2 else 30.0
        hormonal_score += pts
        hormonal_factors.append({"factor": f"Logged {'moderate' if mood_score == 2 else 'severe'} mood swings or hormonal mood changes, corresponding to rapid hormone shifts.", "weight": pts/100})

    # Check skin / sleep symptoms
    if acne_score >= 1 or bloating_score >= 1:
        hormonal_score += 15.0
        hormonal_factors.append({"factor": "Physical markers like active acne flare-ups or bloating suggest active hormone fluctuations.", "weight": 0.15})

    results.append(create_risk_object("hormonal_imbalance", hormonal_score, hormonal_factors))

    return results

def create_insufficient_data_response(condition: str) -> Dict[str, Any]:
    return {
        "condition_type": condition,
        "risk_band": "insufficient_data",
        "score_raw": 0,
        "contributing_factors": [{"factor": "Not enough logged data yet. Continue tracking your cycles and daily symptoms for an assessment.", "weight": 0.0}],
        "ruleset_version": RULES_VERSION
    }

def create_risk_object(condition: str, score: float, factors: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not factors:
        factors = [{"factor": "No risk factors identified from current logs.", "weight": 0.0}]
        
    # Cap score at 100
    score = min(score, 100.0)

    # Categorize band
    if score < 25.0:
        band = "low"
    elif score < 60.0:
        band = "moderate"
    else:
        band = "elevated"

    return {
        "condition_type": condition,
        "risk_band": band,
        "score_raw": score,
        "contributing_factors": factors,
        "ruleset_version": RULES_VERSION
    }
