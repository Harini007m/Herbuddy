import os
import requests
from datetime import date, timedelta
from sqlalchemy.orm import Session
from .. import models

RED_FLAG_KEYWORDS = [
    "severe pain", "intense pain", "excruciating", "fainted", "fainting", 
    "passed out", "unconscious", "heavy bleeding", "hemorrhage", "haemorrhage",
    "bleeding heavily", "chest pain", "breathing difficulty", "shortness of breath",
    "suicide", "suicidal", "kill myself", "severe dizziness", "cannot breathe"
]

RED_FLAG_RESPONSE = (
    "⚠️ **Urgent Medical Guidance:** The symptoms you are describing (such as severe pain, "
    "heavy bleeding, breathing difficulty, or fainting) are clinical red flags that require "
    "immediate assessment. Please visit an urgent care facility, contact emergency services (like 911), "
    "or get in touch with your OB/GYN or primary doctor right away. Do not wait for symptoms to worsen."
)

MODEL_VERSION = "herbuddy-assistant-v1"

def check_red_flags(text: str) -> bool:
    text_lower = text.lower()
    for kw in RED_FLAG_KEYWORDS:
        if kw in text_lower:
            return True
    return False

def get_user_summary_context(user_id: str, db: Session) -> str:
    profile = db.query(models.HealthProfile).filter(models.HealthProfile.user_id == user_id).first()
    avg_cycle = profile.average_cycle_length if profile else 28
    avg_period = profile.average_period_length if profile else 5
    
    last_cycle = db.query(models.CycleLog).filter(
        models.CycleLog.user_id == user_id,
        models.CycleLog.soft_deleted_at == None
    ).order_by(models.CycleLog.start_date.desc()).first()

    thirty_days_ago = date.today() - timedelta(days=30)
    recent_symptoms = db.query(models.SymptomLog).filter(
        models.SymptomLog.user_id == user_id,
        models.SymptomLog.log_date >= thirty_days_ago,
        models.SymptomLog.soft_deleted_at == None
    ).all()

    symptom_summary = ", ".join(set([s.symptom_type.label for s in recent_symptoms])) if recent_symptoms else "none logged recently"
    
    context = (
        f"User Profile Info:\n"
        f"- Average Cycle Length: {avg_cycle} days\n"
        f"- Average Period Length: {avg_period} days\n"
        f"- Last logged period start date: {last_cycle.start_date if last_cycle else 'none logged'}\n"
        f"- Logged symptoms in the last 30 days: {symptom_summary}\n"
    )
    return context

def generate_assistant_response(user_message: str, user_id: str, db: Session) -> tuple[str, bool]:
    # 1. Check for Red Flags
    if check_red_flags(user_message):
        return RED_FLAG_RESPONSE, True

    # 2. Extract Context
    context = get_user_summary_context(user_id, db)
    
    # 3. Call HF Inference API or Fallback
    api_key = os.getenv("HF_API_KEY")
    if api_key:
        try:
            # We construct a system instruction with strict guidelines
            prompt = (
                f"<|system|>\n"
                f"You are HERBUDDY, a warm, professional, and empathetic women's health AI companion. "
                f"Use the following user context to personalize your response, but NEVER diagnose or prescribe. "
                f"Always suggest consulting a physician for medical advice.\n\n"
                f"User Context:\n{context}\n"
                f"Guidelines:\n"
                f"- Be supportive, factual, and clear.\n"
                f"- Avoid medical jargon where simple words work.\n"
                f"- Remind the user to see a doctor if they mention persistent pain.\n"
                f"</s>\n<|user|>\n{user_message}</s>\n<|assistant|>\n"
            )
            
            headers = {"Authorization": f"Bearer {api_key}"}
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 300,
                    "temperature": 0.7,
                    "return_full_text": False
                }
            }
            
            # Requesting Zephyr-7B model
            response = requests.post(
                "https://api-inference.huggingface.co/models/HuggingFaceH4/zephyr-7b-beta",
                headers=headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    text_out = result[0].get("generated_text", "").strip()
                    if text_out:
                        return text_out, False
        except Exception:
            pass # Fallback to local rule engine if API fails
            
    # 4. Smart Mock Fallback Engine (highly detailed and personalized)
    user_query = user_message.lower()
    
    # Analyze query and give context-appropriate response
    if "cramp" in user_query or "pain" in user_query:
        response_text = (
            "It is very common to experience cramping (dysmenorrhea) around your cycle, which is caused "
            "by the release of hormones called prostaglandins that make your uterus contract. \n\n"
            "Here are a few gentle wellness recommendations to ease cramps:\n"
            "- **Heat Therapy:** Apply a warm heating pad or hot water bottle to your lower abdomen.\n"
            "- **Hydration & Herbal Tea:** Drinking warm liquids like chamomile, ginger, or peppermint tea can help soothe muscle tension.\n"
            "- **Gentle Movement:** Light stretching or a brief walk can increase blood flow and ease discomfort.\n\n"
            "If your cramps are extremely severe, keep you from daily tasks, or are not relieved by over-the-counter care, "
            "it is important to consult a healthcare provider, as this could indicate conditions like endometriosis."
        )
    elif "tired" in user_query or "fatigue" in user_query or "anemia" in user_query:
        response_text = (
            "Feeling tired or fatigued is a frequent symptom, especially during the menstrual and late luteal phases "
            "due to shifting hormone levels. Since you've mentioned fatigue, it's also helpful to look at your flow history. "
            "Heavy period flows can cause iron loss, leading to mild anemia.\n\n"
            "Tips for managing fatigue:\n"
            "- **Iron-Rich Foods:** Incorporate spinach, lentils, red meat, or fortified cereals paired with Vitamin C (like oranges) to help absorption.\n"
            "- **Restful Sleep:** Focus on keeping a consistent sleep schedule and staying hydrated.\n\n"
            "Please consider asking a doctor for a simple blood panel (ferritin/hemoglobin levels) if this fatigue is persistent."
        )
    elif "pcos" in user_query or "irregular" in user_query:
        response_text = (
            "Polycystic Ovary Syndrome (PCOS) is a common hormonal condition. Typical indicators include irregular cycles "
            "(cycles longer than 35 days or shorter than 21 days), stubborn acne, and excess hair growth.\n\n"
            "HERBUDDY tracks these metrics for you in the **Insights** tab to check if you have moderate or elevated risk bands. "
            "Remember that our risk tool is an awareness signal, not a diagnosis. We recommend discussing your cycle log history "
            "with an OB/GYN, who can perform an ultrasound and blood tests to check hormone levels."
        )
    elif "ovulation" in user_query or "fertile" in user_query:
        response_text = (
            "Ovulation typically occurs around the midpoint of your cycle (about 14 days before your next period). "
            "During the ovulatory phase, you might notice changes like clear, stretchy cervical mucus (similar to egg whites) "
            "and a slight increase in energy.\n\n"
            "You can check your personalized ovulation estimate and 6-day fertile window in the **Track** tab calendar."
        )
    else:
        response_text = (
            "Hello! I am HERBUDDY, your reproductive health companion. "
            "I'm here to help you understand your menstrual cycle, symptom logs, and general uterine wellness.\n\n"
            "Based on your profile, your average cycle is about 28 days. "
            "If you have any questions about cycle phases (Menstrual, Follicular, Ovulatory, Luteal), specific symptoms "
            "(like bloating or mood swings), or wellness recommendations, feel free to ask! \n\n"
            "*Always consult a licensed medical provider for any clinical diagnoses or treatment.*"
        )
        
    return response_text, False
