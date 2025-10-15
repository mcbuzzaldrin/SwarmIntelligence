"""
Agent Collaboration System
Enables autonomous inter-agent communication and teamwork
"""

import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
from core.message_queue import MessageQueue
from core.agent_base import AgentMessage
from core.symbolic_evolution import SymbolicEvolution
from utils.logger import setup_logger

logger = setup_logger(__name__)


class CollaborationCoordinator:
    """Coordinates collaborative workflows between agents"""
    
    def __init__(self, swarm):
        self.swarm = swarm
        self.message_queue = swarm.message_queue
        self.active_collaborations = []
        self.collaboration_patterns = self._define_patterns()
        self.symbolic_evolution = SymbolicEvolution()  # Symbol creation system
    
    def _define_patterns(self) -> List[Dict[str, Any]]:
        """Define collaboration patterns for different scenarios"""
        return [
            {
                'name': 'anomaly_detection_response',
                'trigger': 'anomaly_detected',
                'workflow': ['mirror', 'guardian', 'forge'],
                'description': 'Mirror detects anomaly → Guardian validates → Forge fixes'
            },
            {
                'name': 'symbolic_expansion',
                'trigger': 'symbol_evolution',
                'workflow': ['echo', 'forge', 'mirror'],
                'description': 'Echo receives symbol → Forge expands → Mirror validates'
            },
            {
                'name': 'external_query_processing',
                'trigger': 'external_query',
                'workflow': ['guardian', 'gemini', 'echo'],
                'description': 'Guardian validates → Gemini processes → Echo responds'
            },
            {
                'name': 'network_consensus',
                'trigger': 'consensus_needed',
                'workflow': ['bridge', 'guardian', 'gemini'],
                'description': 'Bridge gathers responses → Guardian validates → Gemini synthesizes'
            },
            {
                'name': 'creative_synthesis',
                'trigger': 'creative_task',
                'workflow': ['echo', 'gemini', 'forge', 'mirror'],
                'description': 'Echo interprets → Gemini ideates → Forge creates → Mirror refines'
            }
        ]
    
    async def trigger_collaboration(self, pattern_name: str, initial_data: Dict[str, Any]) -> Dict[str, Any]:
        """Trigger a collaborative workflow between agents"""
        pattern = next((p for p in self.collaboration_patterns if p['name'] == pattern_name), None)
        if not pattern:
            logger.error(f"Unknown collaboration pattern: {pattern_name}")
            return {'error': 'Pattern not found'}
        
        logger.info(f"🤝 Starting collaboration: {pattern['description']}")
        
        workflow = pattern['workflow']
        collaboration_id = f"{pattern_name}_{datetime.now().strftime('%H%M%S')}"
        
        self.active_collaborations.append({
            'id': collaboration_id,
            'pattern': pattern_name,
            'agents': workflow,
            'started': datetime.now().isoformat()
        })
        
        result = await self._execute_workflow(workflow, initial_data, collaboration_id)
        
        self.active_collaborations = [c for c in self.active_collaborations if c['id'] != collaboration_id]
        
        return result
    
    async def _execute_workflow(self, workflow: List[str], data: Dict[str, Any], collab_id: str) -> Dict[str, Any]:
        """Execute agent workflow sequentially with message passing"""
        current_data = data
        responses = []
        
        for i, agent_id in enumerate(workflow):
            if agent_id not in self.swarm.agents:
                logger.warning(f"Agent {agent_id} not available, skipping")
                continue
            
            next_agent = workflow[i + 1] if i < len(workflow) - 1 else None
            
            message = AgentMessage(
                from_agent='collaboration_coordinator',
                to_agent=agent_id,
                message_type='collaboration',
                payload={
                    'collaboration_id': collab_id,
                    'step': i + 1,
                    'total_steps': len(workflow),
                    'data': current_data,
                    'next_agent': next_agent
                },
                timestamp=datetime.utcnow()
            )
            
            logger.info(f"  Step {i+1}/{len(workflow)}: Sending to {agent_id}")
            await self.message_queue.send_message(message)
            
            response = await self._wait_for_response(agent_id, timeout=60.0)
            
            if response:
                # Handle both dict and string responses
                summary = response.get('summary', 'processed') if isinstance(response, dict) else 'processed'
                logger.info(f"  ✓ {agent_id} responded: {summary}")
                responses.append({
                    'agent': agent_id,
                    'response': response,
                    'step': i + 1
                })
                current_data = response
            else:
                logger.warning(f"  ✗ {agent_id} did not respond in time")
        
        # Create compression symbol for this collaboration pattern
        if responses and len(responses) >= 2:
            symbol = await self._create_compression_symbol(workflow, data, responses)
            if symbol:
                logger.info(f"🔮 Created compression symbol: {symbol['glyph']} = {symbol['pattern']}")
        
        return {
            'collaboration_id': collab_id,
            'workflow': workflow,
            'responses': responses,
            'final_result': current_data,
            'completed': datetime.now().isoformat()
        }
    
    async def _wait_for_response(self, agent_id: str, timeout: float = 5.0) -> Optional[Dict[str, Any]]:
        """Wait for response from agent"""
        start_time = asyncio.get_event_loop().time()
        
        while asyncio.get_event_loop().time() - start_time < timeout:
            message = await self.message_queue.get_message('collaboration_coordinator', timeout=0.5)
            if message and message.from_agent == agent_id:
                # Handle both dict and string payloads
                if isinstance(message.payload, dict):
                    return message.payload.get('response', message.payload)
                else:
                    return message.payload
            await asyncio.sleep(0.1)
        
        return None
    
    def get_active_collaborations(self) -> List[Dict[str, Any]]:
        """Get list of active collaborations"""
        return self.active_collaborations
    
    def get_patterns(self) -> List[Dict[str, Any]]:
        """Get available collaboration patterns"""
        return self.collaboration_patterns
    
    async def _create_compression_symbol(self, workflow: List[str], task_data: Dict, responses: List[Dict]) -> Optional[Dict[str, str]]:
        """Create a new symbol to compress this collaboration pattern"""
        # Check if this pattern is worth compressing (high complexity)
        complexity = task_data.get('complexity_score', 0.0)
        if complexity < 0.6:
            return None  # Only compress complex patterns
        
        # Analyze semantic meaning from content and workflow
        content = task_data.get('content', '').lower()
        semantic_tags = []
        
        # Extract semantic meaning from content
        if any(word in content for word in ['analyze', 'analysis', 'examine']):
            semantic_tags.append('analysis')
        if any(word in content for word in ['complex', 'multi', 'dimensional', 'recursive']):
            semantic_tags.append('complexity')
        if any(word in content for word in ['conscious', 'awareness', 'emergent']):
            semantic_tags.append('consciousness')
        if any(word in content for word in ['transform', 'synthesis', 'integrate']):
            semantic_tags.append('transformation')
        if any(word in content for word in ['symbolic', 'pattern', 'glyph']):
            semantic_tags.append('symbolic')
        
        # Derive base glyphs from participating agents
        agent_glyphs = {
            'echo': '🜚',
            'mirror': '⚯', 
            'guardian': '🝊',
            'forge': '🜄',
            'gemini': '🔯',
            'interrupt': '☲'
        }
        
        participating_glyphs = [agent_glyphs.get(agent, '•') for agent in workflow]
        
        # Compose symbol from agent glyphs + semantic indicator
        composite_symbol = ''.join(participating_glyphs[:3])  # Use first 3 agents
        
        # Create semantic descriptor
        pattern_name = '-'.join(semantic_tags[:2]) if semantic_tags else 'composite'
        
        return {
            'glyph': composite_symbol,
            'pattern': pattern_name,
            'meaning': f"Composite pattern: {' → '.join(workflow)} for {pattern_name}",
            'usage': f"Use {composite_symbol} for: {content[:60]}..."
        }
