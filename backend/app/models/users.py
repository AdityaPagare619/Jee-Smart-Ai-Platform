"""
JEE Smart AI Platform - User Models
Authentication and user management models
"""

from sqlalchemy import Column, String, Integer, Float, Text, JSON, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import uuid
from enum import Enum

from .base import BaseModel


class UserRole(str, Enum):
    """User roles in the system"""
    STUDENT = "student"
    TEACHER = "teacher" 
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"


class SubscriptionTier(str, Enum):
    """Subscription tiers"""
    FREE = "free"
    PREMIUM = "premium"
    ENTERPRISE = "enterprise"


class User(BaseModel):
    """
    Main user model with authentication and profile information
    """
    __tablename__ = "users"
    
    # Authentication Information
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=True, index=True)
    password_hash = Column(String(255), nullable=False)
    salt = Column(String(100), nullable=False)
    
    # Profile Information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    full_name = Column(String(200), nullable=True)  # Computed field
    date_of_birth = Column(DateTime, nullable=True)
    phone_number = Column(String(20), nullable=True)
    
    # Role and Permissions
    role = Column(String(20), nullable=False, default=UserRole.STUDENT, index=True)
    is_verified = Column(Boolean, nullable=False, default=False)
    is_premium = Column(Boolean, nullable=False, default=False)
    subscription_tier = Column(String(20), nullable=False, default=SubscriptionTier.FREE)
    
    # Account Status
    is_blocked = Column(Boolean, nullable=False, default=False)
    block_reason = Column(Text, nullable=True)
    last_login = Column(DateTime, nullable=True)
    login_count = Column(Integer, nullable=False, default=0)
    
    # Security
    failed_login_attempts = Column(Integer, nullable=False, default=0)
    account_locked_until = Column(DateTime, nullable=True)
    password_reset_token = Column(String(255), nullable=True)
    password_reset_expires = Column(DateTime, nullable=True)
    email_verification_token = Column(String(255), nullable=True)
    email_verified_at = Column(DateTime, nullable=True)
    
    # Preferences
    timezone = Column(String(50), nullable=True, default="Asia/Kolkata")
    language = Column(String(10), nullable=True, default="en")
    notification_preferences = Column(JSON, nullable=True)
    
    # Relationships
    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")
    responses = relationship("StudentResponse", back_populates="user", lazy="dynamic") 
    bkt_states = relationship("BKTKnowledgeState", back_populates="user", lazy="dynamic")
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"
    
    @property
    def display_name(self) -> str:
        """Get display name for user"""
        if self.full_name:
            return self.full_name
        return f"{self.first_name} {self.last_name}".strip()
    
    @property
    def is_student(self) -> bool:
        """Check if user is a student"""
        return self.role == UserRole.STUDENT
    
    @property
    def is_teacher(self) -> bool:
        """Check if user is a teacher"""
        return self.role == UserRole.TEACHER
    
    @property
    def is_admin(self) -> bool:
        """Check if user is an admin"""
        return self.role in [UserRole.ADMIN, UserRole.SUPER_ADMIN]
    
    @property
    def account_status(self) -> str:
        """Get current account status"""
        if self.is_blocked:
            return "blocked"
        elif not self.is_verified:
            return "unverified"
        elif self.account_locked_until and self.account_locked_until > datetime.utcnow():
            return "locked"
        else:
            return "active"


class UserProfile(BaseModel):
    """
    Extended user profile with educational and performance data
    """
    __tablename__ = "user_profiles"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, unique=True, index=True)
    
    # Educational Information
    target_exam = Column(String(50), nullable=True, index=True)  # JEE Main, JEE Advanced, NEET
    exam_year = Column(Integer, nullable=True, index=True)
    coaching_institute = Column(String(200), nullable=True)
    school_board = Column(String(50), nullable=True)  # CBSE, ICSE, State Board
    current_class = Column(Integer, nullable=True)  # 11th, 12th, Dropper
    
    # Academic Performance
    current_rank = Column(Integer, nullable=True)
    target_rank = Column(Integer, nullable=True)
    overall_percentile = Column(Float, nullable=True)
    math_percentile = Column(Float, nullable=True)
    physics_percentile = Column(Float, nullable=True)
    chemistry_percentile = Column(Float, nullable=True)
    biology_percentile = Column(Float, nullable=True)
    
    # Study Patterns
    daily_study_hours = Column(Float, nullable=True)
    preferred_study_time = Column(String(20), nullable=True)  # Morning, Afternoon, Evening, Night
    weak_subjects = Column(ARRAY(String), nullable=True)
    strong_subjects = Column(ARRAY(String), nullable=True)
    
    # BKT Learning Analytics
    total_questions_attempted = Column(Integer, nullable=False, default=0)
    correct_answers = Column(Integer, nullable=False, default=0)
    accuracy_rate = Column(Float, nullable=True, default=0.0)
    average_time_per_question = Column(Float, nullable=True)
    
    # Concept Mastery Tracking
    mastered_concepts = Column(ARRAY(String), nullable=True)
    learning_concepts = Column(ARRAY(String), nullable=True)
    weak_concepts = Column(ARRAY(String), nullable=True)
    concept_mastery_score = Column(Float, nullable=True, default=0.0)
    
    # Adaptive Learning Parameters
    learning_velocity = Column(Float, nullable=True, default=1.0)  # How fast user learns
    retention_factor = Column(Float, nullable=True, default=0.8)   # How well user retains
    difficulty_preference = Column(Float, nullable=True, default=0.5)  # Preferred difficulty
    
    # Spaced Repetition Profile
    optimal_interval_multiplier = Column(Float, nullable=True, default=2.0)
    retention_threshold = Column(Float, nullable=True, default=0.85)
    review_frequency = Column(Integer, nullable=True, default=3)  # Times per week
    
    # Psychological Factors
    confidence_level = Column(Float, nullable=True, default=0.5)
    stress_level = Column(Float, nullable=True, default=0.3)
    motivation_score = Column(Float, nullable=True, default=0.7)
    focus_duration = Column(Integer, nullable=True, default=30)  # Minutes
    
    # Activity Tracking
    last_active_date = Column(DateTime, nullable=True)
    consecutive_study_days = Column(Integer, nullable=False, default=0)
    total_study_sessions = Column(Integer, nullable=False, default=0)
    average_session_duration = Column(Float, nullable=True)
    
    # Goals and Targets
    monthly_target_questions = Column(Integer, nullable=True, default=1000)
    weekly_study_goal = Column(Float, nullable=True, default=40.0)  # Hours
    target_concepts_per_week = Column(Integer, nullable=True, default=5)
    
    # Performance Metrics
    improvement_rate = Column(Float, nullable=True, default=0.0)  # Week over week
    consistency_score = Column(Float, nullable=True, default=0.0)
    efficiency_score = Column(Float, nullable=True, default=0.0)
    
    # Customization Preferences
    preferred_difficulty_distribution = Column(JSON, nullable=True)  # {"easy": 0.3, "medium": 0.5, "hard": 0.2}
    topic_priorities = Column(JSON, nullable=True)
    study_plan_preferences = Column(JSON, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="profile")
    
    def __repr__(self):
        return f"<UserProfile(user_id={self.user_id}, target_exam={self.target_exam})>"
    
    @property
    def success_rate(self) -> float:
        """Calculate overall success rate"""
        if self.total_questions_attempted == 0:
            return 0.0
        return (self.correct_answers / self.total_questions_attempted) * 100
    
    @property
    def performance_category(self) -> str:
        """Categorize user performance"""
        if self.accuracy_rate >= 0.8:
            return "excellent"
        elif self.accuracy_rate >= 0.6:
            return "good"
        elif self.accuracy_rate >= 0.4:
            return "average"
        else:
            return "needs_improvement"


class UserSession(BaseModel):
    """
    User session tracking for activity monitoring
    """
    __tablename__ = "user_sessions"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    session_token = Column(String(255), nullable=False, unique=True)
    
    # Session Information
    ip_address = Column(String(45), nullable=True)  # IPv6 support
    user_agent = Column(Text, nullable=True)
    device_type = Column(String(50), nullable=True)  # mobile, tablet, desktop
    browser = Column(String(100), nullable=True)
    os = Column(String(100), nullable=True)
    
    # Session Activity
    login_time = Column(DateTime, nullable=False, default=func.now())
    last_activity = Column(DateTime, nullable=False, default=func.now())
    logout_time = Column(DateTime, nullable=True)
    session_duration = Column(Integer, nullable=True)  # Seconds
    
    # Activity Metrics
    questions_attempted = Column(Integer, nullable=False, default=0)
    pages_visited = Column(Integer, nullable=False, default=0)
    actions_performed = Column(Integer, nullable=False, default=0)
    
    # Session Status
    is_active = Column(Boolean, nullable=False, default=True)
    logout_reason = Column(String(50), nullable=True)  # manual, timeout, forced
    
    # Security
    is_suspicious = Column(Boolean, nullable=False, default=False)
    security_flags = Column(JSON, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="sessions")
    
    def __repr__(self):
        return f"<UserSession(id={self.id}, user_id={self.user_id}, active={self.is_active})>"
    
    @property
    def duration_minutes(self) -> float:
        """Get session duration in minutes"""
        if self.session_duration:
            return self.session_duration / 60
        return 0.0
    
    @property
    def is_expired(self) -> bool:
        """Check if session is expired (inactive for more than 24 hours)"""
        if not self.last_activity:
            return True
        
        from datetime import datetime, timedelta
        expiry_time = self.last_activity + timedelta(hours=24)
        return datetime.utcnow() > expiry_time


# Create indexes for performance
from sqlalchemy import Index

# User indexes
Index("idx_users_email_active", User.email, User.is_active)
Index("idx_users_role_verified", User.role, User.is_verified)
Index("idx_users_subscription", User.subscription_tier, User.is_premium)

# Profile indexes  
Index("idx_profiles_exam_year", UserProfile.target_exam, UserProfile.exam_year)
Index("idx_profiles_performance", UserProfile.accuracy_rate, UserProfile.concept_mastery_score)
Index("idx_profiles_activity", UserProfile.last_active_date, UserProfile.consecutive_study_days)

# Session indexes
Index("idx_sessions_user_active", UserSession.user_id, UserSession.is_active)
Index("idx_sessions_activity_time", UserSession.last_activity, UserSession.is_active)
