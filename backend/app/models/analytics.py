"""
JEE Smart AI Platform - Analytics and Performance Models
Advanced analytics for your educational research platform
"""

from sqlalchemy import Column, String, Integer, Float, Text, JSON, Boolean, DateTime, ForeignKey, Func
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime, timedelta
import uuid
from enum import Enum

from .base import BaseModel


class AnalyticsType(str, Enum):
    """Types of analytics data"""
    LEARNING_PROGRESS = "learning_progress"
    PERFORMANCE_METRICS = "performance_metrics"
    ENGAGEMENT_TRACKING = "engagement_tracking"
    CONTENT_ANALYTICS = "content_analytics"
    SYSTEM_PERFORMANCE = "system_performance"


class TimeGranularity(str, Enum):
    """Time granularity for analytics"""
    MINUTE = "minute"
    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    QUARTER = "quarter"
    YEAR = "year"


class StudentAnalytics(BaseModel):
    """
    Comprehensive student analytics and performance tracking
    Time-series data for learning progress analysis
    """
    __tablename__ = "student_analytics"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    analytics_date = Column(DateTime, nullable=False, index=True)
    time_granularity = Column(String(20), nullable=False, default=TimeGranularity.DAY, index=True)
    
    # Learning Metrics
    questions_attempted = Column(Integer, nullable=False, default=0)
    questions_correct = Column(Integer, nullable=False, default=0)
    accuracy_rate = Column(Float, nullable=True)
    average_response_time = Column(Float, nullable=True)  # Seconds
    
    # Study Time Tracking
    total_study_time_minutes = Column(Integer, nullable=False, default=0)
    active_study_time_minutes = Column(Integer, nullable=False, default=0)
    break_time_minutes = Column(Integer, nullable=False, default=0)
    peak_focus_duration_minutes = Column(Integer, nullable=True)
    
    # Subject-wise Performance
    physics_accuracy = Column(Float, nullable=True)
    chemistry_accuracy = Column(Float, nullable=True)
    mathematics_accuracy = Column(Float, nullable=True)
    biology_accuracy = Column(Float, nullable=True)
    
    physics_time_spent = Column(Integer, nullable=False, default=0)  # Minutes
    chemistry_time_spent = Column(Integer, nullable=False, default=0)
    mathematics_time_spent = Column(Integer, nullable=False, default=0)  
    biology_time_spent = Column(Integer, nullable=False, default=0)
    
    # Concept Mastery Progress
    concepts_learned = Column(Integer, nullable=False, default=0)
    concepts_reviewing = Column(Integer, nullable=False, default=0)
    concepts_struggling = Column(Integer, nullable=False, default=0)
    mastery_velocity = Column(Float, nullable=True)  # Concepts per hour
    
    # BKT Analytics
    avg_knowledge_probability = Column(Float, nullable=True)
    bkt_updates_count = Column(Integer, nullable=False, default=0)
    transfer_learning_events = Column(Integer, nullable=False, default=0)
    recovery_activations = Column(Integer, nullable=False, default=0)
    
    # Spaced Repetition Metrics
    reviews_due = Column(Integer, nullable=False, default=0)
    reviews_completed = Column(Integer, nullable=False, default=0)
    reviews_success_rate = Column(Float, nullable=True)
    avg_retention_interval = Column(Float, nullable=True)  # Days
    
    # Psychological Metrics
    avg_stress_level = Column(Float, nullable=True)
    avg_confidence_level = Column(Float, nullable=True)
    avg_cognitive_load = Column(Float, nullable=True)
    motivation_score = Column(Float, nullable=True)
    
    # Engagement Patterns
    session_count = Column(Integer, nullable=False, default=0)
    avg_session_duration = Column(Float, nullable=True)  # Minutes
    bounce_rate = Column(Float, nullable=True)
    feature_usage_data = Column(JSON, nullable=True)
    
    # Performance Trends
    accuracy_trend = Column(String(20), nullable=True)  # improving, declining, stable
    study_consistency_score = Column(Float, nullable=True)
    learning_efficiency_score = Column(Float, nullable=True)
    
    # Goals and Achievements
    daily_goal_completion = Column(Float, nullable=True)  # 0.0 to 1.0
    weekly_goal_completion = Column(Float, nullable=True)
    monthly_goal_completion = Column(Float, nullable=True)
    streak_days = Column(Integer, nullable=False, default=0)
    
    # Metadata
    data_quality_score = Column(Float, nullable=True, default=1.0)
    calculation_timestamp = Column(DateTime, nullable=False, default=func.now())
    
    def __repr__(self):
        return f"<StudentAnalytics(user_id={self.user_id}, date={self.analytics_date})>"
    
    @property
    def success_rate(self) -> float:
        """Calculate overall success rate"""
        if self.questions_attempted == 0:
            return 0.0
        return (self.questions_correct / self.questions_attempted) * 100
    
    @property
    def time_efficiency(self) -> float:
        """Calculate learning efficiency (questions per minute)"""
        if self.active_study_time_minutes == 0:
            return 0.0
        return self.questions_attempted / self.active_study_time_minutes


class ContentAnalytics(BaseModel):
    """
    Question and content performance analytics
    Tracks how well content performs across students
    """
    __tablename__ = "content_analytics"
    
    question_id = Column(String(50), ForeignKey("questions.questionid"), nullable=False, index=True)
    analytics_date = Column(DateTime, nullable=False, index=True)
    time_granularity = Column(String(20), nullable=False, default=TimeGranularity.DAY)
    
    # Usage Statistics
    total_attempts = Column(Integer, nullable=False, default=0)
    unique_students = Column(Integer, nullable=False, default=0)
    correct_attempts = Column(Integer, nullable=False, default=0)
    success_rate = Column(Float, nullable=True)
    
    # Timing Analytics
    avg_response_time = Column(Float, nullable=True)  # Seconds
    median_response_time = Column(Float, nullable=True)
    response_time_std = Column(Float, nullable=True)
    fast_responses_count = Column(Integer, nullable=False, default=0)  # < 30s
    slow_responses_count = Column(Integer, nullable=False, default=0)  # > 300s
    
    # Difficulty Calibration
    perceived_difficulty = Column(Float, nullable=True)  # Student ratings
    calculated_difficulty = Column(Float, nullable=True)  # Based on performance
    difficulty_variance = Column(Float, nullable=True)
    calibration_accuracy = Column(Float, nullable=True)
    
    # Educational Effectiveness
    learning_impact_score = Column(Float, nullable=True)
    misconception_trigger_rate = Column(Float, nullable=True)
    hint_usage_rate = Column(Float, nullable=True)
    solution_view_rate = Column(Float, nullable=True)
    
    # Student Segmentation Performance
    beginner_success_rate = Column(Float, nullable=True)
    intermediate_success_rate = Column(Float, nullable=True)
    advanced_success_rate = Column(Float, nullable=True)
    
    # Temporal Patterns
    peak_usage_hour = Column(Integer, nullable=True)  # 0-23
    day_of_week_distribution = Column(JSON, nullable=True)
    seasonal_performance_variance = Column(Float, nullable=True)
    
    # Quality Metrics
    abandonment_rate = Column(Float, nullable=True)
    report_count = Column(Integer, nullable=False, default=0)
    quality_score = Column(Float, nullable=True)
    
    # BKT Integration
    avg_mastery_before = Column(Float, nullable=True)
    avg_mastery_after = Column(Float, nullable=True)
    avg_mastery_gain = Column(Float, nullable=True)
    bkt_prediction_accuracy = Column(Float, nullable=True)
    
    def __repr__(self):
        return f"<ContentAnalytics(question_id={self.question_id}, date={self.analytics_date})>"


class SystemPerformanceMetrics(BaseModel):
    """
    System performance and operational metrics
    Infrastructure and application performance tracking
    """
    __tablename__ = "system_performance_metrics"
    
    metric_timestamp = Column(DateTime, nullable=False, index=True)
    metric_category = Column(String(50), nullable=False, index=True)
    metric_name = Column(String(100), nullable=False, index=True)
    
    # Performance Metrics
    response_time_p50 = Column(Float, nullable=True)
    response_time_p95 = Column(Float, nullable=True)
    response_time_p99 = Column(Float, nullable=True)
    throughput_rps = Column(Float, nullable=True)  # Requests per second
    error_rate = Column(Float, nullable=True)
    
    # Database Performance
    avg_query_time = Column(Float, nullable=True)  # Milliseconds
    slow_query_count = Column(Integer, nullable=False, default=0)
    connection_pool_usage = Column(Float, nullable=True)  # Percentage
    active_connections = Column(Integer, nullable=True)
    
    # Cache Performance
    cache_hit_ratio = Column(Float, nullable=True)
    cache_miss_count = Column(Integer, nullable=False, default=0)
    cache_eviction_count = Column(Integer, nullable=False, default=0)
    avg_cache_response_time = Column(Float, nullable=True)
    
    # Resource Utilization
    cpu_usage_percent = Column(Float, nullable=True)
    memory_usage_percent = Column(Float, nullable=True)
    disk_usage_percent = Column(Float, nullable=True)
    network_io_mbps = Column(Float, nullable=True)
    
    # Application Metrics
    concurrent_users = Column(Integer, nullable=True)
    session_count = Column(Integer, nullable=False, default=0)
    api_calls_count = Column(Integer, nullable=False, default=0)
    background_job_queue_size = Column(Integer, nullable=False, default=0)
    
    # BKT Engine Performance
    bkt_calculation_time_avg = Column(Float, nullable=True)  # Milliseconds
    bkt_updates_per_second = Column(Float, nullable=True)
    transfer_learning_calculation_time = Column(Float, nullable=True)
    
    # Educational Algorithm Performance
    question_selection_time = Column(Float, nullable=True)
    spaced_repetition_calculation_time = Column(Float, nullable=True)
    psychological_analysis_time = Column(Float, nullable=True)
    
    # Quality Metrics
    data_consistency_score = Column(Float, nullable=True, default=1.0)
    system_health_score = Column(Float, nullable=True, default=1.0)
    
    # Metadata
    environment = Column(String(20), nullable=False, default="production")
    service_version = Column(String(50), nullable=True)
    
    def __repr__(self):
        return f"<SystemPerformanceMetrics(category={self.metric_category}, name={self.metric_name})>"


class LearningProgressReport(BaseModel):
    """
    Generated learning progress reports for students and educators
    Aggregated analytics with actionable insights
    """
    __tablename__ = "learning_progress_reports"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    report_type = Column(String(50), nullable=False, index=True)  # daily, weekly, monthly, custom
    report_period_start = Column(DateTime, nullable=False)
    report_period_end = Column(DateTime, nullable=False)
    
    # Overall Performance Summary
    total_questions_attempted = Column(Integer, nullable=False, default=0)
    overall_accuracy = Column(Float, nullable=True)
    total_study_time_hours = Column(Float, nullable=False, default=0.0)
    concepts_mastered = Column(Integer, nullable=False, default=0)
    
    # Subject Performance
    subject_performance = Column(JSON, nullable=True)  # {"Physics": {"accuracy": 0.85, "time": 120}}
    weak_topics = Column(ARRAY(String), nullable=True)
    strong_topics = Column(ARRAY(String), nullable=True)
    improvement_areas = Column(ARRAY(String), nullable=True)
    
    # Learning Patterns
    study_consistency_rating = Column(String(20), nullable=True)  # excellent, good, needs_improvement
    peak_performance_time = Column(String(50), nullable=True)  # "Morning (8-10 AM)"
    learning_velocity = Column(Float, nullable=True)  # Concepts per week
    retention_rate = Column(Float, nullable=True)
    
    # BKT Insights
    mastery_distribution = Column(JSON, nullable=True)  # Distribution across mastery levels
    transfer_learning_effectiveness = Column(Float, nullable=True)
    struggling_concepts = Column(ARRAY(String), nullable=True)
    recovery_success_rate = Column(Float, nullable=True)
    
    # Spaced Repetition Analytics
    review_compliance_rate = Column(Float, nullable=True)
    optimal_review_intervals = Column(JSON, nullable=True)
    forgetting_curve_analysis = Column(JSON, nullable=True)
    
    # Psychological Insights
    stress_pattern_analysis = Column(JSON, nullable=True)
    confidence_trend = Column(String(20), nullable=True)  # improving, declining, stable
    motivation_factors = Column(ARRAY(String), nullable=True)
    
    # Recommendations
    study_plan_recommendations = Column(JSON, nullable=True)
    time_management_suggestions = Column(ARRAY(String), nullable=True)
    content_recommendations = Column(ARRAY(String), nullable=True)
    
    # Goals and Targets
    goals_achieved = Column(Integer, nullable=False, default=0)
    goals_pending = Column(Integer, nullable=False, default=0)
    next_milestones = Column(ARRAY(String), nullable=True)
    
    # Report Metadata
    report_generated_at = Column(DateTime, nullable=False, default=func.now())
    report_version = Column(String(10), nullable=False, default="1.0")
    data_freshness = Column(DateTime, nullable=True)  # Latest data timestamp used
    
    def __repr__(self):
        return f"<LearningProgressReport(user_id={self.user_id}, type={self.report_type})>"
    
    @property
    def performance_grade(self) -> str:
        """Calculate overall performance grade"""
        if not self.overall_accuracy:
            return "N/A"
        
        if self.overall_accuracy >= 90:
            return "A+"
        elif self.overall_accuracy >= 80:
            return "A"
        elif self.overall_accuracy >= 70:
            return "B"
        elif self.overall_accuracy >= 60:
            return "C"
        elif self.overall_accuracy >= 50:
            return "D"
        else:
            return "F"


# Create indexes for optimal analytics performance
from sqlalchemy import Index

# Student Analytics indexes
Index("idx_student_analytics_user_date", StudentAnalytics.user_id, StudentAnalytics.analytics_date.desc())
Index("idx_student_analytics_granularity", StudentAnalytics.time_granularity, StudentAnalytics.analytics_date.desc())
Index("idx_student_analytics_performance", StudentAnalytics.accuracy_rate.desc(), StudentAnalytics.total_study_time_minutes.desc())

# Content Analytics indexes  
Index("idx_content_analytics_question_date", ContentAnalytics.question_id, ContentAnalytics.analytics_date.desc())
Index("idx_content_analytics_performance", ContentAnalytics.success_rate.desc(), ContentAnalytics.total_attempts.desc())
Index("idx_content_analytics_difficulty", ContentAnalytics.calculated_difficulty, ContentAnalytics.calibration_accuracy.desc())

# System Performance indexes
Index("idx_system_metrics_category_time", SystemPerformanceMetrics.metric_category, SystemPerformanceMetrics.metric_timestamp.desc())
Index("idx_system_metrics_performance", SystemPerformanceMetrics.response_time_p95, SystemPerformanceMetrics.error_rate)

# Learning Reports indexes
Index("idx_learning_reports_user_type", LearningProgressReport.user_id, LearningProgressReport.report_type)
Index("idx_learning_reports_period", LearningProgressReport.report_period_start, LearningProgressReport.report_period_end)
