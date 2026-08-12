import uuid
from sqlalchemy import (
    Column,
    String,
    Integer,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    Text,
    JSON,
    Table
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

def generate_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    auth_provider = Column(String(50), nullable=False, default="password")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)

    # Relationships
    profile = relationship("HealthProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    cycle_logs = relationship("CycleLog", back_populates="user", cascade="all, delete-orphan")
    symptom_logs = relationship("SymptomLog", back_populates="user", cascade="all, delete-orphan")
    risk_assessments = relationship("RiskAssessment", back_populates="user", cascade="all, delete-orphan")
    conversations = relationship("AssistantConversation", back_populates="user", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="user", cascade="all, delete-orphan")
    notification_preferences = relationship("NotificationPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")
    lab_results = relationship("LabResult", back_populates="user", cascade="all, delete-orphan")
    medication_logs = relationship("MedicationLog", back_populates="user", cascade="all, delete-orphan")
    pattern_insights = relationship("PatternInsight", back_populates="user", cascade="all, delete-orphan")

class HealthProfile(Base):
    __tablename__ = "health_profiles"

    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    age = Column(Integer, nullable=True)
    average_cycle_length = Column(Integer, nullable=True)  # Days
    average_period_length = Column(Integer, nullable=True) # Days
    known_conditions = Column(JSON, nullable=True)         # List of strings e.g. ["pcos"]
    health_goals = Column(JSON, nullable=True)             # List of strings
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    user = relationship("User", back_populates="profile")

class CycleLog(Base):
    __tablename__ = "cycle_logs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    flow_intensity = Column(String(50), nullable=True) # "light" | "medium" | "heavy" | "spotting"
    notes = Column(Text, nullable=True)
    source = Column(String(50), nullable=False, default="manual") # "manual" | "predicted"
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    soft_deleted_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="cycle_logs")

class SymptomType(Base):
    __tablename__ = "symptom_types"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category = Column(String(100), nullable=False) # 'physical' | 'mood' | 'skin' | 'sleep' | 'digestion'
    label = Column(String(100), nullable=False)    # 'Cramps', 'Fatigue', etc.
    is_red_flag = Column(Boolean, nullable=False, default=False)

class SymptomLog(Base):
    __tablename__ = "symptom_logs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    symptom_type_id = Column(Integer, ForeignKey("symptom_types.id"), nullable=False)
    log_date = Column(Date, nullable=False)
    severity = Column(Integer, nullable=False) # 1 (mild) to 3 (severe)
    cycle_phase = Column(String(50), nullable=True) # 'menstrual' | 'follicular' | 'ovulatory' | 'luteal'
    cycle_day = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    soft_deleted_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="symptom_logs")
    symptom_type = relationship("SymptomType")

class RiskAssessment(Base):
    __tablename__ = "risk_assessments"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    condition_type = Column(String(100), nullable=False) # 'pcos' | 'anemia' | 'hormonal_imbalance'
    risk_band = Column(String(50), nullable=False)      # 'low' | 'moderate' | 'elevated' | 'insufficient_data'
    score_raw = Column(Numeric(5, 2), nullable=True)
    contributing_factors = Column(JSON, nullable=False, default=list) # List of dicts [{"factor": "...", "weight": 0.3}]
    ruleset_version = Column(String(50), nullable=False)
    generated_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="risk_assessments")

class AssistantConversation(Base):
    __tablename__ = "assistant_conversations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=True)
    summary = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    archived_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="conversations")
    messages = relationship("AssistantMessage", back_populates="conversation", cascade="all, delete-orphan")

class AssistantMessage(Base):
    __tablename__ = "assistant_messages"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    conversation_id = Column(String(36), ForeignKey("assistant_conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(50), nullable=False) # 'user' | 'assistant' | 'system_redflag'
    content = Column(Text, nullable=False)
    triggered_redflag = Column(Boolean, nullable=False, default=False)
    model_version = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    conversation = relationship("AssistantConversation", back_populates="messages")

class Report(Base):
    __tablename__ = "reports"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    file_url = Column(String(512), nullable=False)
    share_token = Column(String(255), unique=True, nullable=True)
    share_expires_at = Column(DateTime(timezone=True), nullable=True)
    report_variant = Column(String(50), nullable=False, default="patient") # 'patient' | 'clinical'
    generated_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="reports")

class NotificationPreference(Base):
    __tablename__ = "notification_preferences"

    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    period_reminder = Column(Boolean, nullable=False, default=True)
    symptom_log_reminder = Column(Boolean, nullable=False, default=True)
    wellness_tips = Column(Boolean, nullable=False, default=True)
    insight_ready_alert = Column(Boolean, nullable=False, default=True)
    reminder_frequency = Column(String(50), nullable=False, default="daily") # 'daily' | 'every_other_day' | 'off'
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    user = relationship("User", back_populates="notification_preferences")

class LabResult(Base):
    __tablename__ = "lab_results"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    test_type = Column(String(100), nullable=False) # e.g. 'ferritin' | 'tsh'
    value = Column(Numeric(10, 3), nullable=False)
    unit = Column(String(50), nullable=False)
    reference_range = Column(String(100), nullable=True)
    test_date = Column(Date, nullable=False)
    source = Column(String(50), nullable=False, default="manual")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="lab_results")

class MedicationLog(Base):
    __tablename__ = "medication_logs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    dosage = Column(String(100), nullable=True)
    frequency = Column(String(100), nullable=True) # 'daily' | 'as_needed'
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="medication_logs")

class PatternInsight(Base):
    __tablename__ = "pattern_insights"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    pattern_type = Column(String(100), nullable=False) # 'symptom_timing_correlation'
    description = Column(Text, nullable=False)
    confidence = Column(Numeric(4, 3), nullable=True)
    supporting_data = Column(JSON, nullable=False, default=list)
    generated_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="pattern_insights")
