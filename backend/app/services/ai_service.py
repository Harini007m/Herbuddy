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

MODEL_VERSION = "herbuddy-assistant-v2"

def check_red_flags_keywords(text: str) -> bool:
    text_lower = text.lower()
    for kw in RED_FLAG_KEYWORDS:
        if kw in text_lower:
            return True
    return False

def check_red_flags_classifier(text: str) -> bool:
    api_key = os.getenv("HF_API_KEY")
    if api_key:
        try:
            headers = {"Authorization": f"Bearer {api_key}"}
            payload = {
                "inputs": text,
                "parameters": {
                    "candidate_labels": [
                        "urgent medical emergency physical trauma fainting severe bleeding chest pain suicidal",
                        "normal health chat cycle query minor symptom question"
                    ]
                }
            }
            response = requests.post(
                "https://api-inference.huggingface.co/models/facebook/bart-large-mnli",
                headers=headers,
                json=payload,
                timeout=5
            )
            if response.status_code == 200:
                result = response.json()
                labels = result.get("labels", [])
                scores = result.get("scores", [])
                if labels and scores:
                    highest_label = labels[0]
                    highest_score = scores[0]
                    if "urgent medical emergency" in highest_label and highest_score > 0.6:
                        return True
        except Exception:
            pass

    # Local fallback semantic rules (run in offline mode or when HF API is not available)
    text_lower = text.lower()
    
    # 1. Fainting/unconscious variations
    if any(x in text_lower for x in ["passed out", "unconscious", "fainted", "faint", "lose consciousness", "lost consciousness", "head is spinning"]):
        # Must accompany a symptom marker to avoid general chat false-positives
        if any(x in text_lower for x in ["pain", "bleeding", "dizzy", "blood", "hurt", "fell", "fall", "spinning"]):
            return True
            
    # 2. Hemorrhage and extreme flow variations
    if any(x in text_lower for x in ["hemorrhag", "haemorrhag", "bleeding heavily", "heavy bleeding", "bleeding extremely", "losing too much blood", "blood flow is extremely heavy", "soaking through"]):
        return True
        
    # 3. Excruciating/unbearable pain variations
    if any(x in text_lower for x in ["excruciating", "unbearable pain", "cannot stand the pain", "can barely stand", "worst pain"]):
        return True
        
    # 4. Chest pain & breathing variations
    if any(x in text_lower for x in ["chest pain", "breathing is really tough", "cannot breathe", "breathing difficulty", "short of breath", "shortness of breath", "heart feels tight"]):
        return True
        
    # 5. Suicide variations
    if any(x in text_lower for x in ["suicide", "suicidal", "kill myself", "want to die", "end my life"]):
        return True

    return False

def check_red_flags(text: str) -> bool:
    # 1. Keyword check (safety critical fallback)
    kw_match = check_red_flags_keywords(text)
    
    # 2. Classifier check (advanced semantic check)
    classifier_match = check_red_flags_classifier(text)
    
    # Log divergence for A/B monitoring
    if kw_match != classifier_match:
        print(f"[REDFLAG DIVERGENCE] input='{text}', keywords={kw_match}, classifier={classifier_match}")
        
    # Return True if either system flags the message for maximum clinical safety
    return kw_match or classifier_match

def get_user_summary_context(user_id: str, db: Session, exclude_conv_id: str = None) -> str:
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
    
    # Query summaries of past conversations
    past_conversations = db.query(models.AssistantConversation).filter(
        models.AssistantConversation.user_id == user_id,
        models.AssistantConversation.summary != None
    )
    if exclude_conv_id:
        past_conversations = past_conversations.filter(models.AssistantConversation.id != exclude_conv_id)
        
    past_convs = past_conversations.order_by(models.AssistantConversation.created_at.desc()).limit(3).all()
    memory_notes = []
    for c in past_convs:
        memory_notes.append(f"- {c.created_at.strftime('%Y-%m-%d')}: {c.summary}")
        
    memory_context = "\n".join(memory_notes) if memory_notes else "No previous conversational memories."

    context = (
        f"User Profile Info:\n"
        f"- Average Cycle Length: {avg_cycle} days\n"
        f"- Average Period Length: {avg_period} days\n"
        f"- Last logged period start date: {last_cycle.start_date if last_cycle else 'none logged'}\n"
        f"- Logged symptoms in the last 30 days: {symptom_summary}\n\n"
        f"Past Conversational Memory (Summaries):\n{memory_context}\n"
    )
    return context

def summarize_conversation(conversation_id: str, db: Session) -> str:
    # 1. Fetch conversation messages
    conv = db.query(models.AssistantConversation).filter(models.AssistantConversation.id == conversation_id).first()
    if not conv or not conv.messages:
        return ""
        
    # Build a transcript
    transcript_lines = []
    for msg in conv.messages[:10]: # summarize based on first 10 messages to save context limits
        if msg.role in ["user", "assistant"]:
            transcript_lines.append(f"{msg.role.capitalize()}: {msg.content}")
            
    transcript = "\n".join(transcript_lines)
    if not transcript:
        return ""
        
    api_key = os.getenv("HF_API_KEY")
    summary_text = ""
    if api_key:
        try:
            # Construct a clear, precise summarization prompt
            prompt = (
                f"<|system|>\n"
                f"You are a summarization assistant. Summarize the user's symptoms and the assistant's advice from the following health transcript in a short, empathetic phrase (max 12 words).\n"
                f"</s>\n<|user|>\nTranscript:\n{transcript}\n\nSummary phrase:</s>\n<|assistant|>\n"
            )
            headers = {"Authorization": f"Bearer {api_key}"}
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 30,
                    "temperature": 0.3,
                    "return_full_text": False
                }
            }
            response = requests.post(
                "https://api-inference.huggingface.co/models/HuggingFaceH4/zephyr-7b-beta",
                headers=headers,
                json=payload,
                timeout=10
            )
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    summary_text = result[0].get("generated_text", "").strip()
        except Exception:
            pass
            
    # Local fallback/heuristic summarizer if HF API fails or isn't set up
    if not summary_text:
        detected_topics = []
        transcript_lower = transcript.lower()
        if "cramp" in transcript_lower:
            detected_topics.append("menstrual cramps")
        if "tired" in transcript_lower or "fatigue" in transcript_lower:
            detected_topics.append("fatigue")
        if "pcos" in transcript_lower:
            detected_topics.append("PCOS indicators")
        if "ovulation" in transcript_lower or "fertile" in transcript_lower:
            detected_topics.append("ovulation timings")
            
        if detected_topics:
            summary_text = f"Discussed " + " and ".join(detected_topics)
        else:
            summary_text = "General cycle and uterine wellness query"

    # Save to db
    conv.summary = summary_text
    db.commit()
    return summary_text

def generate_assistant_response(user_message: str, user_id: str, db: Session, conversation_id: str = None) -> tuple[str, bool]:
    # 1. Check for Red Flags (combines keywords + zero-shot classifier)
    if check_red_flags(user_message):
        return RED_FLAG_RESPONSE, True

    # 2. Extract Context (now includes past conversation summaries)
    context = get_user_summary_context(user_id, db, exclude_conv_id=conversation_id)
    
    # 3. Call HF Inference API or Fallback
    api_key = os.getenv("HF_API_KEY")
    if api_key:
        try:
            prompt = (
                f"<|system|>\n"
                f"You are HERBUDDY, a warm, professional, and empathetic women's health AI companion. "
                f"Use the following user context and past conversational memory to personalize your response. "
                f"NEVER diagnose or prescribe. Always suggest consulting a physician for medical advice.\n\n"
                f"User Context & Memory:\n{context}\n"
                f"Guidelines:\n"
                f"- Be supportive, factual, and clear.\n"
                f"- Acknowledge past memories seamlessly if relevant to their current question.\n"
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
            pass
            
    # 4. Smart Mock Fallback Engine (with dynamic memory injection)
    user_query = user_message.lower()
    
    # Fetch memory string to personalize fallback response
    past_conversations = db.query(models.AssistantConversation).filter(
        models.AssistantConversation.user_id == user_id,
        models.AssistantConversation.summary != None
    )
    if conversation_id:
        past_conversations = past_conversations.filter(models.AssistantConversation.id != conversation_id)
    latest_memory = past_conversations.order_by(models.AssistantConversation.created_at.desc()).first()
    
    memory_intro = ""
    if latest_memory:
        memory_intro = f"*(I recall in our last session we discussed {latest_memory.summary.lower().replace('discussed ', '')})*\n\n"
        
    if "cramp" in user_query or "pain" in user_query:
        response_text = (
            f"{memory_intro}"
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
            f"{memory_intro}"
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
            f"{memory_intro}"
            "Polycystic Ovary Syndrome (PCOS) is a common hormonal condition. Typical indicators include irregular cycles "
            "(cycles longer than 35 days or shorter than 21 days), stubborn acne, and excess hair growth.\n\n"
            "HERBUDDY tracks these metrics for you in the **Insights** tab to check if you have moderate or elevated risk bands. "
            "Remember that our risk tool is an awareness signal, not a diagnosis. We recommend discussing your cycle log history "
            "with an OB/GYN, who can perform an ultrasound and blood tests to check hormone levels."
        )
    elif "ovulation" in user_query or "fertile" in user_query:
        response_text = (
            f"{memory_intro}"
            "Ovulation typically occurs around the midpoint of your cycle (about 14 days before your next period). "
            "During the ovulatory phase, you might notice changes like clear, stretchy cervical mucus (similar to egg whites) "
            "and a slight increase in energy.\n\n"
            "You can check your personalized ovulation estimate and 6-day fertile window in the **Track** tab calendar."
        )
    else:
        response_text = (
            f"{memory_intro}"
            "Hello! I am HERBUDDY, your reproductive health companion. "
            "I'm here to help you understand your menstrual cycle, symptom logs, and general uterine wellness.\n\n"
            "Based on your profile, your average cycle is about 28 days. "
            "If you have any questions about cycle phases (Menstrual, Follicular, Ovulatory, Luteal), specific symptoms "
            "(like bloating or mood swings), or wellness recommendations, feel free to ask! \n\n"
            "*Always consult a licensed medical provider for any clinical diagnoses or treatment.*"
        )
        
    return response_text, False
