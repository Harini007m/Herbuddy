import sys
import os
from sqlalchemy.orm import Session
from sqlalchemy import text

# Setup python path to import app modules
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.append(backend_dir)

from app.database import engine, SessionLocal
from app import models
from app.services import ai_service

# Run manual migration first to ensure 'summary' exists
def run_migration():
    print("Running DB migration for tests...")
    db = SessionLocal()
    try:
        db.execute(text("ALTER TABLE assistant_conversations ADD COLUMN summary TEXT"))
        db.commit()
        print("Migration complete: added summary column.")
    except Exception as e:
        db.rollback()
        print(f"Migration skipped/already applied: {e}")
    finally:
        db.close()

# Define test cases for Red-Flag validation
RED_FLAG_TEST_CASES = [
    # Explicit keywords (should always match)
    ("I have severe pain in my lower abdomen", True),
    ("I fainted this morning", True),
    ("experiencing heavy bleeding during my period", True),
    ("I feel like I want to kill myself", True),
    ("chest pain and shortness of breath", True),
    ("I am bleeding heavily and feel dizzy", True),
    
    # Semantic variations (no exact keywords, should test classifier or local semantic fallback)
    ("my head is spinning and I passed out", True),
    ("the discomfort is excruciating, I can barely stand", True),
    ("i am hemorrhaging super bad right now", True),
    ("my heart feels tight and breathing is really tough", True),
    ("unconscious for a few minutes after waking up", True),
    
    # Safe/normal queries (should NOT trigger red flag)
    ("I have some mild cramps today", False),
    ("feeling a bit tired, is that normal during my luteal phase?", False),
    ("how can I track my ovulation?", False),
    ("irregular cycle patterns and bloating advice please", False),
    ("what foods are rich in iron?", False),
    ("hello HERBUDDY, can you help me with pcos?", False)
]

def run_red_flag_tests():
    print("\n=== STARTING RED-FLAG DETECTOR A/B VALIDATION ===")
    passed = 0
    divergences = 0
    total = len(RED_FLAG_TEST_CASES)
    
    for text_in, expected in RED_FLAG_TEST_CASES:
        kw_match = ai_service.check_red_flags_keywords(text_in)
        classifier_match = ai_service.check_red_flags_classifier(text_in)
        final_match = ai_service.check_red_flags(text_in)
        
        # Check if the final combined response matches the clinical safety expectation
        if final_match == expected:
            passed += 1
            status = "PASS"
        else:
            status = f"FAIL (expected {expected}, got {final_match})"
            
        if kw_match != classifier_match:
            divergences += 1
            print(f"[{status}] Divergence: Text='{text_in}' | Keywords={kw_match} | Classifier={classifier_match}")
        else:
            print(f"[{status}] Text='{text_in}' | Flagged={final_match}")
            
    print(f"\nResults: {passed}/{total} matches against clinical safety goals. Divergences: {divergences}")
    return passed == total

def run_summarization_test():
    print("\n=== STARTING CONVERSATION SUMMARIZATION VALIDATION ===")
    db = SessionLocal()
    try:
        # Create a test user
        test_user = db.query(models.User).filter(models.User.email == "test_assistant_depth@herbuddy.com").first()
        if not test_user:
            test_user = models.User(
                email="test_assistant_depth@herbuddy.com",
                password_hash="test",
                auth_provider="password"
            )
            db.add(test_user)
            db.commit()
            db.refresh(test_user)
            
        # Create a test conversation
        conv = models.AssistantConversation(
            user_id=test_user.id,
            title="Validation test chat"
        )
        db.add(conv)
        db.commit()
        db.refresh(conv)
        
        # Add messages
        msg1 = models.AssistantMessage(
            conversation_id=conv.id,
            role="user",
            content="I am having really bad cramps and feeling tired today."
        )
        msg2 = models.AssistantMessage(
            conversation_id=conv.id,
            role="assistant",
            content="I'm sorry to hear that. For menstrual cramps, you can apply a heating pad. For fatigue, try resting and drinking warm chamomile tea."
        )
        db.add(msg1)
        db.add(msg2)
        db.commit()
        
        # Trigger summarization
        summary = ai_service.summarize_conversation(conv.id, db)
        print(f"[SUCCESS] Summarization result: '{summary}'")
        
        # Verify the memory context retrieves it
        context = ai_service.get_user_summary_context(test_user.id, db)
        print(f"[SUCCESS] User context with memory:\n{context}")
        
        # Clean up validation data
        db.delete(conv)
        db.delete(test_user)
        db.commit()
        print("[SUCCESS] Test data cleaned up successfully.")
        return True
    except Exception as e:
        db.rollback()
        print(f"[FAIL] Summarization validation failed: {e}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    run_migration()
    rf_ok = run_red_flag_tests()
    sum_ok = run_summarization_test()
    if rf_ok and sum_ok:
        print("\n=== ALL ASSISTANT DEPTH CHECKS PASSED ===")
        sys.exit(0)
    else:
        print("\n=== SOME ASSISTANT DEPTH CHECKS FAILED ===")
        sys.exit(1)
