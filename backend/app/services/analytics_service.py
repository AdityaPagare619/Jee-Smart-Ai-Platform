"""
JEE Smart AI Platform - Analytics Processing Service
Real-time analytics computation and insights generation
"""

import asyncio
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import json
import logging
import numpy as np
from sqlalchemy import text

from app.config import settings
from app.database import get_db_connection
from .cache_manager import CacheManager

logger = logging.getLogger(__name__)


@dataclass
class StudentInsight:
    """Individual student insight"""
    insight_type: str
    title: str
    message: str
    priority: str  # high, medium, low
    action_recommended: str
    data_points: Dict[str, Any]


@dataclass
class PerformanceMetrics:
    """Student performance metrics"""
    overall_accuracy: float
    study_consistency: float
    concept_mastery_rate: float
    improvement_velocity: float
    time_efficiency: float
    retention_rate: float


class AnalyticsService:
    """
    Real-time analytics processing for educational insights
    """
    
    def __init__(self, cache_manager: CacheManager):
        self.cache_manager = cache_manager
        self.logger = logging.getLogger(__name__)
    
    async def generate_student_insights(
        self, 
        student_id: str, 
        days_back: int = 30
    ) -> List[StudentInsight]:
        """Generate personalized insights for a student"""
        
        try:
            # Get student data
            student_data = await self._get_student_analytics_data(student_id, days_back)
            
            insights = []
            
            # Performance insights
            performance_insights = await self._analyze_performance_trends(student_data)
            insights.extend(performance_insights)
            
            # Study pattern insights
            pattern_insights = await self._analyze_study_patterns(student_data)
            insights.extend(pattern_insights)
            
            # Concept mastery insights
            mastery_insights = await self._analyze_concept_mastery(student_data)
            insights.extend(mastery_insights)
            
            # Time management insights
            time_insights = await self._analyze_time_usage(student_data)
            insights.extend(time_insights)
            
            # Sort by priority
            priority_order = {'high': 0, 'medium': 1, 'low': 2}
            insights.sort(key=lambda x: priority_order.get(x.priority, 3))
            
            return insights
            
        except Exception as e:
            self.logger.error(f"Failed to generate insights for student {student_id}: {e}")
            return []
    
    async def _get_student_analytics_data(
        self, 
        student_id: str, 
        days_back: int
    ) -> Dict[str, Any]:
        """Fetch comprehensive student data for analysis"""
        
        start_date = datetime.utcnow() - timedelta(days=days_back)
        
        async with get_db_connection() as conn:
            # Student responses
            responses_query = """
                SELECT sr.*, q.subject, q.topic, q.difficulty_calibrated, q.cognitive_complexity
                FROM student_responses sr
                JOIN questions q ON sr.question_id = q.questionid
                WHERE sr.student_id = $1 AND sr.created_at >= $2
                ORDER BY sr.created_at ASC
            """
            responses = await conn.fetch(responses_query, student_id, start_date)
            
            # BKT states
            bkt_query = """
                SELECT concept, mastery_probability, confidence_level, practice_count,
                       total_responses, correct_responses, struggle_count,
                       last_interaction, created_at, updated_at
                FROM student_concept_mastery_enhanced
                WHERE student_id = $1
            """
            bkt_states = await conn.fetch(bkt_query, student_id)
            
            # Daily analytics
            daily_query = """
                SELECT * FROM student_analytics
                WHERE user_id = $1 AND analytics_date >= $2
                ORDER BY analytics_date ASC
            """
            daily_analytics = await conn.fetch(daily_query, student_id, start_date)
            
            # Study sessions
            sessions_query = """
                SELECT * FROM user_sessions
                WHERE user_id = $1 AND login_time >= $2
                ORDER BY login_time ASC
            """
            sessions = await conn.fetch(sessions_query, student_id, start_date)
            
            return {
                'responses': [dict(r) for r in responses],
                'bkt_states': [dict(b) for b in bkt_states],
                'daily_analytics': [dict(d) for d in daily_analytics],
                'sessions': [dict(s) for s in sessions],
                'student_id': student_id,
                'analysis_period': days_back
            }
    
    async def _analyze_performance_trends(
        self, 
        student_data: Dict[str, Any]
    ) -> List[StudentInsight]:
        """Analyze performance trends and generate insights"""
        
        insights = []
        responses = student_data['responses']
        
        if not responses:
            return insights
        
        # Calculate accuracy trend
        recent_responses = responses[-20:] if len(responses) >= 20 else responses
        older_responses = responses[-40:-20] if len(responses) >= 40 else []
        
        recent_accuracy = sum(r['is_correct'] for r in recent_responses) / len(recent_responses)
        
        if older_responses:
            older_accuracy = sum(r['is_correct'] for r in older_responses) / len(older_responses)
            improvement = recent_accuracy - older_accuracy
            
            if improvement > 0.15:
                insights.append(StudentInsight(
                    insight_type="performance_improvement",
                    title="🎉 Great Progress!",
                    message=f"Your accuracy has improved by {improvement*100:.1f}% recently. Keep up the excellent work!",
                    priority="high",
                    action_recommended="Continue with current study approach",
                    data_points={
                        'recent_accuracy': recent_accuracy,
                        'older_accuracy': older_accuracy,
                        'improvement': improvement
                    }
                ))
            elif improvement < -0.10:
                insights.append(StudentInsight(
                    insight_type="performance_decline",
                    title="📉 Performance Dip Detected",
                    message=f"Your accuracy has decreased by {abs(improvement)*100:.1f}%. Let's identify the cause.",
                    priority="high",
                    action_recommended="Review recent weak topics and adjust study strategy",
                    data_points={
                        'recent_accuracy': recent_accuracy,
                        'older_accuracy': older_accuracy,
                        'decline': abs(improvement)
                    }
                ))
        
        # Subject-wise performance analysis
        subject_performance = {}
        for response in responses:
            subject = response['subject']
            if subject not in subject_performance:
                subject_performance[subject] = {'correct': 0, 'total': 0}
            
            subject_performance[subject]['total'] += 1
            if response['is_correct']:
                subject_performance[subject]['correct'] += 1
        
        # Find weakest subject
        weakest_subject = min(
            subject_performance.keys(),
            key=lambda s: subject_performance[s]['correct'] / subject_performance[s]['total']
            if subject_performance[s]['total'] > 5 else 1.0
        )
        
        weakest_accuracy = (subject_performance[weakest_subject]['correct'] / 
                           subject_performance[weakest_subject]['total'])
        
        if weakest_accuracy < 0.5 and subject_performance[weakest_subject]['total'] > 5:
            insights.append(StudentInsight(
                insight_type="weak_subject",
                title=f"🎯 Focus on {weakest_subject}",
                message=f"Your {weakest_subject} accuracy is {weakest_accuracy*100:.1f}%. This needs attention.",
                priority="high",
                action_recommended=f"Spend extra time on {weakest_subject} fundamentals",
                data_points={
                    'subject': weakest_subject,
                    'accuracy': weakest_accuracy,
                    'attempts': subject_performance[weakest_subject]['total']
                }
            ))
        
        return insights
    
    async def _analyze_study_patterns(
        self, 
        student_data: Dict[str, Any]
    ) -> List[StudentInsight]:
        """Analyze study patterns and generate insights"""
        
        insights = []
        daily_analytics = student_data['daily_analytics']
        
        if not daily_analytics:
            return insights
        
        # Study consistency analysis
        study_days = [d for d in daily_analytics if d['total_study_time_minutes'] > 10]
        total_days = len(daily_analytics)
        consistency = len(study_days) / total_days if total_days > 0 else 0
        
        if consistency < 0.5:
            insights.append(StudentInsight(
                insight_type="consistency_low",
                title="📅 Study Consistency Alert",
                message=f"You've studied on only {consistency*100:.1f}% of days. Consistent daily practice is key!",
                priority="high",
                action_recommended="Set a daily study goal of at least 30 minutes",
                data_points={
                    'consistency_rate': consistency,
                    'study_days': len(study_days),
                    'total_days': total_days
                }
            ))
        elif consistency > 0.8:
            insights.append(StudentInsight(
                insight_type="consistency_excellent",
                title="⭐ Excellent Consistency!",
                message=f"You've maintained {consistency*100:.1f}% study consistency. Outstanding dedication!",
                priority="low",
                action_recommended="Keep maintaining this excellent routine",
                data_points={
                    'consistency_rate': consistency,
                    'study_days': len(study_days),
                    'total_days': total_days
                }
            ))
        
        # Study time patterns
        if study_days:
            avg_study_time = sum(d['total_study_time_minutes'] for d in study_days) / len(study_days)
            
            if avg_study_time < 30:
                insights.append(StudentInsight(
                    insight_type="study_time_low",
                    title="⏰ Increase Study Duration",
                    message=f"Your average study time is {avg_study_time:.1f} minutes. Consider longer sessions.",
                    priority="medium",
                    action_recommended="Aim for 45-60 minutes per study session",
                    data_points={
                        'avg_study_time': avg_study_time,
                        'recommended_time': 60
                    }
                ))
        
        return insights
    
    async def _analyze_concept_mastery(
        self, 
        student_data: Dict[str, Any]
    ) -> List[StudentInsight]:
        """Analyze concept mastery progress"""
        
        insights = []
        bkt_states = student_data['bkt_states']
        
        if not bkt_states:
            return insights
        
        # Mastery distribution analysis
        mastery_levels = {
            'struggling': 0,  # < 0.3
            'learning': 0,    # 0.3 - 0.6
            'developing': 0,  # 0.6 - 0.85
            'mastered': 0     # >= 0.85
        }
        
        for state in bkt_states:
            mastery_prob = state['mastery_probability']
            if mastery_prob < 0.3:
                mastery_levels['struggling'] += 1
            elif mastery_prob < 0.6:
                mastery_levels['learning'] += 1
            elif mastery_prob < 0.85:
                mastery_levels['developing'] += 1
            else:
                mastery_levels['mastered'] += 1
        
        total_concepts = len(bkt_states)
        
        # Struggling concepts alert
        if mastery_levels['struggling'] > total_concepts * 0.3:
            struggling_concepts = [
                state['concept'] for state in bkt_states 
                if state['mastery_probability'] < 0.3
            ][:5]  # Top 5 struggling concepts
            
            insights.append(StudentInsight(
                insight_type="struggling_concepts",
                title="🆘 Concepts Need Attention",
                message=f"You're struggling with {mastery_levels['struggling']} concepts. Let's focus on the basics.",
                priority="high",
                action_recommended="Review fundamental concepts in struggling areas",
                data_points={
                    'struggling_count': mastery_levels['struggling'],
                    'struggling_concepts': struggling_concepts,
                    'total_concepts': total_concepts
                }
            ))
        
        # Mastery progress celebration
        if mastery_levels['mastered'] > total_concepts * 0.5:
            insights.append(StudentInsight(
                insight_type="mastery_achievement",
                title="🏆 Mastery Milestone!",
                message=f"You've mastered {mastery_levels['mastered']} concepts! Excellent progress.",
                priority="low",
                action_recommended="Continue practicing to maintain mastery",
                data_points={
                    'mastered_count': mastery_levels['mastered'],
                    'mastery_percentage': mastery_levels['mastered'] / total_concepts
                }
            ))
        
        return insights
    
    async def _analyze_time_usage(
        self, 
        student_data: Dict[str, Any]
    ) -> List[StudentInsight]:
        """Analyze time usage patterns"""
        
        insights = []
        responses = student_data['responses']
        
        if not responses:
            return insights
        
        # Response time analysis
        response_times = [r['response_time_seconds'] for r in responses if r.get('response_time_seconds')]
        
        if response_times:
            avg_response_time = sum(response_times) / len(response_times)
            
            # Check for extremely slow responses (might indicate distraction)
            slow_responses = [t for t in response_times if t > 300]  # > 5 minutes
            
            if len(slow_responses) > len(response_times) * 0.3:
                insights.append(StudentInsight(
                    insight_type="time_inefficiency",
                    title="⏱️ Time Management Alert",
                    message="Many responses are taking too long. Consider improving focus during study.",
                    priority="medium",
                    action_recommended="Use a timer and take regular breaks to maintain focus",
                    data_points={
                        'avg_response_time': avg_response_time,
                        'slow_response_rate': len(slow_responses) / len(response_times)
                    }
                ))
            
            # Check for very fast responses (might indicate guessing)
            fast_responses = [t for t in response_times if t < 15]  # < 15 seconds
            
            if len(fast_responses) > len(response_times) * 0.4:
                insights.append(StudentInsight(
                    insight_type="hasty_responses",
                    title="🤔 Slow Down and Think",
                    message="You're answering very quickly. Take more time to read and analyze questions.",
                    priority="medium",
                    action_recommended="Read questions carefully and consider all options",
                    data_points={
                        'avg_response_time': avg_response_time,
                        'fast_response_rate': len(fast_responses) / len(response_times)
                    }
                ))
        
        return insights
    
    async def calculate_performance_metrics(
        self, 
        student_id: str, 
        days_back: int = 30
    ) -> PerformanceMetrics:
        """Calculate comprehensive performance metrics"""
        
        try:
            student_data = await self._get_student_analytics_data(student_id, days_back)
            
            responses = student_data['responses']
            bkt_states = student_data['bkt_states']
            daily_analytics = student_data['daily_analytics']
            
            # Overall accuracy
            overall_accuracy = 0.0
            if responses:
                overall_accuracy = sum(r['is_correct'] for r in responses) / len(responses)
            
            # Study consistency
            study_consistency = 0.0
            if daily_analytics:
                study_days = sum(1 for d in daily_analytics if d['total_study_time_minutes'] > 10)
                study_consistency = study_days / len(daily_analytics)
            
            # Concept mastery rate
            concept_mastery_rate = 0.0
            if bkt_states:
                mastered_concepts = sum(1 for s in bkt_states if s['mastery_probability'] >= 0.85)
                concept_mastery_rate = mastered_concepts / len(bkt_states)
            
            # Improvement velocity (accuracy change per week)
            improvement_velocity = 0.0
            if len(responses) >= 20:
                recent_accuracy = sum(r['is_correct'] for r in responses[-10:]) / 10
                older_accuracy = sum(r['is_correct'] for r in responses[-20:-10]) / 10
                improvement_velocity = (recent_accuracy - older_accuracy) * 7  # Per week
            
            # Time efficiency (questions per minute)
            time_efficiency = 0.0
            if daily_analytics:
                total_questions = sum(d['questions_attempted'] for d in daily_analytics)
                total_time = sum(d['active_study_time_minutes'] for d in daily_analytics)
                if total_time > 0:
                    time_efficiency = total_questions / total_time
            
            # Retention rate (concepts maintained above threshold)
            retention_rate = 0.0
            if bkt_states:
                retained_concepts = sum(1 for s in bkt_states 
                                     if s['mastery_probability'] >= 0.6 and s['practice_count'] > 5)
                retention_rate = retained_concepts / len(bkt_states)
            
            return PerformanceMetrics(
                overall_accuracy=overall_accuracy,
                study_consistency=study_consistency,
                concept_mastery_rate=concept_mastery_rate,
                improvement_velocity=improvement_velocity,
                time_efficiency=time_efficiency,
                retention_rate=retention_rate
            )
            
        except Exception as e:
            self.logger.error(f"Failed to calculate metrics for student {student_id}: {e}")
            return PerformanceMetrics(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    
    async def generate_learning_report(
        self, 
        student_id: str, 
        report_type: str = "weekly"
    ) -> Dict[str, Any]:
        """Generate comprehensive learning report"""
        
        days_map = {
            'daily': 1,
            'weekly': 7,
            'monthly': 30,
            'quarterly': 90
        }
        
        days_back = days_map.get(report_type, 7)
        
        try:
            # Get all data
            student_data = await self._get_student_analytics_data(student_id, days_back)
            insights = await self.generate_student_insights(student_id, days_back)
            metrics = await self.calculate_performance_metrics(student_id, days_back)
            
            # Generate subject-wise breakdown
            subject_breakdown = await self._generate_subject_breakdown(student_data)
            
            # Generate concept progression
            concept_progression = await self._generate_concept_progression(student_data)
            
            # Generate recommendations
            recommendations = await self._generate_recommendations(insights, metrics)
            
            report = {
                'student_id': student_id,
                'report_type': report_type,
                'period_days': days_back,
                'generated_at': datetime.utcnow().isoformat(),
                'performance_metrics': asdict(metrics),
                'insights': [asdict(insight) for insight in insights],
                'subject_breakdown': subject_breakdown,
                'concept_progression': concept_progression,
                'recommendations': recommendations,
                'summary': {
                    'total_questions_attempted': len(student_data['responses']),
                    'study_days': len([d for d in student_data['daily_analytics'] 
                                     if d['total_study_time_minutes'] > 10]),
                    'concepts_tracked': len(student_data['bkt_states']),
                    'overall_grade': self._calculate_overall_grade(metrics)
                }
            }
            
            # Cache the report
            cache_key = f"learning_report:{student_id}:{report_type}:{datetime.utcnow().date()}"
            await self.cache_manager.set(
                cache_key, 
                json.dumps(report, default=str), 
                ttl=3600  # 1 hour
            )
            
            return report
            
        except Exception as e:
            self.logger.error(f"Failed to generate learning report: {e}")
            return {'error': 'Failed to generate report'}
    
    async def _generate_subject_breakdown(
        self, 
        student_data: Dict[str, Any]
    ) -> Dict[str, Dict[str, Any]]:
        """Generate subject-wise performance breakdown"""
        
        subject_data = {}
        responses = student_data['responses']
        
        for response in responses:
            subject = response['subject']
            if subject not in subject_data:
                subject_data[subject] = {
                    'total_attempts': 0,
                    'correct_attempts': 0,
                    'avg_difficulty': 0.0,
                    'avg_response_time': 0.0,
                    'topics': set()
                }
            
            subject_data[subject]['total_attempts'] += 1
            if response['is_correct']:
                subject_data[subject]['correct_attempts'] += 1
            
            subject_data[subject]['avg_difficulty'] += response.get('difficulty_calibrated', 0.5)
            subject_data[subject]['avg_response_time'] += response.get('response_time_seconds', 0)
            subject_data[subject]['topics'].add(response.get('topic', 'Unknown'))
        
        # Calculate averages and convert sets to lists
        for subject in subject_data:
            data = subject_data[subject]
            if data['total_attempts'] > 0:
                data['accuracy'] = data['correct_attempts'] / data['total_attempts']
                data['avg_difficulty'] /= data['total_attempts']
                data['avg_response_time'] /= data['total_attempts']
                data['topics'] = list(data['topics'])
        
        return subject_data
    
    async def _generate_concept_progression(
        self, 
        student_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate concept learning progression"""
        
        bkt_states = student_data['bkt_states']
        
        progression = []
        for state in bkt_states:
            progression.append({
                'concept': state['concept'],
                'mastery_probability': state['mastery_probability'],
                'confidence_level': state['confidence_level'],
                'practice_count': state['practice_count'],
                'success_rate': (state['correct_responses'] / state['total_responses'] 
                               if state['total_responses'] > 0 else 0),
                'learning_stage': self._get_learning_stage(state['mastery_probability']),
                'last_interaction': state['last_interaction']
            })
        
        # Sort by mastery probability (lowest first - needs attention)
        progression.sort(key=lambda x: x['mastery_probability'])
        
        return progression
    
    def _get_learning_stage(self, mastery_prob: float) -> str:
        """Determine learning stage based on mastery probability"""
        if mastery_prob < 0.3:
            return "struggling"
        elif mastery_prob < 0.6:
            return "learning"
        elif mastery_prob < 0.85:
            return "developing"
        else:
            return "mastered"
    
    async def _generate_recommendations(
        self, 
        insights: List[StudentInsight],
        metrics: PerformanceMetrics
    ) -> List[str]:
        """Generate actionable recommendations"""
        
        recommendations = []
        
        # High priority insights become recommendations
        for insight in insights:
            if insight.priority == "high":
                recommendations.append(insight.action_recommended)
        
        # Add metric-based recommendations
        if metrics.study_consistency < 0.5:
            recommendations.append("Establish a consistent daily study routine")
        
        if metrics.concept_mastery_rate < 0.3:
            recommendations.append("Focus on mastering fundamental concepts")
        
        if metrics.time_efficiency < 0.5:
            recommendations.append("Work on improving problem-solving speed")
        
        if metrics.retention_rate < 0.6:
            recommendations.append("Implement regular review sessions")
        
        return list(set(recommendations))  # Remove duplicates
    
    def _calculate_overall_grade(self, metrics: PerformanceMetrics) -> str:
        """Calculate overall performance grade"""
        
        # Weighted score calculation
        score = (
            metrics.overall_accuracy * 0.3 +
            metrics.concept_mastery_rate * 0.25 +
            metrics.study_consistency * 0.2 +
            metrics.retention_rate * 0.15 +
            min(1.0, metrics.time_efficiency) * 0.1
        )
        
        if score >= 0.9:
            return "A+"
        elif score >= 0.8:
            return "A"
        elif score >= 0.7:
            return "B"
        elif score >= 0.6:
            return "C"
        elif score >= 0.5:
            return "D"
        else:
            return "F"
