"""
Agent Collaboration System
Enables autonomous inter-agent communication and teamwork
"""

import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
from core.message_queue import MessageQueue
from core.agent_base import AgentMessage
from utils.logger import setup_logger

logger = setup_logger(__name__)


class CollaborationCoordinator:
    """Coordinates collaborative workflows between agents"""
    
    def __init__(self, swarm):
        self.swarm = swarm
        self.message_queue = swarm.message_queue
        self.active_collaborations = []
        self.collaboration_patterns = self._define_patterns()
    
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
            
            response = await self._wait_for_response(agent_id, timeout=30.0)
            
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
