"""
JEE Smart AI Platform - Question Selection Service
Advanced question selection with BKT integration and adaptive algorithms
"""

import asyncio
import random
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
import json
import logging
import numpy as np
from sqlalchemy import text

from app.config import settings
from app.database import get_db_connection
from .cache_manager import CacheManager
from .bkt_engine import ProductionBKTEngine

logger = logging.getLogger(__name__)


@dataclass
class QuestionSelection:
    """Question selection result"""
    question_id: str
    question_data: Dict[str, Any]
    selection_reason: str
    difficulty_score: float
    mastery_alignment: float
    urgency_score: float
    transfer_potential: float


@dataclass
class SelectionContext:
    """Context for question selection"""
    student_id: str
    subject: Optional[str] = None
    topic: Optional[str] = None
    difficulty_preference: Optional[float] = None
    time_limit_minutes: Optional[int] = None
    exam_mode: bool = False
    weak_concepts_focus: bool = False
    spaced_repetition_mode: bool = False


class QuestionSelectionService:
    """
    Advanced question selection service using your BKT engine
    and educational research principles
    """
    
    def __init__(self, cache_manager: CacheManager, bkt_engine: ProductionBKTEngine):
        self.cache_manager = cache_manager
        self.bkt_engine = bkt_engine
        self.logger = logging.getLogger(__name__)
        
        # Selection algorithm weights
        self.weights = {
            'mastery_alignment': 0.35,    # How well question matches student mastery
            'difficulty_progression': 0.25,  # Progressive difficulty increase
            'urgency': 0.20,             # How urgent is learning this concept
            'transfer_learning': 0.15,    # Transfer learning potential
            'spaced_repetition': 0.05     # Spaced repetition scheduling
        }
    
    async def select_questions(
        self, 
        context: SelectionContext, 
        count: int = 1,
        exclude_ids: List[str] = None
    ) -> List[QuestionSelection]:
        """
        Select optimal questions for a student based on BKT and learning science
        """
        exclude_ids = exclude_ids or []
        
        try:
            # Get student mastery states
            mastery_states = await self.bkt_engine.get_student_concepts_mastery(
                context.student_id
            )
            
            # Get candidate questions
            candidates = await self._get_candidate_questions(context, exclude_ids)
            
            if not candidates:
                return []
            
            # Score each candidate question
            scored_questions = []
            for question in candidates:
                score_data = await self._score_question(
                    question, context, mastery_states
                )
                if score_data:
                    scored_questions.append(score_data)
            
            # Select top questions using multiple algorithms
            selected = await self._apply_selection_algorithm(
                scored_questions, count, context
            )
            
            # Log selection for analytics
            await self._log_question_selection(context.student_id, selected)
            
            return selected
            
        except Exception as e:
            self.logger.error(f"Question selection failed: {e}")
            # Fallback to random selection
            return await self._fallback_selection(context, count, exclude_ids)
    
    async def _get_candidate_questions(
        self, 
        context: SelectionContext, 
        exclude_ids: List[str]
    ) -> List[Dict[str, Any]]:
        """Get candidate questions based on context filters"""
        
        query_conditions = ["q.is_active = true"]
        query_params = []
        param_counter = 1
        
        # Subject filter
        if context.subject:
            query_conditions.append(f"q.subject = ${param_counter}")
            query_params.append(context.subject)
            param_counter += 1
        
        # Topic filter
        if context.topic:
            query_conditions.append(f"q.topic = ${param_counter}")
            query_params.append(context.topic)
            param_counter += 1
        
        # Difficulty filter (±0.3 range)
        if context.difficulty_preference is not None:
            min_diff = max(0.0, context.difficulty_preference - 0.3)
            max_diff = min(1.0, context.difficulty_preference + 0.3)
            query_conditions.append(f"q.difficulty_calibrated BETWEEN ${param_counter} AND ${param_counter + 1}")
            query_params.extend([min_diff, max_diff])
            param_counter += 2
        
        # Exclude specific questions
        if exclude_ids:
            placeholders = ",".join([f"${param_counter + i}" for i in range(len(exclude_ids))])
            query_conditions.append(f"q.questionid NOT IN ({placeholders})")
            query_params.extend(exclude_ids)
            param_counter += len(exclude_ids)
        
        # Time limit filter
        if context.time_limit_minutes:
            # Prefer questions with appropriate time estimates
            query_conditions.append(f"q.estimated_time_seconds <= ${param_counter}")
            query_params.append(context.time_limit_minutes * 60)
            param_counter += 1
        
        where_clause = " AND ".join(query_conditions)
        
        query = f"""
            SELECT 
                q.questionid, q.subject, q.topic, q.subtopic,
                q.difficulty_calibrated, q.bloom_level, q.cognitive_complexity,
                q.stem_text, q.options_json, q.correct_answer, q.explanation,
                q.estimated_time_seconds, q.prerequisite_concepts,
                q.learning_objectives, q.misconception_addressed,
                q.transfer_concepts, q.jee_tags, q.neet_tags,
                COALESCE(qa.success_rate, 0.5) as historical_success_rate,
                COALESCE(qa.avg_response_time, q.estimated_time_seconds) as avg_response_time,
                COALESCE(qa.total_attempts, 0) as total_attempts
            FROM questions q
            LEFT JOIN question_analytics qa ON q.questionid = qa.question_id
            WHERE {where_clause}
            ORDER BY 
                CASE WHEN qa.total_attempts > 50 THEN qa.success_rate ELSE 0.5 END DESC,
                RANDOM()
            LIMIT 500
        """
        
        async with get_db_connection() as conn:
            records = await conn.fetch(query, *query_params)
            
            candidates = []
            for record in records:
                question_data = {
                    'questionid': record['questionid'],
                    'subject': record['subject'],
                    'topic': record['topic'],
                    'subtopic': record['subtopic'],
                    'difficulty_calibrated': float(record['difficulty_calibrated']),
                    'bloom_level': record['bloom_level'],
                    'cognitive_complexity': record['cognitive_complexity'],
                    'stem_text': record['stem_text'],
                    'options_json': record['options_json'],
                    'correct_answer': record['correct_answer'],
                    'explanation': record['explanation'],
                    'estimated_time_seconds': record['estimated_time_seconds'],
                    'prerequisite_concepts': record['prerequisite_concepts'] or [],
                    'learning_objectives': record['learning_objectives'] or [],
                    'misconception_addressed': record['misconception_addressed'] or [],
                    'transfer_concepts': record['transfer_concepts'] or [],
                    'jee_tags': record['jee_tags'] or [],
                    'neet_tags': record['neet_tags'] or [],
                    'historical_success_rate': float(record['historical_success_rate']),
                    'avg_response_time': float(record['avg_response_time'] or 0),
                    'total_attempts': record['total_attempts']
                }
                candidates.append(question_data)
            
            return candidates
    
    async def _score_question(
        self,
        question: Dict[str, Any],
        context: SelectionContext,
        mastery_states: Dict[str, Any]
    ) -> Optional[QuestionSelection]:
        """Score a question for a specific student"""
        
        try:
            scores = {}
            
            # 1. Mastery Alignment Score
            scores['mastery_alignment'] = await self._calculate_mastery_alignment(
                question, mastery_states
            )
            
            # 2. Difficulty Progression Score
            scores['difficulty_progression'] = await self._calculate_difficulty_progression(
                question, context, mastery_states
            )
            
            # 3. Urgency Score
            scores['urgency'] = await self._calculate_urgency_score(
                question, context, mastery_states
            )
            
            # 4. Transfer Learning Score
            scores['transfer_learning'] = await self._calculate_transfer_score(
                question, mastery_states
            )
            
            # 5. Spaced Repetition Score
            scores['spaced_repetition'] = await self._calculate_spaced_repetition_score(
                question, context
            )
            
            # Calculate composite score
            composite_score = sum(
                scores[key] * self.weights[key] 
                for key in scores.keys()
            )
            
            return QuestionSelection(
                question_id=question['questionid'],
                question_data=question,
                selection_reason=self._generate_selection_reason(scores),
                difficulty_score=question['difficulty_calibrated'],
                mastery_alignment=scores['mastery_alignment'],
                urgency_score=scores['urgency'],
                transfer_potential=scores['transfer_learning']
            )
            
        except Exception as e:
            self.logger.warning(f"Failed to score question {question.get('questionid')}: {e}")
            return None
    
    async def _calculate_mastery_alignment(
        self, 
        question: Dict[str, Any], 
        mastery_states: Dict[str, Any]
    ) -> float:
        """Calculate how well question aligns with student's mastery level"""
        
        question_concepts = []
        
        # Extract concepts from question
        if question.get('prerequisite_concepts'):
            question_concepts.extend(question['prerequisite_concepts'])
        if question.get('learning_objectives'):
            question_concepts.extend(question['learning_objectives'])
        
        # Add topic as concept if no specific concepts found
        if not question_concepts and question.get('topic'):
            question_concepts.append(question['topic'])
        
        if not question_concepts:
            return 0.5  # Neutral score if no concepts identified
        
        mastery_scores = []
        for concept in question_concepts:
            if concept in mastery_states:
                mastery_prob = mastery_states[concept].mastery_probability
                # Optimal learning zone: slightly above current mastery
                optimal_zone = min(1.0, mastery_prob + 0.2)
                alignment = 1.0 - abs(question['difficulty_calibrated'] - optimal_zone)
                mastery_scores.append(max(0.0, alignment))
            else:
                # New concept - moderate alignment
                mastery_scores.append(0.4)
        
        return sum(mastery_scores) / len(mastery_scores)
    
    async def _calculate_difficulty_progression(
        self,
        question: Dict[str, Any],
        context: SelectionContext,
        mastery_states: Dict[str, Any]
    ) -> float:
        """Calculate difficulty progression appropriateness"""
        
        # Get recent question difficulties for this student
        recent_difficulties = await self._get_recent_question_difficulties(
            context.student_id, limit=10
        )
        
        if not recent_difficulties:
            return 0.7  # Good default for new students
        
        avg_recent_difficulty = sum(recent_difficulties) / len(recent_difficulties)
        question_difficulty = question['difficulty_calibrated']
        
        # Ideal progression is small incremental increases
        difficulty_gap = question_difficulty - avg_recent_difficulty
        
        if -0.1 <= difficulty_gap <= 0.2:
            # Optimal progression zone
            return 1.0
        elif -0.2 <= difficulty_gap <= 0.3:
            # Acceptable zone
            return 0.8
        elif difficulty_gap < -0.2:
            # Too easy - might be boring
            return 0.4
        else:
            # Too hard - might be frustrating
            return 0.3
    
    async def _calculate_urgency_score(
        self,
        question: Dict[str, Any],
        context: SelectionContext,
        mastery_states: Dict[str, Any]
    ) -> float:
        """Calculate urgency of learning this concept"""
        
        # Higher urgency for:
        # 1. Prerequisite concepts with low mastery
        # 2. Concepts the student is struggling with
        # 3. High-frequency exam topics
        
        urgency = 0.5  # Base urgency
        
        question_concepts = question.get('prerequisite_concepts', [])
        if question.get('topic'):
            question_concepts.append(question['topic'])
        
        for concept in question_concepts:
            if concept in mastery_states:
                mastery_state = mastery_states[concept]
                
                # Low mastery concepts are urgent
                if mastery_state.mastery_probability < 0.3:
                    urgency += 0.3
                
                # Struggling concepts (high attempts, low mastery) are very urgent
                if (mastery_state.total_responses > 5 and 
                    mastery_state.mastery_probability < 0.4):
                    urgency += 0.4
        
        # Exam-specific urgency
        if context.exam_mode:
            # JEE/NEET high-frequency topics
            jee_tags = question.get('jee_tags', [])
            neet_tags = question.get('neet_tags', [])
            
            high_frequency_tags = ['mechanics', 'calculus', 'organic_chemistry', 
                                 'genetics', 'thermodynamics', 'electromagnetism']
            
            for tag in jee_tags + neet_tags:
                if tag in high_frequency_tags:
                    urgency += 0.2
                    break
        
        return min(1.0, urgency)
    
    async def _calculate_transfer_score(
        self,
        question: Dict[str, Any],
        mastery_states: Dict[str, Any]
    ) -> float:
        """Calculate transfer learning potential"""
        
        transfer_concepts = question.get('transfer_concepts', [])
        if not transfer_concepts:
            return 0.3  # Low transfer potential
        
        transfer_score = 0.0
        for concept in transfer_concepts:
            if concept in mastery_states:
                # Strong mastery in source concept enables better transfer
                source_mastery = mastery_states[concept].mastery_probability
                transfer_score += source_mastery * 0.3
            else:
                # New concept - moderate transfer potential
                transfer_score += 0.1
        
        # High cognitive complexity questions have higher transfer potential
        complexity = question.get('cognitive_complexity', 'medium')
        if complexity == 'high':
            transfer_score += 0.2
        elif complexity == 'very_high':
            transfer_score += 0.3
        
        return min(1.0, transfer_score)
    
    async def _calculate_spaced_repetition_score(
        self,
        question: Dict[str, Any],
        context: SelectionContext
    ) -> float:
        """Calculate spaced repetition appropriateness"""
        
        if not context.spaced_repetition_mode:
            return 0.5  # Neutral if not in spaced repetition mode
        
        # Check if student has seen this question before
        last_attempt = await self._get_last_attempt_date(
            context.student_id, question['questionid']
        )
        
        if not last_attempt:
            return 0.3  # New question - lower spaced repetition score
        
        days_since_attempt = (datetime.utcnow() - last_attempt).days
        
        # Optimal spaced repetition intervals: 1, 3, 7, 14, 30 days
        optimal_intervals = [1, 3, 7, 14, 30]
        
        min_distance = min(abs(days_since_attempt - interval) 
                          for interval in optimal_intervals)
        
        # Higher score for closer to optimal intervals
        return max(0.0, 1.0 - (min_distance / 10.0))
    
    async def _apply_selection_algorithm(
        self,
        scored_questions: List[QuestionSelection],
        count: int,
        context: SelectionContext
    ) -> List[QuestionSelection]:
        """Apply final selection algorithm with diversity"""
        
        if len(scored_questions) <= count:
            return scored_questions
        
        # Sort by composite score
        scored_questions.sort(key=lambda x: x.mastery_alignment, reverse=True)
        
        selected = []
        used_topics = set()
        used_concepts = set()
        
        # Diversified selection to avoid topic repetition
        for question in scored_questions:
            if len(selected) >= count:
                break
            
            topic = question.question_data.get('topic')
            concepts = question.question_data.get('prerequisite_concepts', [])
            
            # Avoid too much repetition unless specifically requested
            topic_ok = topic not in used_topics or len(used_topics) < count // 2
            concept_ok = not any(c in used_concepts for c in concepts) or len(selected) == 0
            
            if topic_ok and concept_ok:
                selected.append(question)
                if topic:
                    used_topics.add(topic)
                used_concepts.update(concepts)
        
        # Fill remaining slots with top remaining questions
        while len(selected) < count and len(selected) < len(scored_questions):
            for question in scored_questions:
                if question not in selected:
                    selected.append(question)
                    break
        
        return selected[:count]
    
    async def _get_recent_question_difficulties(
        self, 
        student_id: str, 
        limit: int = 10
    ) -> List[float]:
        """Get recent question difficulties for the student"""
        
        query = """
            SELECT q.difficulty_calibrated
            FROM student_responses sr
            JOIN questions q ON sr.question_id = q.questionid
            WHERE sr.student_id = $1
            ORDER BY sr.created_at DESC
            LIMIT $2
        """
        
        async with get_db_connection() as conn:
            records = await conn.fetch(query, student_id, limit)
            return [float(r['difficulty_calibrated']) for r in records]
    
    async def _get_last_attempt_date(
        self, 
        student_id: str, 
        question_id: str
    ) -> Optional[datetime]:
        """Get last attempt date for a specific question"""
        
        query = """
            SELECT MAX(created_at) as last_attempt
            FROM student_responses
            WHERE student_id = $1 AND question_id = $2
        """
        
        async with get_db_connection() as conn:
            record = await conn.fetchrow(query, student_id, question_id)
            return record['last_attempt'] if record else None
    
    def _generate_selection_reason(self, scores: Dict[str, float]) -> str:
        """Generate human-readable selection reason"""
        
        max_factor = max(scores.keys(), key=lambda k: scores[k])
        
        reasons = {
            'mastery_alignment': "Optimal difficulty for your current knowledge level",
            'difficulty_progression': "Perfect next step in your learning progression", 
            'urgency': "Important concept that needs immediate attention",
            'transfer_learning': "Great potential for learning related concepts",
            'spaced_repetition': "Optimal timing for reviewing this concept"
        }
        
        return reasons.get(max_factor, "Selected for balanced learning")
    
    async def _log_question_selection(
        self, 
        student_id: str, 
        selections: List[QuestionSelection]
    ):
        """Log question selection for analytics"""
        
        try:
            selection_data = [{
                'student_id': student_id,
                'question_id': sel.question_id,
                'selection_reason': sel.selection_reason,
                'mastery_alignment': sel.mastery_alignment,
                'urgency_score': sel.urgency_score,
                'transfer_potential': sel.transfer_potential,
                'timestamp': datetime.utcnow().isoformat()
            } for sel in selections]
            
            # Cache for analytics processing
            await self.cache_manager.set(
                f"question_selection:{student_id}:{datetime.utcnow().timestamp()}",
                json.dumps(selection_data, default=str),
                ttl=3600  # 1 hour
            )
            
        except Exception as e:
            self.logger.warning(f"Failed to log question selection: {e}")
    
    async def _fallback_selection(
        self, 
        context: SelectionContext, 
        count: int,
        exclude_ids: List[str]
    ) -> List[QuestionSelection]:
        """Fallback to simple random selection"""
        
        try:
            query = """
                SELECT questionid, subject, topic, difficulty_calibrated, stem_text
                FROM questions 
                WHERE is_active = true
                AND ($1 IS NULL OR subject = $1)
                AND questionid != ALL($2)
                ORDER BY RANDOM()
                LIMIT $3
            """
            
            async with get_db_connection() as conn:
                records = await conn.fetch(
                    query, 
                    context.subject, 
                    exclude_ids or [], 
                    count
                )
                
                fallback_selections = []
                for record in records:
                    question_data = {
                        'questionid': record['questionid'],
                        'subject': record['subject'],
                        'topic': record['topic'],
                        'difficulty_calibrated': float(record['difficulty_calibrated']),
                        'stem_text': record['stem_text']
                    }
                    
                    fallback_selections.append(QuestionSelection(
                        question_id=record['questionid'],
                        question_data=question_data,
                        selection_reason="Fallback random selection",
                        difficulty_score=float(record['difficulty_calibrated']),
                        mastery_alignment=0.5,
                        urgency_score=0.5,
                        transfer_potential=0.3
                    ))
                
                return fallback_selections
                
        except Exception as e:
            self.logger.error(f"Fallback selection failed: {e}")
            return []
    
    async def get_question_recommendations(
        self, 
        student_id: str, 
        count: int = 10
    ) -> Dict[str, List[QuestionSelection]]:
        """Get categorized question recommendations"""
        
        recommendations = {}
        
        # Get student mastery states
        mastery_states = await self.bkt_engine.get_student_concepts_mastery(student_id)
        
        # Weak concepts - need strengthening
        weak_context = SelectionContext(
            student_id=student_id,
            weak_concepts_focus=True
        )
        recommendations['weak_concepts'] = await self.select_questions(
            weak_context, count=min(5, count//2)
        )
        
        # Growth zone - challenging but achievable
        growth_context = SelectionContext(
            student_id=student_id,
            difficulty_preference=0.7
        )
        recommendations['growth_zone'] = await self.select_questions(
            growth_context, count=min(3, count//3)
        )
        
        # Review - spaced repetition
        review_context = SelectionContext(
            student_id=student_id,
            spaced_repetition_mode=True
        )
        recommendations['review'] = await self.select_questions(
            review_context, count=min(2, count//5)
        )
        
        return recommendations
