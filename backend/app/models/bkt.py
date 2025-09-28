"""
JEE Smart AI Platform - BKT (Bayesian Knowledge Tracing) Models
Advanced models for your validated BKT engine with 80%+ accuracy
"""

from sqlalchemy import Column, String, Integer, Float, Text, JSON, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import uuid
from enum import Enum

from .base import BaseModel


class BKTParameters(BaseModel):
    """
    BKT parameters for each concept/skill
    Based on your validated research and implementation
    """
    __tablename__ = "bkt_parameters"
    
    # Concept Identification
    concept = Column(String(100), nullable=False, index=True)
    subject = Column(String(50), nullable=False, index=True)
    topic = Column(String(100), nullable=True, index=True)
    difficulty_level = Column(String(20), nullable=False, index=True)
    
    # Core BKT Parameters (Your validated values)
    initial_knowledge_prob = Column(Float, nullable=False, default=0.1)  # P(L0) - Prior knowledge
    learning_rate = Column(Float, nullable=False, default=0.3)           # P(T) - Learning rate
    guess_probability = Column(Float, nullable=False, default=0.25)      # P(G) - Guessing probability
    slip_probability = Column(Float, nullable=False, default=0.1)        # P(S) - Slip probability
    
    # Enhanced Parameters for Improved Accuracy
    forget_rate = Column(Float, nullable=False, default=0.05)            # P(F) - Forgetting rate
    context_factor = Column(Float, nullable=False, default=1.0)          # Context adjustment
    time_decay_factor = Column(Float, nullable=False, default=0.95)      # Time-based decay
    
    # Statistical Information
    total_observations = Column(Integer, nullable=False, default=0)
    correct_observations = Column(Integer, nullable=False, default=0)
    parameter_confidence = Column(Float, nullable=True, default=0.5)     # Confidence in parameters
    
    # Calibration Data
    last_calibrated = Column(DateTime, nullable=True)
    calibration_sample_size = Column(Integer, nullable=True, default=0)
    calibration_accuracy = Column(Float, nullable=True)
    
    # Metadata
    parameter_version = Column(Integer, nullable=False, default=1)
    calibration_method = Column(String(50), nullable=True, default="EM")  # Expectation-Maximization
    notes = Column(Text, nullable=True)
    
    def __repr__(self):
        return f"<BKTParameters(concept={self.concept}, subject={self.subject})>"
    
    @property
    def mastery_threshold(self) -> float:
        """Dynamic mastery threshold based on parameters"""
        base_threshold = 0.85
        # Adjust based on slip and guess probabilities
        adjustment = (self.slip_probability - self.guess_probability) * 0.1
        return max(0.7, min(0.95, base_threshold + adjustment))
    
    @property
    def parameter_stability(self) -> str:
        """Assess parameter stability"""
        if self.total_observations < 50:
            return "insufficient_data"
        elif self.parameter_confidence > 0.8:
            return "stable"
        elif self.parameter_confidence > 0.6:
            return "moderate"
        else:
            return "unstable"


class BKTKnowledgeState(BaseModel):
    """
    Individual student's knowledge state for each concept
    Tracks learning progress using BKT
    """
    __tablename__ = "bkt_knowledge_states"
    
    # Student and Concept Identification
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    concept = Column(String(100), nullable=False, index=True)
    subject = Column(String(50), nullable=False, index=True)
    
    # Current Knowledge State
    knowledge_probability = Column(Float, nullable=False, default=0.1)    # P(L) - Current knowledge probability
    mastery_achieved = Column(Boolean, nullable=False, default=False)
    mastery_date = Column(DateTime, nullable=True)
    
    # Learning Progress
    total_attempts = Column(Integer, nullable=False, default=0)
    correct_attempts = Column(Integer, nullable=False, default=0)
    consecutive_correct = Column(Integer, nullable=False, default=0)
    consecutive_incorrect = Column(Integer, nullable=False, default=0)
    
    # Time-based Factors
    first_attempt_date = Column(DateTime, nullable=True)
    last_attempt_date = Column(DateTime, nullable=True)
    total_study_time = Column(Integer, nullable=False, default=0)         # Seconds
    average_response_time = Column(Float, nullable=True)                   # Seconds
    
    # Adaptive Parameters
    personalized_learning_rate = Column(Float, nullable=True)
    personalized_guess_prob = Column(Float, nullable=True)
    personalized_slip_prob = Column(Float, nullable=True)
    confidence_level = Column(Float, nullable=False, default=0.5)
    
    # Learning Patterns
    learning_velocity = Column(Float, nullable=True, default=1.0)         # How fast student learns this concept
    retention_strength = Column(Float, nullable=True, default=0.8)        # How well student retains
    difficulty_adjustment = Column(Float, nullable=False, default=0.0)    # Difficulty adjustment for this student
    
    # Performance Metrics
    accuracy_trend = Column(ARRAY(Float), nullable=True)                  # Recent accuracy history
    knowledge_trend = Column(ARRAY(Float), nullable=True)                 # Knowledge probability history
    performance_stability = Column(Float, nullable=True, default=0.5)
    
    # Spaced Repetition Integration
    next_review_date = Column(DateTime, nullable=True)
    review_interval = Column(Integer, nullable=True, default=1)           # Days
    ease_factor = Column(Float, nullable=False, default=2.5)              # SM-2 ease factor
    
    # Metadata
    last_updated = Column(DateTime, nullable=False, default=func.now())
    update_count = Column(Integer, nullable=False, default=0)
    
    # Relationships
    user = relationship("User", back_populates="bkt_states")
    update_logs = relationship("BKTUpdateLog", back_populates="knowledge_state", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<BKTKnowledgeState(user_id={self.user_id}, concept={self.concept}, knowledge={self.knowledge_probability:.3f})>"
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate"""
        if self.total_attempts == 0:
            return 0.0
        return self.correct_attempts / self.total_attempts
    
    @property
    def is_mastered(self) -> bool:
        """Check if concept is mastered"""
        return self.mastery_achieved and self.knowledge_probability >= 0.85
    
    @property
    def learning_stage(self) -> str:
        """Determine current learning stage"""
        if self.knowledge_probability < 0.3:
            return "novice"
        elif self.knowledge_probability < 0.6:
            return "learning"
        elif self.knowledge_probability < 0.85:
            return "developing"
        else:
            return "mastered"
    
    @property
    def needs_review(self) -> bool:
        """Check if concept needs review"""
        if not self.next_review_date:
            return False
        return datetime.utcnow() >= self.next_review_date


class BKTUpdateLog(BaseModel):
    """
    Log of BKT updates for tracking and analysis
    Essential for monitoring your BKT engine performance
    """
    __tablename__ = "bkt_update_logs"
    
    # Reference Information
    knowledge_state_id = Column(UUID(as_uuid=True), ForeignKey("bkt_knowledge_states.id"), nullable=False, index=True)
    question_id = Column(UUID(as_uuid=True), ForeignKey("questions.id"), nullable=True, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    # Before Update State
    knowledge_before = Column(Float, nullable=False)
    mastery_before = Column(Boolean, nullable=False)
    
    # Update Information
    student_response = Column(Boolean, nullable=False)                    # Correct/Incorrect
    response_time = Column(Float, nullable=True)                          # Seconds
    question_difficulty = Column(Float, nullable=True)
    
    # After Update State
    knowledge_after = Column(Float, nullable=False)
    mastery_after = Column(Boolean, nullable=False)
    knowledge_change = Column(Float, nullable=False)                      # After - Before
    
    # BKT Parameters Used
    params_used = Column(JSON, nullable=True)                            # Parameters at time of update
    learning_rate_used = Column(Float, nullable=True)
    guess_prob_used = Column(Float, nullable=True)
    slip_prob_used = Column(Float, nullable=True)
    
    # Update Metadata
    update_method = Column(String(50), nullable=False, default="standard") # standard, personalized, adaptive
    confidence_score = Column(Float, nullable=True)
    update_quality = Column(Float, nullable=True)                         # Quality of the update
    
    # Context Information
    session_id = Column(String(255), nullable=True)
    study_context = Column(String(50), nullable=True)                     # practice, test, review
    time_since_last_attempt = Column(Integer, nullable=True)              # Minutes
    
    # Validation
    is_validated = Column(Boolean, nullable=False, default=False)
    validation_score = Column(Float, nullable=True)
    
    # Relationships
    knowledge_state = relationship("BKTKnowledgeState", back_populates="update_logs")
    
    def __repr__(self):
        return f"<BKTUpdateLog(id={self.id}, knowledge_change={self.knowledge_change:.3f})>"
    
    @property
    def knowledge_gain(self) -> float:
        """Get knowledge gain (positive values only)"""
        return max(0, self.knowledge_change)
    
    @property
    def knowledge_loss(self) -> float:
        """Get knowledge loss (positive values for loss)"""
        return max(0, -self.knowledge_change)
    
    @property
    def update_effectiveness(self) -> str:
        """Assess update effectiveness"""
        if abs(self.knowledge_change) < 0.01:
            return "minimal"
        elif self.knowledge_change > 0.1:
            return "significant_gain"
        elif self.knowledge_change < -0.1:
            return "significant_loss"
        else:
            return "moderate"


# Create indexes for performance optimization
from sqlalchemy import Index

# BKT Parameters indexes
Index("idx_bkt_params_concept_subject", BKTParameters.concept, BKTParameters.subject)
Index("idx_bkt_params_difficulty", BKTParameters.difficulty_level, BKTParameters.concept)
Index("idx_bkt_params_calibration", BKTParameters.last_calibrated, BKTParameters.calibration_accuracy)

# Knowledge State indexes
Index("idx_bkt_state_user_concept", BKTKnowledgeState.user_id, BKTKnowledgeState.concept)
Index("idx_bkt_state_mastery", BKTKnowledgeState.mastery_achieved, BKTKnowledgeState.knowledge_probability)
Index("idx_bkt_state_review", BKTKnowledgeState.next_review_date, BKTKnowledgeState.user_id)
Index("idx_bkt_state_subject_knowledge", BKTKnowledgeState.subject, BKTKnowledgeState.knowledge_probability)

# Update Log indexes
Index("idx_bkt_log_user_time", BKTUpdateLog.user_id, BKTUpdateLog.created_at)
Index("idx_bkt_log_knowledge_change", BKTUpdateLog.knowledge_change, BKTUpdateLog.created_at)
Index("idx_bkt_log_response", BKTUpdateLog.student_response, BKTUpdateLog.knowledge_change)
