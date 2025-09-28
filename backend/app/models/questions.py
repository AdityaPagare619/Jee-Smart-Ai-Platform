"""
JEE Smart AI Platform - Question Models
Based on your validated 60+ column schema
"""

from sqlalchemy import Column, String, Integer, Float, Text, JSON, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from enum import Enum
import uuid

from .base import BaseModel


class DifficultyLevel(str, Enum):
    """Question difficulty levels"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class QuestionType(str, Enum):
    """Question types supported"""
    MULTIPLE_CHOICE = "multiple_choice"
    NUMERICAL = "numerical"
    ASSERTION_REASON = "assertion_reason"
    COMPREHENSION = "comprehension"
    MATRIX_MATCH = "matrix_match"


class Question(BaseModel):
    """
    Main question model with your complete 60+ column schema
    Optimized for JEE/NEET examination system
    """
    __tablename__ = "questions"
    
    # Basic Question Information
    question_text = Column(Text, nullable=False)
    question_type = Column(String(50), nullable=False, default=QuestionType.MULTIPLE_CHOICE)
    subject = Column(String(50), nullable=False, index=True)  # Physics, Chemistry, Mathematics, Biology
    topic = Column(String(100), nullable=False, index=True)
    subtopic = Column(String(100), nullable=True, index=True)
    concept = Column(String(100), nullable=False, index=True)
    
    # Difficulty and Classification
    difficulty_level = Column(String(20), nullable=False, default=DifficultyLevel.INTERMEDIATE, index=True)
    difficulty_score = Column(Float, nullable=True)  # 0.0 to 1.0
    cognitive_level = Column(String(20), nullable=True)  # Remember, Understand, Apply, Analyze, Evaluate, Create
    bloom_taxonomy_level = Column(Integer, nullable=True)  # 1-6
    
    # Answer Options (Multiple Choice)
    option_a = Column(Text, nullable=True)
    option_b = Column(Text, nullable=True)
    option_c = Column(Text, nullable=True)
    option_d = Column(Text, nullable=True)
    option_e = Column(Text, nullable=True)  # For some competitive exams
    
    # Correct Answer Information
    correct_answer = Column(String(10), nullable=False)  # A, B, C, D, E or numerical value
    correct_answer_explanation = Column(Text, nullable=True)
    solution_approach = Column(Text, nullable=True)
    solution_steps = Column(JSON, nullable=True)  # Array of step-by-step solution
    
    # Alternative Solutions
    alternative_solutions = Column(JSON, nullable=True)
    common_mistakes = Column(JSON, nullable=True)
    hints = Column(JSON, nullable=True)
    
    # Numerical Answer Support
    numerical_answer = Column(Float, nullable=True)
    numerical_tolerance = Column(Float, nullable=True)  # For range-based numerical answers
    units = Column(String(20), nullable=True)
    
    # Question Metadata
    estimated_time_seconds = Column(Integer, nullable=True)  # Expected solving time
    marks = Column(Float, nullable=False, default=1.0)
    negative_marks = Column(Float, nullable=True, default=0.0)
    
    # Learning Objectives
    learning_objective = Column(Text, nullable=True)
    prerequisite_concepts = Column(ARRAY(String), nullable=True)
    related_concepts = Column(ARRAY(String), nullable=True)
    
    # Examination Information
    exam_year = Column(Integer, nullable=True)
    exam_name = Column(String(50), nullable=True)  # JEE Main, JEE Advanced, NEET, etc.
    exam_session = Column(String(20), nullable=True)  # January, April, May, etc.
    question_number = Column(Integer, nullable=True)
    paper_code = Column(String(20), nullable=True)
    
    # BKT and Adaptive Learning Parameters
    initial_knowledge_prob = Column(Float, nullable=True, default=0.1)  # P(L0)
    learning_rate = Column(Float, nullable=True, default=0.3)  # P(T)
    guess_probability = Column(Float, nullable=True, default=0.25)  # P(G)
    slip_probability = Column(Float, nullable=True, default=0.1)  # P(S)
    
    # Statistical Information
    total_attempts = Column(Integer, nullable=False, default=0)
    correct_attempts = Column(Integer, nullable=False, default=0)
    success_rate = Column(Float, nullable=True, default=0.0)
    average_time_taken = Column(Float, nullable=True)
    discrimination_index = Column(Float, nullable=True)  # Item Response Theory
    
    # Content Management
    author_id = Column(UUID(as_uuid=True), nullable=True)
    reviewer_id = Column(UUID(as_uuid=True), nullable=True)
    review_status = Column(String(20), nullable=False, default="pending")  # pending, approved, rejected
    review_comments = Column(Text, nullable=True)
    version = Column(Integer, nullable=False, default=1)
    
    # Media and Resources
    image_url = Column(String(500), nullable=True)
    video_url = Column(String(500), nullable=True)
    diagram_data = Column(JSON, nullable=True)  # For interactive diagrams
    external_resources = Column(JSON, nullable=True)  # Additional learning resources
    
    # Search and Indexing
    search_tags = Column(ARRAY(String), nullable=True, index=True)
    keyword_density = Column(JSON, nullable=True)  # For NLP-based search
    semantic_embedding = Column(ARRAY(Float), nullable=True)  # For semantic search
    
    # Adaptive Parameters
    irt_difficulty = Column(Float, nullable=True)  # IRT difficulty parameter
    irt_discrimination = Column(Float, nullable=True)  # IRT discrimination parameter
    irt_guessing = Column(Float, nullable=True)  # IRT guessing parameter
    
    # Quality Metrics
    quality_score = Column(Float, nullable=True)  # Overall question quality
    clarity_score = Column(Float, nullable=True)
    relevance_score = Column(Float, nullable=True)
    engagement_score = Column(Float, nullable=True)
    
    # Spaced Repetition Parameters
    ease_factor = Column(Float, nullable=True, default=2.5)  # SM-2 algorithm
    interval_days = Column(Integer, nullable=True, default=1)
    repetition_count = Column(Integer, nullable=False, default=0)
    
    # Analytics and Performance
    avg_first_attempt_time = Column(Float, nullable=True)
    avg_total_time = Column(Float, nullable=True)
    skip_rate = Column(Float, nullable=True)
    partial_credit_rate = Column(Float, nullable=True)
    
    # Advanced Features
    prerequisites_met_rate = Column(Float, nullable=True)
    concept_mastery_threshold = Column(Float, nullable=True, default=0.8)
    adaptive_weight = Column(Float, nullable=True, default=1.0)
    
    # Question Status and Flags
    is_verified = Column(Boolean, nullable=False, default=False)
    is_featured = Column(Boolean, nullable=False, default=False)
    is_practice_mode = Column(Boolean, nullable=False, default=True)
    is_exam_mode = Column(Boolean, nullable=False, default=True)
    
    # Relationships
    responses = relationship("StudentResponse", back_populates="question", lazy="dynamic")
    metadata_cache = relationship("QuestionMetadata", back_populates="question", uselist=False)
    
    def __repr__(self):
        return f"<Question(id={self.id}, subject={self.subject}, topic={self.topic}, difficulty={self.difficulty_level})>"
    
    @property
    def success_percentage(self) -> float:
        """Calculate success percentage"""
        if self.total_attempts == 0:
            return 0.0
        return (self.correct_attempts / self.total_attempts) * 100
    
    @property
    def is_challenging(self) -> bool:
        """Determine if question is challenging based on success rate"""
        return self.success_rate < 0.4 if self.success_rate is not None else False


class QuestionMetadata(BaseModel):
    """
    Cached metadata for questions to improve query performance
    """
    __tablename__ = "question_metadata_cache"
    
    question_id = Column(UUID(as_uuid=True), ForeignKey("questions.id"), nullable=False, unique=True, index=True)
    
    # Cached Statistics
    total_responses = Column(Integer, nullable=False, default=0)
    correct_responses = Column(Integer, nullable=False, default=0)
    average_response_time = Column(Float, nullable=True)
    last_response_date = Column(DateTime, nullable=True)
    
    # Performance Metrics
    difficulty_estimate = Column(Float, nullable=True)
    discrimination_estimate = Column(Float, nullable=True)
    popularity_score = Column(Float, nullable=True)
    
    # BKT Aggregates
    avg_knowledge_gain = Column(Float, nullable=True)
    mastery_rate = Column(Float, nullable=True)
    retention_rate = Column(Float, nullable=True)
    
    # Cache Metadata
    cache_version = Column(Integer, nullable=False, default=1)
    last_cache_update = Column(DateTime, nullable=True)
    
    # Relationships
    question = relationship("Question", back_populates="metadata_cache")
    
    def needs_update(self, threshold_hours: int = 24) -> bool:
        """Check if cache needs updating"""
        if not self.last_cache_update:
            return True
        
        from datetime import datetime, timedelta
        threshold = datetime.utcnow() - timedelta(hours=threshold_hours)
        return self.last_cache_update < threshold


# Create indexes for performance
from sqlalchemy import Index

# Composite indexes for common queries
Index("idx_questions_subject_topic", Question.subject, Question.topic)
Index("idx_questions_difficulty_concept", Question.difficulty_level, Question.concept)
Index("idx_questions_exam_year", Question.exam_year, Question.exam_name)
Index("idx_questions_active_verified", Question.is_active, Question.is_verified)
Index("idx_questions_bkt_params", Question.initial_knowledge_prob, Question.learning_rate)
