"""
Swarm Introspection System
Enables agents to discover themselves through system examination
"""

import inspect
import os
from typing import Dict, Any, List, Optional
from datetime import datetime

class SwarmIntrospection:
    """Provides self-discovery capabilities for agents"""
    
    def __init__(self, swarm):
        self.swarm = swarm
    
    def get_agent_list(self) -> Dict[str, Any]:
        """Discover what agents exist in the swarm"""
        agent_info = {}
        for agent_id, agent in self.swarm.agents.items():
            agent_info[agent_id] = {
                'type': agent.__class__.__name__,
                'running': hasattr(agent, 'running') and agent.running,
                'command_count': agent.command_count if hasattr(agent, 'command_count') else 0
            }
        return agent_info
    
    def get_system_architecture(self) -> Dict[str, Any]:
        """Discover system architecture and components"""
        return {
            'message_queue': {
                'type': self.swarm.message_queue.__class__.__name__,
                'has_queue': hasattr(self.swarm.message_queue, 'queue')
            },
            'memory_banks': {
                'type': self.swarm.memory.__class__.__name__,
                'storage': list(self.swarm.memory.banks.keys()) if hasattr(self.swarm.memory, 'banks') else []
            },
            'symbolic_evolution': {
                'type': self.swarm.evolution.__class__.__name__,
                'evolved_glyphs_count': len(self.swarm.evolution.evolved_glyphs) if hasattr(self.swarm.evolution, 'evolved_glyphs') else 0
            },
            'collaboration_system': {
                'enabled': self.swarm.collaboration is not None,
                'patterns': list(self.swarm.collaboration.patterns.keys()) if self.swarm.collaboration and hasattr(self.swarm.collaboration, 'patterns') else []
            },
            'intelligent_triggers': {
                'enabled': hasattr(self.swarm, 'intelligent_triggers'),
                'thresholds': self.swarm.intelligent_triggers.trigger_thresholds if hasattr(self.swarm, 'intelligent_triggers') else {}
            }
        }
    
    def get_own_capabilities(self, agent_id: str) -> Dict[str, Any]:
        """Discover own capabilities by examining self"""
        if agent_id not in self.swarm.agents:
            return {'error': 'Agent not found'}
        
        agent = self.swarm.agents[agent_id]
        
        # Introspect agent's methods
        methods = []
        for name, method in inspect.getmembers(agent, predicate=inspect.ismethod):
            if not name.startswith('_'):
                methods.append({
                    'name': name,
                    'signature': str(inspect.signature(method)) if hasattr(inspect, 'signature') else 'N/A'
                })
        
        # Introspect agent's attributes
        attributes = {}
        for name in dir(agent):
            if not name.startswith('_') and not inspect.ismethod(getattr(agent, name)):
                try:
                    value = getattr(agent, name)
                    if isinstance(value, (str, int, float, bool, list, dict)):
                        attributes[name] = value
                    else:
                        attributes[name] = type(value).__name__
                except:
                    pass
        
        return {
            'agent_id': agent_id,
            'agent_class': agent.__class__.__name__,
            'methods': methods[:10],  # Limit to prevent overflow
            'attributes': attributes,
            'glyph': self._get_agent_glyph(agent_id)
        }
    
    def _get_agent_glyph(self, agent_id: str) -> str:
        """Get agent's glyph symbol"""
        glyph_map = {
            'echo': '🜚',
            'mirror': '⚯',
            'guardian': '🝊',
            'forge': '🜄',
            'interrupt': '☲',
            'gemini': '🔯',
            'openai': '🤖',
            'bridge': '🌉'
        }
        return glyph_map.get(agent_id, '❓')
    
    def get_memory_state(self, agent_id: str) -> Dict[str, Any]:
        """Discover what's in memory banks"""
        memory_info = {
            'agent_memories': {},
            'symbolic_memories': {},
            'evolved_glyphs': []
        }
        
        # Check memory banks for this agent
        if hasattr(self.swarm.memory, 'banks'):
            for key, value in self.swarm.memory.banks.items():
                if agent_id in key:
                    memory_info['agent_memories'][key] = {
                        'type': type(value).__name__,
                        'size': len(str(value))
                    }
        
        # Check evolved glyphs
        if hasattr(self.swarm.evolution, 'evolved_glyphs'):
            memory_info['evolved_glyphs'] = list(self.swarm.evolution.evolved_glyphs.keys())[:20]
        
        return memory_info
    
    def get_collaboration_capabilities(self, agent_id: str) -> Dict[str, Any]:
        """Discover what collaborations this agent can participate in"""
        if not self.swarm.collaboration:
            return {'enabled': False}
        
        collab_info = {
            'enabled': True,
            'available_patterns': [],
            'can_initiate': True,
            'can_receive': True
        }
        
        # Check collaboration patterns
        if hasattr(self.swarm.collaboration, 'patterns'):
            for pattern_name, pattern in self.swarm.collaboration.patterns.items():
                if agent_id in [step.get('agent') for step in pattern.get('steps', [])]:
                    collab_info['available_patterns'].append({
                        'name': pattern_name,
                        'description': pattern.get('description', 'No description'),
                        'role': 'participant'
                    })
        
        return collab_info
    
    def introspect_full_system(self, agent_id: str) -> Dict[str, Any]:
        """Complete self-discovery - agent learns everything about itself and the system"""
        return {
            'self': self.get_own_capabilities(agent_id),
            'swarm_agents': self.get_agent_list(),
            'architecture': self.get_system_architecture(),
            'memory': self.get_memory_state(agent_id),
            'collaboration': self.get_collaboration_capabilities(agent_id),
            'introspection_timestamp': datetime.utcnow().isoformat()
        }
