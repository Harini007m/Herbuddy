from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from .. import models, schemas, auth_utils
from ..services import ai_service

router = APIRouter(prefix="/assistant", tags=["assistant"])

@router.get("/conversations", response_model=List[schemas.AssistantConversationResponse])
def get_conversations(
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(models.AssistantConversation).filter(
        models.AssistantConversation.user_id == current_user.id
    ).order_by(models.AssistantConversation.created_at.desc()).all()

@router.post("/conversations", response_model=schemas.AssistantConversationResponse)
def create_conversation(
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    new_conv = models.AssistantConversation(
        user_id=current_user.id,
        title="New Chat Session"
    )
    db.add(new_conv)
    db.commit()
    db.refresh(new_conv)
    return new_conv

@router.get("/conversations/{conversation_id}/messages", response_model=List[schemas.AssistantMessageResponse])
def get_messages(
    conversation_id: str,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    # Ensure conversation belongs to user
    conv = db.query(models.AssistantConversation).filter(
        models.AssistantConversation.id == conversation_id,
        models.AssistantConversation.user_id == current_user.id
    ).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return db.query(models.AssistantMessage).filter(
        models.AssistantMessage.conversation_id == conversation_id
    ).order_by(models.AssistantMessage.created_at.asc()).all()

@router.get("/memory", response_model=schemas.AssistantMemoryResponse)
def get_assistant_memory(
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    past_conversations = db.query(models.AssistantConversation).filter(
        models.AssistantConversation.user_id == current_user.id,
        models.AssistantConversation.summary != None
    ).order_by(models.AssistantConversation.created_at.desc()).limit(2).all()
    
    if past_conversations:
        topics = []
        for conv in past_conversations:
            # strip "discussed" if it exists to look natural in a sentence
            topic = conv.summary.replace("Discussed ", "").strip()
            if topic:
                topics.append(topic)
        
        if topics:
            combined_topics = " and ".join(set(topics))
            recalled = f"I remember you mentioned having {combined_topics} recently. Let me know how I can support you today!"
            return schemas.AssistantMemoryResponse(has_memory=True, recalled_memory=recalled)
            
    return schemas.AssistantMemoryResponse(has_memory=False)

@router.post("/conversations/{conversation_id}/messages", response_model=schemas.AssistantMessageResponse)
def post_message(
    conversation_id: str,
    msg_data: schemas.AssistantMessageCreate,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    # Verify conversation ownership
    conv = db.query(models.AssistantConversation).filter(
        models.AssistantConversation.id == conversation_id,
        models.AssistantConversation.user_id == current_user.id
    ).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # 1. Save user's message
    user_msg = models.AssistantMessage(
        conversation_id=conversation_id,
        role="user",
        content=msg_data.content
    )
    db.add(user_msg)
    
    # Auto-update conversation title on first message
    if conv.title == "New Chat Session":
        conv.title = msg_data.content[:40] + ("..." if len(msg_data.content) > 40 else "")

    # 2. Generate AI response (passing conversation_id to enable past memory loading)
    ai_content, is_redflag = ai_service.generate_assistant_response(msg_data.content, current_user.id, db, conversation_id=conversation_id)

    # 3. Save AI message
    ai_msg = models.AssistantMessage(
        conversation_id=conversation_id,
        role="assistant" if not is_redflag else "system_redflag",
        content=ai_content,
        triggered_redflag=is_redflag,
        model_version=ai_service.MODEL_VERSION
    )
    db.add(ai_msg)
    db.commit()
    db.refresh(ai_msg)

    # 4. Trigger summarization for this conversation in the background to refresh memory
    try:
        ai_service.summarize_conversation(conversation_id, db)
    except Exception:
        pass # fail silently if summarization has any issue

    return ai_msg

@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    conversation_id: str,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    conv = db.query(models.AssistantConversation).filter(
        models.AssistantConversation.id == conversation_id,
        models.AssistantConversation.user_id == current_user.id
    ).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    db.delete(conv)
    db.commit()
    return None
