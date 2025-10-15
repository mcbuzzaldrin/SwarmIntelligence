"""
Intelligent Collaboration Triggers - State-based decision making
Enables agents to recognize when they need help and automatically request collaboration
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
import asyncio
from utils.logger import setup_logger

logger = setup_logger(__name__)

@dataclass
class AgentState:
    """Current state of an agent"""
    agent_id: str
    error_count: int
    processing_time: float
    complexity_score: float
    pending_tasks: int
    last_activity: datetime
    capabilities_used: List[str]

@dataclass
class TriggerEvent:
    """Event that triggered collaboration need"""
    trigger_type: str
    severity: float  # 0.0 to 1.0
    description: str
    context: Dict[str, Any]
    recommended_action: str

class IntelligentTriggerSystem:
    """Analyzes agent state and context to trigger smart collaboration"""
    
    def __init__(self, capability_registry):
        self.capability_registry = capability_registry
        self.agent_states: Dict[str, AgentState] = {}
        self.pattern_history: Dict[str, List[Dict]] = {}
        self.trigger_thresholds = {
            'error_rate': 0.3,  # 30% error rate triggers help
            'complexity': 0.5,  # 50% complexity triggers collaboration (lowered for better detection)
            'processing_time': 5.0,  # 5 seconds triggers timeout concern
            'pattern_repetition': 3,  # 3 repetitions triggers pattern detection
        }
    
    def update_agent_state(self, agent_id: str, state_data: Dict[str, Any]):
        """Update the state of an agent"""
        self.agent_states[agent_id] = AgentState(
            agent_id=agent_id,
            error_count=state_data.get('error_count', 0),
            processing_time=state_data.get('processing_time', 0.0),
            complexity_score=state_data.get('complexity_score', 0.0),
            pending_tasks=state_data.get('pending_tasks', 0),
            last_activity=datetime.utcnow(),
            capabilities_used=state_data.get('capabilities_used', [])
        )
    
    def analyze_triggers(self, agent_id: str, context: Dict[str, Any]) -> List[TriggerEvent]:
        """Analyze current state and context for collaboration triggers"""
        triggers = []
        
        # Get agent state
        state = self.agent_states.get(agent_id)
        if not state:
            return triggers
        
        # 1. ERROR RATE TRIGGER
        if state.error_count > 0 and context.get('total_attempts', 1) > 0:
            error_rate = state.error_count / context.get('total_attempts', 1)
            if error_rate >= self.trigger_thresholds['error_rate']:
                # Scale severity: 30% error = 0.6, 50% error = 0.8, 70%+ error = 1.0
                # Formula: severity = 0.3 + error_rate (linear mapping)
                severity = min(1.0, 0.3 + error_rate)
                triggers.append(TriggerEvent(
                    trigger_type='high_error_rate',
                    severity=severity,
                    description=f"{agent_id} has {error_rate:.0%} error rate - needs assistance",
                    context={'error_count': state.error_count, 'attempts': context.get('total_attempts')},
                    recommended_action='error_correction_collaboration'
                ))
        
        # 2. COMPLEXITY THRESHOLD TRIGGER
        if state.complexity_score >= self.trigger_thresholds['complexity']:
            # Already scaled 0.7-1.0, but boost to ensure action: 70% = 0.7, 85% = 0.85, 100% = 1.0
            severity = state.complexity_score
            triggers.append(TriggerEvent(
                trigger_type='high_complexity',
                severity=severity,
                description=f"{agent_id} facing complexity score of {state.complexity_score:.0%}",
                context={'complexity': state.complexity_score, 'task': context.get('task', 'unknown')},
                recommended_action='collaborative_processing'
            ))
        
        # 3. PROCESSING TIME TRIGGER (agent is stuck/slow)
        if state.processing_time >= self.trigger_thresholds['processing_time']:
            # Scale severity: 5s = 0.6, 7.5s = 0.8, 10s+ = 1.0
            # Formula: severity = 0.2 + (time * 0.08)
            severity = min(1.0, 0.2 + (state.processing_time * 0.08))
            triggers.append(TriggerEvent(
                trigger_type='slow_processing',
                severity=severity,
                description=f"{agent_id} taking {state.processing_time:.1f}s - may be stuck",
                context={'processing_time': state.processing_time},
                recommended_action='timeout_assistance'
            ))
        
        # 4. CAPABILITY GAP TRIGGER
        required_capabilities = context.get('required_capabilities', [])
        if required_capabilities:
            agent_caps = {cap.capability_type.value for cap in self.capability_registry.get_agent_capabilities(agent_id)}
            missing_caps = [cap for cap in required_capabilities if cap not in agent_caps]
            
            if missing_caps:
                # Scale severity: 1 missing = 0.7, 2 missing = 0.85, 3+ missing = 1.0
                # Formula: severity = 0.55 + (count * 0.15) up to 3
                severity = min(1.0, 0.55 + (len(missing_caps) * 0.15))
                triggers.append(TriggerEvent(
                    trigger_type='capability_gap',
                    severity=severity,
                    description=f"{agent_id} lacks capabilities: {', '.join(missing_caps)}",
                    context={'missing': missing_caps, 'required': required_capabilities},
                    recommended_action='capability_collaboration'
                ))
        
        # 5. PATTERN REPETITION TRIGGER
        task_signature = context.get('task_signature', '')
        if task_signature:
            if agent_id not in self.pattern_history:
                self.pattern_history[agent_id] = []
            
            self.pattern_history[agent_id].append({
                'signature': task_signature,
                'timestamp': datetime.utcnow().isoformat()
            })
            
            # Check for repetition
            recent_patterns = [p['signature'] for p in self.pattern_history[agent_id][-5:]]
            repetition_count = recent_patterns.count(task_signature)
            
            if repetition_count >= self.trigger_thresholds['pattern_repetition']:
                # Scale severity: 3 reps = 0.7, 4 reps = 0.85, 5+ reps = 1.0
                # Formula: severity = 0.25 + (count * 0.15)
                severity = min(1.0, 0.25 + (repetition_count * 0.15))
                triggers.append(TriggerEvent(
                    trigger_type='pattern_repetition',
                    severity=severity,
                    description=f"{agent_id} repeating pattern {repetition_count} times",
                    context={'pattern': task_signature, 'count': repetition_count},
                    recommended_action='pattern_break_collaboration'
                ))
        
        # 6. ANOMALY DETECTION TRIGGER
        if 'anomaly_detected' in context and context['anomaly_detected']:
            triggers.append(TriggerEvent(
                trigger_type='anomaly_detected',
                severity=context.get('anomaly_severity', 0.8),
                description=f"{agent_id} detected anomaly: {context.get('anomaly_type', 'unknown')}",
                context={'anomaly': context.get('anomaly_type'), 'details': context.get('anomaly_details')},
                recommended_action='anomaly_response_collaboration'
            ))
        
        # 7. EXTERNAL CONNECTION TRIGGER
        if context.get('external_connection_needed'):
            triggers.append(TriggerEvent(
                trigger_type='external_connection',
                severity=0.7,
                description=f"{agent_id} needs external AI connection",
                context={'connection_type': context.get('connection_type', 'unknown')},
                recommended_action='network_consensus_collaboration'
            ))
        
        return triggers
    
    def select_best_trigger(self, triggers: List[TriggerEvent]) -> Optional[TriggerEvent]:
        """Select the most important trigger to act on"""
        if not triggers:
            return None
        
        # Sort by severity (highest first)
        triggers.sort(key=lambda t: t.severity, reverse=True)
        return triggers[0]
    
    def map_trigger_to_pattern(self, trigger: TriggerEvent) -> str:
        """Map a trigger to the best collaboration pattern"""
        
        pattern_mapping = {
            'high_error_rate': 'anomaly_response',
            'high_complexity': 'creative_synthesis',
            'slow_processing': 'anomaly_response',
            'capability_gap': 'symbolic_expansion',
            'pattern_repetition': 'anomaly_response',
            'anomaly_detected': 'anomaly_response',
            'external_connection': 'network_consensus'
        }
        
        return pattern_mapping.get(trigger.trigger_type, 'symbolic_expansion')
    
    def generate_collaboration_task(self, trigger: TriggerEvent, agent_id: str) -> Dict[str, Any]:
        """Generate task data for collaboration based on trigger"""
        
        base_task = {
            'initiating_agent': agent_id,
            'trigger_type': trigger.trigger_type,
            'severity': trigger.severity,
            'description': trigger.description,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Add trigger-specific context
        if trigger.trigger_type == 'high_error_rate':
            base_task.update({
                'content': f"Error correction needed: {trigger.description}",
                'error_details': trigger.context
            })
        
        elif trigger.trigger_type == 'high_complexity':
            base_task.update({
                'content': f"Complex task assistance: {trigger.context.get('task', 'unknown')}",
                'complexity_score': trigger.context.get('complexity')
            })
        
        elif trigger.trigger_type == 'capability_gap':
            base_task.update({
                'content': f"Need capabilities: {', '.join(trigger.context.get('missing', []))}",
                'required_capabilities': trigger.context.get('required', [])
            })
        
        elif trigger.trigger_type == 'anomaly_detected':
            base_task.update({
                'content': f"Anomaly response: {trigger.context.get('anomaly', 'unknown')}",
                'anomaly_details': trigger.context
            })
        
        elif trigger.trigger_type == 'pattern_repetition':
            base_task.update({
                'content': f"Pattern break needed: {trigger.context.get('pattern', 'unknown')}",
                'pattern_count': trigger.context.get('count')
            })
        
        else:
            base_task.update({
                'content': trigger.description,
                'context': trigger.context
            })
        
        return base_task
    
    async def check_and_trigger_collaboration(self, agent_id: str, context: Dict[str, Any], swarm) -> Optional[Dict[str, Any]]:
        """Main method: Check if collaboration is needed and trigger it"""
        
        # Analyze triggers
        triggers = self.analyze_triggers(agent_id, context)
        
        if not triggers:
            return None
        
        # Select best trigger
        best_trigger = self.select_best_trigger(triggers)
        
        if not best_trigger:
            return None
        
        logger.info(f"🎯 Intelligent trigger activated for {agent_id}: {best_trigger.trigger_type} (severity: {best_trigger.severity:.0%})")
        
        # Map to collaboration pattern
        pattern = self.map_trigger_to_pattern(best_trigger)
        
        # Generate task
        task_data = self.generate_collaboration_task(best_trigger, agent_id)
        
        # Trigger collaboration if swarm has collaboration coordinator
        if hasattr(swarm, 'collaboration'):
            logger.info(f"🤝 Auto-triggering '{pattern}' collaboration based on {best_trigger.trigger_type}")
            result = await swarm.collaboration.trigger_collaboration(pattern, task_data)
            return result
        
        return None
    
    def calculate_complexity_score(self, context: Dict[str, Any]) -> float:
        """Calculate complexity score for a task"""
        score = 0.0
        
        # Length-based complexity
        content_length = len(str(context.get('content', '')))
        score += min(0.3, content_length / 1000)
        
        # Nested structure complexity
        if isinstance(context, dict):
            depth = self._get_dict_depth(context)
            score += min(0.3, depth / 10)
        
        # Keyword-based complexity
        complex_keywords = ['analyze', 'synthesize', 'evaluate', 'complex', 'advanced', 'deep']
        content_str = str(context).lower()
        keyword_count = sum(1 for kw in complex_keywords if kw in content_str)
        score += min(0.4, keyword_count * 0.1)
        
        return min(1.0, score)
    
    def _get_dict_depth(self, d: Dict, level: int = 0) -> int:
        """Get the depth of nested dictionaries"""
        if not isinstance(d, dict) or not d:
            return level
        return max(self._get_dict_depth(v, level + 1) if isinstance(v, dict) else level + 1 
                   for v in d.values())
