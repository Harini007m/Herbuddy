from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas, auth_utils

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = db.query(models.User).filter(models.User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create new user
    hashed_password = auth_utils.get_password_hash(user_data.password)
    new_user = models.User(
        email=user_data.email,
        password_hash=hashed_password
    )
    db.add(new_user)
    db.flush()  # Populates new_user.id

    # Create default empty profile
    profile = models.HealthProfile(
        user_id=new_user.id,
        known_conditions=[],
        health_goals=[]
    )
    db.add(profile)

    # Create default notification preferences
    prefs = models.NotificationPreference(
        user_id=new_user.id,
        period_reminder=True,
        symptom_log_reminder=True,
        wellness_tips=True,
        insight_ready_alert=True,
        reminder_frequency="daily"
    )
    db.add(prefs)

    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=schemas.Token)
def login(login_data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == login_data.email, models.User.is_active == True).first()
    if not user or not auth_utils.verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = auth_utils.create_access_token(data={"sub": user.id})
    return {"access_token": access_token, "token_type": "bearer", "user_id": user.id}

@router.get("/profile", response_model=schemas.HealthProfileResponse)
def get_profile(current_user: models.User = Depends(auth_utils.get_current_user), db: Session = Depends(get_db)):
    profile = db.query(models.HealthProfile).filter(models.HealthProfile.user_id == current_user.id).first()
    if not profile:
        # Fallback creation if it doesn't exist
        profile = models.HealthProfile(user_id=current_user.id, known_conditions=[], health_goals=[])
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile

@router.put("/profile", response_model=schemas.HealthProfileResponse)
def update_profile(
    profile_data: schemas.HealthProfileCreate,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(models.HealthProfile).filter(models.HealthProfile.user_id == current_user.id).first()
    if not profile:
        profile = models.HealthProfile(user_id=current_user.id)
        db.add(profile)

    if profile_data.age is not None:
        profile.age = profile_data.age
    if profile_data.average_cycle_length is not None:
        profile.average_cycle_length = profile_data.average_cycle_length
    if profile_data.average_period_length is not None:
        profile.average_period_length = profile_data.average_period_length
    if profile_data.known_conditions is not None:
        profile.known_conditions = profile_data.known_conditions
    if profile_data.health_goals is not None:
        profile.health_goals = profile_data.health_goals

    db.commit()
    db.refresh(profile)
    return profile

@router.get("/preferences", response_model=schemas.NotificationPreferenceResponse)
def get_preferences(current_user: models.User = Depends(auth_utils.get_current_user), db: Session = Depends(get_db)):
    prefs = db.query(models.NotificationPreference).filter(models.NotificationPreference.user_id == current_user.id).first()
    if not prefs:
        prefs = models.NotificationPreference(user_id=current_user.id)
        db.add(prefs)
        db.commit()
        db.refresh(prefs)
    return prefs

@router.patch("/preferences", response_model=schemas.NotificationPreferenceResponse)
def update_preferences(
    pref_data: schemas.NotificationPreferenceUpdate,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db)
):
    prefs = db.query(models.NotificationPreference).filter(models.NotificationPreference.user_id == current_user.id).first()
    if not prefs:
        prefs = models.NotificationPreference(user_id=current_user.id)
        db.add(prefs)

    if pref_data.period_reminder is not None:
        prefs.period_reminder = pref_data.period_reminder
    if pref_data.symptom_log_reminder is not None:
        prefs.symptom_log_reminder = pref_data.symptom_log_reminder
    if pref_data.wellness_tips is not None:
        prefs.wellness_tips = pref_data.wellness_tips
    if pref_data.insight_ready_alert is not None:
        prefs.insight_ready_alert = pref_data.insight_ready_alert
    if pref_data.reminder_frequency is not None:
        prefs.reminder_frequency = pref_data.reminder_frequency

    db.commit()
    db.refresh(prefs)
    return prefs

@router.delete("/account", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(current_user: models.User = Depends(auth_utils.get_current_user), db: Session = Depends(get_db)):
    # Cascading delete is handled automatically by models.py foreign keys with ON DELETE CASCADE
    db.delete(current_user)
    db.commit()
    return None
