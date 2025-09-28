"""
JEE Smart AI Platform - Production BKT Engine
Your validated 80%+ accuracy system with transfer learning
"""

import asyncio
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import json
import logging
from decimal import Decimal

from app.config import settings
from app.database import get_db_connection
from .cache_manager import CacheManager

logger = logging.getLogger(__name__)


@dataclass
class BKTParameters:
    """Your validated BKT parameters"""
    learn_rate: float = 0.25  # Your optimized learning rate
    slip_rate: float = 0.10   # Your optimized slip rate  
    guess_rate: float = 0.20  # Your optimized guess rate
    decay_rate: float = 0.05  # Your decay rate for forgetting


@dataclass
class TransferBoost:
    """Transfer learning boost information"""
    source_concept: str
    target_concept: str
    boost_amount: float
    transfer_type: str


@dataclass
class MasteryState:
    """Complete mastery state for a student-concept pair"""
    student_id: str
    concept_id: str
    mastery_probability: float
    confidence_level: float
    practice_count: int
    learning_rate: float
    slip_rate: float
    guess_rate: float
    decay_rate: float
    total_transfer_boost: float
    struggle_count: int
    recovery_boost_active: float
    correct_responses: int
    total_responses: int
    last_interaction: datetime


class ProductionBKTEngine:
    """
    Your complete BKT engine with transfer learning and psychological integration
    """
    
    def __init__(self, cache_manager: CacheManager):
        self.cache_manager = cache_manager
        self.logger = logging.getLogger(__name__)
        self.default_params = BKTParameters()
        
        # Concept relationship mapping for transfer learning
        self.related_concepts: Dict[str, List[Tuple[str, float, str]]] = {}
        self.concept_prerequisites: Dict[str, List[Tuple[str, float]]] = {}
        
        # Initialize transfer learning relationships
        asyncio.create_task(self._load_concept_relationships())
    
    async def _load_concept_relationships(self):
        """Load your concept relationship mappings for transfer learning"""
        try:
            async with get_db_connection() as conn:
                # Load concept relationships from your database
                relationships_query = """
                    SELECT source_concept_id, target_concept_id, relationship_type, 
                           transfer_strength, subject_area 
                    FROM concept_relationships 
                    WHERE transfer_strength > 0.3
                """
                relationships = await conn.fetch(relationships_query)
                
                # Build relationship mappings
                for rel in relationships:
                    source = rel['source_concept_id']
                    target = rel['target_concept_id'] 
                    strength = rel['transfer_strength']
                    rel_type = rel['relationship_type']
                    
                    if source not in self.related_concepts:
                        self.related_concepts[source] = []
                    
                    self.related_concepts[source].append((target, strength, rel_type))
                    
                    # Track prerequisites separately
                    if rel_type == "prerequisite":
                        if target not in self.concept_prerequisites:
                            self.concept_prerequisites[target] = []
                        self.concept_prerequisites[target].append((source, strength))
                
                self.logger.info(f"Loaded {len(relationships)} concept relationships")
                
        except Exception as e:
            self.logger.error(f"Failed to load concept relationships: {e}")
    
    async def update_mastery(
        self, 
        student_id: str, 
        concept_id: str, 
        question_id: str,
        is_correct: bool, 
        response_time_ms: int,
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Your main BKT update function with transfer learning and psychological intelligence
        """
        context = context or {}
        
        try:
            # Get current mastery state
            current_mastery = await self._get_student_mastery(student_id, concept_id)
            
            # Apply your BKT update algorithm
            updated_mastery = await self._apply_bkt_update(
                current_mastery, is_correct, context, student_id, concept_id
            )
            
            # Apply transfer learning boosts
            transfer_boosts = await self._apply_transfer_learning(
                student_id, concept_id, is_correct, updated_mastery
            )
            
            # Apply psychological adjustments
            updated_mastery = await self._apply_psychological_adjustments(
                updated_mastery, context, student_id, concept_id
            )
            
            # Apply recovery mechanism for struggling students
            updated_mastery = await self._apply_recovery_mechanism(
                updated_mastery, student_id, concept_id, is_correct
            )
            
            # Persist mastery update and log interaction
            await self._persist_mastery_update(
                student_id, concept_id, question_id, 
                current_mastery, updated_mastery, 
                is_correct, response_time_ms, context, transfer_boosts
            )
            
            # Update cache
            await self._update_cache(student_id, concept_id, updated_mastery)
            
            return {
                "student_id": student_id,
                "concept_id": concept_id,
                "mastery_before": current_mastery['mastery_probability'],
                "mastery_after": updated_mastery['mastery_probability'],
                "mastery_change": updated_mastery['mastery_probability'] - current_mastery['mastery_probability'],
                "confidence_level": updated_mastery['confidence_level'],
                "transfer_boosts": [asdict(boost) for boost in transfer_boosts],
                "recovery_active": updated_mastery['recovery_boost_active'] > 0,
                "processing_time_ms": 0  # Will be calculated by caller
            }
            
        except Exception as e:
            self.logger.error(f"BKT update failed: {e}")
            raise
    
    async def _get_student_mastery(self, student_id: str, concept_id: str) -> Dict[str, Any]:
        """Get current student mastery state with caching"""
        cache_key = f"mastery:{student_id}:{concept_id}"
        
        # Try cache first
        cached_mastery = await self.cache_manager.get(cache_key)
        if cached_mastery:
            try:
                return json.loads(cached_mastery)
            except:
                pass
        
        async with get_db_connection() as conn:
            query = """
                SELECT student_id, concept_id, mastery_probability, confidence_level,
                       practice_count, learning_rate, slip_rate, guess_rate, decay_rate,
                       total_transfer_boost, struggle_count, recovery_boost_active,
                       correct_responses, total_responses, last_interaction
                FROM student_concept_mastery_enhanced 
                WHERE student_id = $1 AND concept_id = $2
            """
            record = await conn.fetchrow(query, student_id, concept_id)
            
            if record:
                mastery_state = {
                    'student_id': record['student_id'],
                    'concept_id': record['concept_id'],
                    'mastery_probability': float(record['mastery_probability']),
                    'confidence_level': float(record['confidence_level']),
                    'practice_count': record['practice_count'],
                    'learning_rate': float(record['learning_rate']),
                    'slip_rate': float(record['slip_rate']),
                    'guess_rate': float(record['guess_rate']),
                    'decay_rate': float(record['decay_rate']),
                    'total_transfer_boost': float(record['total_transfer_boost']),
                    'struggle_count': record['struggle_count'],
                    'recovery_boost_active': float(record['recovery_boost_active']),
                    'correct_responses': record['correct_responses'],
                    'total_responses': record['total_responses'],
                    'last_interaction': record['last_interaction']
                }
            else:
                # Initialize new student-concept with your default parameters
                mastery_state = {
                    'student_id': student_id,
                    'concept_id': concept_id,
                    'mastery_probability': 0.1,  # Prior knowledge
                    'confidence_level': 0.5,
                    'practice_count': 0,
                    'learning_rate': self.default_params.learn_rate,
                    'slip_rate': self.default_params.slip_rate,
                    'guess_rate': self.default_params.guess_rate,
                    'decay_rate': self.default_params.decay_rate,
                    'total_transfer_boost': 0.0,
                    'struggle_count': 0,
                    'recovery_boost_active': 0.0,
                    'correct_responses': 0,
                    'total_responses': 0,
                    'last_interaction': datetime.utcnow()
                }
                
                # Persist new student-concept
                await self._persist_new_student_concept(student_id, concept_id, mastery_state)
        
        # Cache for 30 minutes
        await self.cache_manager.set(cache_key, json.dumps(mastery_state, default=str), ttl=1800)
        return mastery_state
    
    async def _apply_bkt_update(
        self, 
        mastery_state: Dict[str, Any], 
        is_correct: bool, 
        context: Dict[str, Any],
        student_id: str,
        concept_id: str
    ) -> Dict[str, Any]:
        """Apply your core BKT update algorithm"""
        
        # Get current parameters
        P_L = mastery_state['mastery_probability']  # Current knowledge probability
        P_T = mastery_state['learning_rate']        # Learning rate
        P_S = mastery_state['slip_rate']            # Slip probability  
        P_G = mastery_state['guess_rate']           # Guess probability
        
        # BKT update equations - your validated formulas
        if is_correct:
            # P(L|correct) using Bayes theorem
            numerator = P_L * (1 - P_S)
            denominator = P_L * (1 - P_S) + (1 - P_L) * P_G
            P_L_given_correct = numerator / denominator if denominator > 0 else P_L
            
            # Update knowledge probability
            new_mastery = P_L_given_correct + (1 - P_L_given_correct) * P_T
        else:
            # P(L|incorrect) using Bayes theorem
            numerator = P_L * P_S
            denominator = P_L * P_S + (1 - P_L) * (1 - P_G)
            P_L_given_incorrect = numerator / denominator if denominator > 0 else P_L
            
            # Slight decrease for incorrect responses
            new_mastery = P_L_given_incorrect * (1 - P_T * 0.1)
        
        # Apply bounds
        new_mastery = max(0.0, min(1.0, new_mastery))
        
        # Update state
        mastery_state['mastery_probability'] = new_mastery
        mastery_state['practice_count'] += 1
        mastery_state['total_responses'] += 1
        mastery_state['last_interaction'] = datetime.utcnow()
        
        if is_correct:
            mastery_state['correct_responses'] += 1
        
        # Update confidence based on consistency
        if mastery_state['total_responses'] > 0:
            accuracy = mastery_state['correct_responses'] / mastery_state['total_responses']
            mastery_state['confidence_level'] = min(1.0, accuracy * 1.2)
        
        return mastery_state
    
    async def _apply_transfer_learning(
        self, 
        student_id: str, 
        concept_id: str, 
        is_correct: bool,
        current_mastery: Dict[str, Any]
    ) -> List[TransferBoost]:
        """Apply your transfer learning algorithm"""
        transfer_boosts = []
        
        if concept_id not in self.related_concepts:
            return transfer_boosts
        
        # Get source concept mastery for transfer strength calculation
        source_mastery = current_mastery['mastery_probability']
        
        # Apply transfer learning to related concepts
        for target_concept, transfer_strength, transfer_type in self.related_concepts[concept_id]:
            # Calculate boost amount based on source mastery and transfer strength
            boost_amount = transfer_strength * 0.1 * (1 if is_correct else -0.5)
            
            if boost_amount > 0.01:  # Only significant boosts
                transfer_boost = TransferBoost(
                    source_concept=concept_id,
                    target_concept=target_concept,
                    boost_amount=boost_amount,
                    transfer_type=transfer_type
                )
                transfer_boosts.append(transfer_boost)
                
                # Apply the boost to the target concept
                current_mastery['mastery_probability'] = min(1.0, 
                    current_mastery['mastery_probability'] + boost_amount)
                current_mastery['total_transfer_boost'] += boost_amount
        
        return transfer_boosts
    
    async def _apply_psychological_adjustments(
        self, 
        mastery_state: Dict[str, Any], 
        context: Dict[str, Any],
        student_id: str, 
        concept_id: str
    ) -> Dict[str, Any]:
        """Apply your psychological intelligence adjustments"""
        
        stress_level = context.get('stress_level', 0.3)
        cognitive_load = context.get('cognitive_load', 0.5) 
        time_pressure = context.get('time_pressure_factor', 1.0)
        
        # Stress adjustment - high stress reduces learning effectiveness
        if stress_level > 0.7:  # High stress
            mastery_adjustment = -0.02 * (stress_level - 0.7)
            mastery_state['mastery_probability'] = max(0.0, 
                mastery_state['mastery_probability'] + mastery_adjustment)
        
        # Cognitive load adjustment
        if cognitive_load > 0.8:  # High cognitive load reduces effective learning
            mastery_adjustment = -0.02 * (cognitive_load - 0.8)
            mastery_state['mastery_probability'] = max(0.0, 
                mastery_state['mastery_probability'] + mastery_adjustment)
        
        return mastery_state
    
    async def _apply_recovery_mechanism(
        self, 
        mastery_state: Dict[str, Any], 
        student_id: str, 
        concept_id: str,
        is_correct: bool
    ) -> Dict[str, Any]:
        """Apply your recovery mechanism for struggling students"""
        
        # Check if student is struggling (low mastery after several attempts)
        if (mastery_state['practice_count'] >= 5 and 
            mastery_state['mastery_probability'] < 0.3):
            
            mastery_state['struggle_count'] += 1
            
            # Activate recovery boost
            if mastery_state['struggle_count'] >= 3:
                mastery_state['recovery_boost_active'] = 0.2  # 20% boost
        
        # Gradually reduce recovery boost as student improves
        if mastery_state['recovery_boost_active'] > 0.0:
            if is_correct and mastery_state['mastery_probability'] > 0.6:
                mastery_state['recovery_boost_active'] *= 0.9
                if mastery_state['recovery_boost_active'] < 0.01:
                    mastery_state['recovery_boost_active'] = 0.0
        
        return mastery_state
    
    async def _persist_mastery_update(
        self,
        student_id: str,
        concept_id: str, 
        question_id: str,
        before_mastery: Dict[str, Any],
        after_mastery: Dict[str, Any],
        is_correct: bool,
        response_time_ms: int,
        context: Dict[str, Any],
        transfer_boosts: List[TransferBoost]
    ):
        """Persist mastery update and interaction log"""
        
        async with get_db_connection() as conn:
            async with conn.transaction():
                # Update student mastery
                update_mastery_query = """
                    INSERT INTO student_concept_mastery_enhanced 
                    (student_id, concept_id, mastery_probability, confidence_level, practice_count,
                     learning_rate, slip_rate, guess_rate, decay_rate, total_transfer_boost, 
                     struggle_count, recovery_boost_active, correct_responses, total_responses, 
                     last_interaction, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, NOW(), NOW())
                    ON CONFLICT (student_id, concept_id) DO UPDATE SET
                        mastery_probability = EXCLUDED.mastery_probability,
                        confidence_level = EXCLUDED.confidence_level,
                        practice_count = EXCLUDED.practice_count,
                        learning_rate = EXCLUDED.learning_rate,
                        slip_rate = EXCLUDED.slip_rate,
                        guess_rate = EXCLUDED.guess_rate,
                        decay_rate = EXCLUDED.decay_rate,
                        total_transfer_boost = EXCLUDED.total_transfer_boost,
                        struggle_count = EXCLUDED.struggle_count,
                        recovery_boost_active = EXCLUDED.recovery_boost_active,
                        correct_responses = EXCLUDED.correct_responses,
                        total_responses = EXCLUDED.total_responses,
                        last_interaction = EXCLUDED.last_interaction,
                        updated_at = NOW()
                """
                
                await conn.execute(
                    update_mastery_query,
                    student_id, concept_id, after_mastery['mastery_probability'],
                    after_mastery['confidence_level'], after_mastery['practice_count'],
                    after_mastery['learning_rate'], after_mastery['slip_rate'],
                    after_mastery['guess_rate'], after_mastery['decay_rate'],
                    after_mastery['total_transfer_boost'], after_mastery['struggle_count'],
                    after_mastery['recovery_boost_active'], after_mastery['correct_responses'],
                    after_mastery['total_responses'], datetime.utcnow()
                )
                
                # Log interaction
                log_interaction_query = """
                    INSERT INTO bkt_interaction_logs_enhanced 
                    (student_id, question_id, concept_id, is_correct, response_time_ms,
                     mastery_before, mastery_after, mastery_change, confidence_before, confidence_after,
                     stress_level, cognitive_load, time_pressure_factor, difficulty, engine_type,
                     learn_rate_used, slip_rate_used, guess_rate_used, transfer_boost_applied,
                     transfer_sources, interaction_metadata, interaction_timestamp, created_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20, $21, NOW(), NOW())
                """
                
                transfer_sources_json = json.dumps([{
                    "source_concept": boost.source_concept,
                    "boost_amount": boost.boost_amount,
                    "transfer_type": boost.transfer_type
                } for boost in transfer_boosts])
                
                await conn.execute(
                    log_interaction_query,
                    student_id, question_id, concept_id, is_correct, response_time_ms,
                    before_mastery['mastery_probability'], after_mastery['mastery_probability'],
                    after_mastery['mastery_probability'] - before_mastery['mastery_probability'],
                    before_mastery['confidence_level'], after_mastery['confidence_level'],
                    context.get('stress_level', 0.3), context.get('cognitive_load', 0.5),
                    context.get('time_pressure_factor', 1.0), context.get('difficulty', 0.5),
                    "ImprovedBKT",  # Your engine type
                    after_mastery['learning_rate'], after_mastery['slip_rate'], after_mastery['guess_rate'],
                    sum(boost.boost_amount for boost in transfer_boosts),
                    transfer_sources_json, json.dumps(context)
                )
                
                # Log transfer learning events
                for boost in transfer_boosts:
                    transfer_event_query = """
                        INSERT INTO transfer_learning_events 
                        (student_id, source_concept_id, target_concept_id, transfer_type, 
                         transfer_strength, boost_amount, trigger_mastery, source_mastery_at_transfer,
                         target_mastery_before, target_mastery_after, event_timestamp, created_at)
                        VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, NOW(), NOW())
                    """
                    
                    source_mastery_record = await self._get_student_mastery(student_id, boost.source_concept)
                    
                    await conn.execute(
                        transfer_event_query,
                        student_id, boost.source_concept, boost.target_concept, boost.transfer_type,
                        0.7,  # Assuming strong transfer
                        boost.boost_amount, after_mastery['mastery_probability'],
                        source_mastery_record['mastery_probability'],
                        before_mastery['mastery_probability'], after_mastery['mastery_probability']
                    )
    
    async def _persist_new_student_concept(self, student_id: str, concept_id: str, mastery: Dict[str, Any]):
        """Persist new student-concept initialization"""
        async with get_db_connection() as conn:
            insert_query = """
                INSERT INTO student_concept_mastery_enhanced 
                (student_id, concept_id, mastery_probability, confidence_level, practice_count,
                 learning_rate, slip_rate, guess_rate, decay_rate, total_transfer_boost, 
                 struggle_count, recovery_boost_active, correct_responses, total_responses, 
                 last_interaction, created_at, updated_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, NOW(), NOW())
            """
            
            await conn.execute(
                insert_query,
                student_id, concept_id, mastery['mastery_probability'],
                mastery['confidence_level'], mastery['practice_count'],
                mastery['learning_rate'], mastery['slip_rate'], mastery['guess_rate'],
                mastery['decay_rate'], mastery['total_transfer_boost'], 
                mastery['struggle_count'], mastery['recovery_boost_active'],
                mastery['correct_responses'], mastery['total_responses'], 
                mastery['last_interaction']
            )
    
    async def _update_cache(self, student_id: str, concept_id: str, mastery_state: Dict[str, Any]):
        """Update cache with new mastery state"""
        cache_keys_to_invalidate = [
            f"mastery:{student_id}:{concept_id}",
            f"student_state:{student_id}"
        ]
        
        for cache_key in cache_keys_to_invalidate:
            await self.cache_manager.invalidate_key(cache_key)
    
    async def get_student_mastery(self, student_id: str, concept_id: str) -> MasteryState:
        """Get student mastery state as dataclass"""
        mastery_dict = await self._get_student_mastery(student_id, concept_id)
        return MasteryState(**mastery_dict)
    
    async def get_student_concepts_mastery(self, student_id: str, concept_ids: List[str] = None) -> Dict[str, MasteryState]:
        """Get mastery states for multiple concepts"""
        if not concept_ids:
            # Get all concepts for student
            async with get_db_connection() as conn:
                query = "SELECT DISTINCT concept_id FROM student_concept_mastery_enhanced WHERE student_id = $1"
                records = await conn.fetch(query, student_id)
                concept_ids = [r['concept_id'] for r in records]
        
        mastery_states = {}
        for concept_id in concept_ids:
            try:
                mastery_states[concept_id] = await self.get_student_mastery(student_id, concept_id)
            except Exception as e:
                self.logger.warning(f"Failed to get mastery for concept {concept_id}: {e}")
                continue
        
        return mastery_states
