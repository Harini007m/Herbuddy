from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import date, datetime

# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: str

class TokenData(BaseModel):
    user_id: Optional[str] = None

# User Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True

# Health Profile Schemas
class HealthProfileCreate(BaseModel):
    age: Optional[int] = Field(None, ge=1, le=120)
    average_cycle_length: Optional[int] = Field(None, ge=10, le=100)
    average_period_length: Optional[int] = Field(None, ge=1, le=20)
    known_conditions: Optional[List[str]] = []
    health_goals: Optional[List[str]] = []

class HealthProfileResponse(BaseModel):
    user_id: str
    age: Optional[int] = None
    average_cycle_length: Optional[int] = None
    average_period_length: Optional[int] = None
    known_conditions: Optional[List[str]] = []
    health_goals: Optional[List[str]] = []
    updated_at: datetime

    class Config:
        from_attributes = True

# Cycle Log Schemas
class CycleLogCreate(BaseModel):
    start_date: date
    end_date: Optional[date] = None
    flow_intensity: Optional[str] = None # 'light' | 'medium' | 'heavy' | 'spotting'
    notes: Optional[str] = None

class CycleLogResponse(BaseModel):
    id: str
    user_id: str
    start_date: date
    end_date: Optional[date] = None
    flow_intensity: Optional[str] = None
    notes: Optional[str] = None
    source: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Symptom Type Schemas
class SymptomTypeResponse(BaseModel):
    id: int
    category: str
    label: str
    is_red_flag: bool

    class Config:
        from_attributes = True

# Symptom Log Schemas
class SymptomLogCreate(BaseModel):
    symptom_type_id: int
    log_date: date
    severity: int = Field(..., ge=1, le=3)
    notes: Optional[str] = None

class SymptomLogResponse(BaseModel):
    id: str
    user_id: str
    symptom_type_id: int
    symptom_label: Optional[str] = None
    category: Optional[str] = None
    log_date: date
    severity: int
    cycle_phase: Optional[str] = None
    cycle_day: Optional[int] = None
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Risk Assessment Schemas
class RiskAssessmentResponse(BaseModel):
    id: str
    user_id: str
    condition_type: str
    risk_band: str
    contributing_factors: List[Dict[str, Any]]
    ruleset_version: str
    generated_at: datetime

    class Config:
        from_attributes = True

# AI Assistant Schemas
class AssistantMessageCreate(BaseModel):
    content: str

class AssistantMessageResponse(BaseModel):
    id: str
    role: str
    content: str
    triggered_redflag: bool
    created_at: datetime

    class Config:
        from_attributes = True

class AssistantConversationResponse(BaseModel):
    id: str
    user_id: str
    title: Optional[str] = None
    summary: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class AssistantMemoryResponse(BaseModel):
    has_memory: bool
    recalled_memory: Optional[str] = None


# Report Schemas
class ReportResponse(BaseModel):
    id: str
    user_id: str
    period_start: date
    period_end: date
    file_url: str
    report_variant: str = "patient"
    share_token: Optional[str] = None
    share_expires_at: Optional[datetime] = None
    generated_at: datetime

    class Config:
        from_attributes = True

# Notification Preference Schemas
class NotificationPreferenceUpdate(BaseModel):
    period_reminder: Optional[bool] = None
    symptom_log_reminder: Optional[bool] = None
    wellness_tips: Optional[bool] = None
    insight_ready_alert: Optional[bool] = None
    reminder_frequency: Optional[str] = None

class NotificationPreferenceResponse(BaseModel):
    user_id: str
    period_reminder: bool
    symptom_log_reminder: bool
    wellness_tips: bool
    insight_ready_alert: bool
    reminder_frequency: str
    updated_at: datetime

    class Config:
        from_attributes = True
