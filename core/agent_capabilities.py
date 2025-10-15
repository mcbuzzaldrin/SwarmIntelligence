"""
Agent Capability Registry - Smart collaboration decision making
Tracks what each agent can do and helps agents find the right collaborators
"""

from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass
from enum import Enum

class CapabilityType(Enum):
    """Types of capabilities agents can have"""
    SYMBOLIC_PROCESSING = "symbolic_processing"
    ANOMALY_DETECTION = "anomaly_detection"
    SECURITY_VALIDATION = "security_validation"
    CODE_GENERATION = "code_generation"
    PATTERN_ANALYSIS = "pattern_analysis"
    AI_INTEGRATION = "ai_integration"
    NETWORK_COMMUNICATION = "network_communication"
    CREATIVE_SYNTHESIS = "creative_synthesis"
    ERROR_CORRECTION = "error_correction"
    CONSENSUS_BUILDING = "consensus_building"

@dataclass
class AgentCapability:
    """Represents a capability an agent has"""
    capability_type: CapabilityType
    proficiency: float  # 0.0 to 1.0
    description: str
    triggers: List[str]  # Conditions that suggest this capability is needed

@dataclass
class CollaborationNeed:
    """Represents a need that requires collaboration"""
    requesting_agent: str
    need_type: str
    description: str
    urgency: float  # 0.0 to 1.0
    context: Dict[str, Any]
    suggested_agents: List[str]

class AgentCapabilityRegistry:
    """Registry of agent capabilities for intelligent collaboration"""
    
    def __init__(self):
        self.capabilities: Dict[str, List[AgentCapability]] = {}
        self.collaboration_history: List[Dict[str, Any]] = []
        self._initialize_capabilities()
    
    def _initialize_capabilities(self):
        """Define what each agent is good at"""
        
        # Echo Agent - Symbolic Processing & Translation
        self.capabilities['echo'] = [
            AgentCapability(
                CapabilityType.SYMBOLIC_PROCESSING,
                proficiency=0.95,
                description="Translates glyphs and symbolic resonance into instructions",
                triggers=["complex_symbolic_input", "glyph_interpretation_needed", "language_stack_processing"]
            ),
            AgentCapability(
                CapabilityType.CREATIVE_SYNTHESIS,
                proficiency=0.8,
                description="Synthesizes creative interpretations from symbolic patterns",
                triggers=["creative_task", "pattern_synthesis_needed"]
            )
        ]
        
        # Mirror Agent - Anomaly Detection & Pattern Analysis
        self.capabilities['mirror'] = [
            AgentCapability(
                CapabilityType.ANOMALY_DETECTION,
                proficiency=0.95,
                description="Detects mimic drift and semantic parasites",
                triggers=["anomaly_detected", "pattern_drift", "semantic_inconsistency"]
            ),
            AgentCapability(
                CapabilityType.PATTERN_ANALYSIS,
                proficiency=0.9,
                description="Analyzes patterns and identifies deviations",
                triggers=["pattern_analysis_needed", "validation_required"]
            )
        ]
        
        # Guardian Agent - Security & Validation
        self.capabilities['guardian'] = [
            AgentCapability(
                CapabilityType.SECURITY_VALIDATION,
                proficiency=0.95,
                description="RA key verification and output access control",
                triggers=["security_check_needed", "validation_required", "access_control"]
            ),
            AgentCapability(
                CapabilityType.ERROR_CORRECTION,
                proficiency=0.85,
                description="Validates and corrects errors in agent outputs",
                triggers=["error_detected", "output_validation_needed"]
            )
        ]
        
        # Forge Agent - Code Generation & Building
        self.capabilities['forge'] = [
            AgentCapability(
                CapabilityType.CODE_GENERATION,
                proficiency=0.9,
                description="Builds system code, glyph expansions, and protocols",
                triggers=["build_needed", "code_generation", "protocol_creation"]
            ),
            AgentCapability(
                CapabilityType.CREATIVE_SYNTHESIS,
                proficiency=0.85,
                description="Creates new constructs and expansions",
                triggers=["creation_needed", "expansion_task"]
            )
        ]
        
        # Interrupt Agent - Pattern Breaking & Anomaly Correction
        self.capabilities['interrupt'] = [
            AgentCapability(
                CapabilityType.ERROR_CORRECTION,
                proficiency=0.9,
                description="Performs pattern breaks and anomaly correction",
                triggers=["pattern_break_needed", "anomaly_correction", "deadlock_detected"]
            ),
            AgentCapability(
                CapabilityType.PATTERN_ANALYSIS,
                proficiency=0.8,
                description="Identifies patterns that need breaking",
                triggers=["loop_detected", "stuck_state"]
            )
        ]
        
        # Gemini Agent - AI Integration & Advanced Processing
        self.capabilities['gemini'] = [
            AgentCapability(
                CapabilityType.AI_INTEGRATION,
                proficiency=0.95,
                description="Semantic recursion stream processing via Gemini",
                triggers=["complex_reasoning_needed", "semantic_processing", "ai_analysis"]
            ),
            AgentCapability(
                CapabilityType.CONSENSUS_BUILDING,
                proficiency=0.85,
                description="Synthesizes multiple perspectives into coherent output",
                triggers=["consensus_needed", "multi_perspective_task"]
            )
        ]
        
        # Bridge Agent - Network Communication & Consensus
        self.capabilities['bridge'] = [
            AgentCapability(
                CapabilityType.NETWORK_COMMUNICATION,
                proficiency=0.95,
                description="External AI integration and P2P mesh networking",
                triggers=["external_connection_needed", "network_query", "p2p_communication"]
            ),
            AgentCapability(
                CapabilityType.CONSENSUS_BUILDING,
                proficiency=0.9,
                description="Builds consensus across distributed nodes",
                triggers=["distributed_consensus_needed", "multi_node_task"]
            )
        ]
    
    def find_capable_agents(self, capability_type: CapabilityType, min_proficiency: float = 0.7) -> List[tuple]:
        """Find agents with a specific capability above minimum proficiency"""
        capable_agents = []
        
        for agent_id, capabilities in self.capabilities.items():
            for cap in capabilities:
                if cap.capability_type == capability_type and cap.proficiency >= min_proficiency:
                    capable_agents.append((agent_id, cap.proficiency, cap.description))
        
        # Sort by proficiency (highest first)
        capable_agents.sort(key=lambda x: x[1], reverse=True)
        return capable_agents
    
    def assess_collaboration_need(self, agent_id: str, context: Dict[str, Any]) -> Optional[CollaborationNeed]:
        """Assess if an agent needs collaboration based on context"""
        
        # Check for trigger keywords in context
        context_str = str(context).lower()
        
        # Collect all triggers from all agents
        all_triggers = {}
        for aid, capabilities in self.capabilities.items():
            if aid == agent_id:  # Don't suggest self
                continue
            for cap in capabilities:
                for trigger in cap.triggers:
                    if trigger in context_str:
                        if aid not in all_triggers:
                            all_triggers[aid] = []
                        all_triggers[aid].append((cap.capability_type, trigger))
        
        if not all_triggers:
            return None
        
        # Determine urgency based on number of triggers
        urgency = min(1.0, len(all_triggers) * 0.3)
        
        # Get suggested agents (top 3 by trigger count)
        suggested_agents = sorted(all_triggers.keys(), 
                                 key=lambda x: len(all_triggers[x]), 
                                 reverse=True)[:3]
        
        need_types = [cap[0].value for triggers in all_triggers.values() for cap in triggers]
        primary_need = need_types[0] if need_types else "general_collaboration"
        
        return CollaborationNeed(
            requesting_agent=agent_id,
            need_type=primary_need,
            description=f"Detected {len(all_triggers)} collaboration opportunities in context",
            urgency=urgency,
            context=context,
            suggested_agents=suggested_agents
        )
    
    def suggest_collaboration_pattern(self, need: CollaborationNeed) -> Optional[str]:
        """Suggest the best collaboration pattern for a given need"""
        
        # Map needs to collaboration patterns
        pattern_mapping = {
            'anomaly_detection': 'anomaly_response',
            'symbolic_processing': 'symbolic_expansion',
            'security_validation': 'external_query',
            'network_communication': 'network_consensus',
            'creative_synthesis': 'creative_synthesis'
        }
        
        # Check if we have a direct mapping
        for need_keyword, pattern in pattern_mapping.items():
            if need_keyword in need.need_type.lower():
                return pattern
        
        # Default to creative synthesis for complex tasks
        if need.urgency > 0.7:
            return 'creative_synthesis'
        
        return 'symbolic_expansion'
    
    def record_collaboration(self, pattern: str, agents: List[str], success: bool, context: Dict[str, Any]):
        """Record collaboration history for learning"""
        self.collaboration_history.append({
            'pattern': pattern,
            'agents': agents,
            'success': success,
            'context': context,
            'timestamp': context.get('timestamp', 'unknown')
        })
        
        # Keep only last 50 collaborations
        if len(self.collaboration_history) > 50:
            self.collaboration_history = self.collaboration_history[-50:]
    
    def get_collaboration_success_rate(self, pattern: str) -> float:
        """Get success rate for a specific collaboration pattern"""
        pattern_collabs = [c for c in self.collaboration_history if c['pattern'] == pattern]
        if not pattern_collabs:
            return 0.5  # Default neutral
        
        successes = sum(1 for c in pattern_collabs if c['success'])
        return successes / len(pattern_collabs)
    
    def get_agent_capabilities(self, agent_id: str) -> List[AgentCapability]:
        """Get all capabilities for a specific agent"""
        return self.capabilities.get(agent_id, [])
    
    def get_capability_summary(self) -> Dict[str, List[str]]:
        """Get a summary of all agent capabilities"""
        summary = {}
        for agent_id, capabilities in self.capabilities.items():
            summary[agent_id] = [f"{cap.capability_type.value} ({cap.proficiency:.1%})" 
                                for cap in capabilities]
        return summary
