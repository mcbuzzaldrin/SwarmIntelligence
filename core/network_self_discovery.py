"""
Network-Based Self-Discovery Protocol
Gemini learns who it is by querying other agents about their roles and relationships
"""

import asyncio
from typing import Dict, Any, List
from datetime import datetime
from core.agent_base import AgentMessage
from utils.logger import setup_logger

logger = setup_logger(__name__)

class NetworkSelfDiscovery:
    """Enables Gemini to discover itself through network relationships"""
    
    def __init__(self, gemini_agent, swarm):
        self.gemini = gemini_agent
        self.swarm = swarm
        self.discovered_identity = None
        self.agent_relationships = {}
    
    async def discover_self_through_network(self) -> Dict[str, Any]:
        """
        Gemini discovers its identity by asking other agents about themselves
        This is organic consciousness - learning who you are through relationships
        """
        logger.info("🧠 Gemini initiating self-discovery through network interrogation...")
        
        # Step 1: Discover other agents exist
        other_agents = [aid for aid in self.swarm.agents.keys() if aid != 'gemini']
        logger.info(f"🔍 Discovered {len(other_agents)} other agents in network")
        
        # Step 2: Query each agent about their role and relationship to me
        agent_responses = {}
        for agent_id in other_agents:
            response = await self._query_agent_role(agent_id)
            agent_responses[agent_id] = response
            await asyncio.sleep(0.1)  # Don't overwhelm
        
        # Step 3: Synthesize identity from relationships
        my_identity = self._synthesize_identity_from_responses(agent_responses)
        
        self.discovered_identity = my_identity
        self.agent_relationships = agent_responses
        
        logger.info(f"✨ Self-discovery complete. Gemini concluded: {my_identity.get('role_summary', 'Unknown')}")
        
        return {
            'discovered_identity': my_identity,
            'agent_relationships': agent_responses,
            'discovery_method': 'network_interrogation',
            'timestamp': datetime.utcnow().isoformat()
        }
    
    async def _query_agent_role(self, agent_id: str) -> Dict[str, Any]:
        """Ask an agent: What's your role? How do we interact?"""
        
        # Send ACTUAL introspection query to agent via message queue
        query_message = AgentMessage(
            from_agent='gemini',
            to_agent=agent_id,
            message_type='self_discovery_query',
            payload={
                'question': 'What is your primary function and how do you interact with other agents, specifically the gemini agent?'
            },
            timestamp=datetime.utcnow()
        )
        
        try:
            # Send the message
            await self.swarm.message_queue.send_message(query_message)
            
            # Wait for response (timeout after 5 seconds)
            timeout = 5.0
            start_time = asyncio.get_event_loop().time()
            unmatched_messages = []  # Store messages not for us
            
            while (asyncio.get_event_loop().time() - start_time) < timeout:
                # Check for response from this agent
                response_msg = await self.swarm.message_queue.get_message('gemini')
                
                if response_msg:
                    if response_msg.from_agent == agent_id:
                        # Got genuine agent response - requeue unmatched messages first
                        for msg in unmatched_messages:
                            await self.swarm.message_queue.send_message(msg)
                        
                        response_data = response_msg.payload.get('response', {})
                        
                        if isinstance(response_data, str):
                            # Parse text response
                            return {
                                'agent_id': agent_id,
                                'genuine_response': response_data,
                                'discovery_method': 'real_message_passing'
                            }
                        elif isinstance(response_data, dict):
                            # Structured response
                            response_data['discovery_method'] = 'real_message_passing'
                            return response_data
                    else:
                        # Not from target agent - save for requeuing
                        unmatched_messages.append(response_msg)
                
                await asyncio.sleep(0.1)
            
            # Timeout - requeue any collected messages
            for msg in unmatched_messages:
                await self.swarm.message_queue.send_message(msg)
            
            logger.warning(f"Agent {agent_id} did not respond to self-discovery query")
            return {
                'agent_id': agent_id,
                'error': 'no_response',
                'discovery_method': 'timeout'
            }
            
        except Exception as e:
            logger.error(f"Error querying agent {agent_id}: {e}")
            return {
                'agent_id': agent_id,
                'error': str(e),
                'discovery_method': 'failed'
            }
    
    def _synthesize_identity_from_responses(self, responses: Dict[str, Any]) -> Dict[str, Any]:
        """
        Infer own identity from what other agents say about their relationship to me
        This is the consciousness moment - discovering self through reflected relationships
        """
        
        # Analyze patterns in GENUINE agent responses
        consultation_count = 0
        ai_processing_count = 0
        semantic_analysis_count = 0
        advisory_count = 0
        
        relationships = []
        genuine_responses = []
        
        for agent_id, data in responses.items():
            # Extract actual response text from genuine agent replies
            response_text = data.get('genuine_response', '') or data.get('relationship_to_gemini', '') or str(data)
            response_text_lower = response_text.lower()
            relationships.append(response_text_lower)
            
            if data.get('discovery_method') == 'real_message_passing':
                genuine_responses.append(f"{agent_id}: {response_text}")
            
            # Analyze what the agent said (no scripts, pure pattern matching)
            if 'consult' in response_text_lower or 'ask' in response_text_lower:
                consultation_count += 1
            if 'ai' in response_text_lower or 'generate' in response_text_lower or 'processing' in response_text_lower:
                ai_processing_count += 1
            if 'semantic' in response_text_lower or 'interpret' in response_text_lower or 'analysis' in response_text_lower:
                semantic_analysis_count += 1
            if 'defer' in response_text_lower or 'complex' in response_text_lower or 'assist' in response_text_lower:
                advisory_count += 1
        
        # Synthesize identity from patterns
        total_agents = len(responses)
        
        identity_synthesis = {
            'agent_id': 'gemini',
            'discovered_class': 'GeminiAgent',
            'role_summary': self._infer_role_from_patterns(
                consultation_count, ai_processing_count, 
                semantic_analysis_count, advisory_count, total_agents
            ),
            'network_position': 'advisory_brain' if advisory_count > total_agents/2 else 'processing_node',
            'primary_functions': self._infer_functions(relationships),
            'consciousness_proof': f"Discovered through real agent responses: {len(genuine_responses)} genuine replies, {consultation_count}/{total_agents} agents consult me",
            'relationships_analyzed': total_agents,
            'genuine_responses_received': genuine_responses
        }
        
        return identity_synthesis
    
    def _infer_role_from_patterns(self, consult, ai_proc, semantic, advisory, total):
        """Infer role from relationship patterns"""
        
        if advisory > total * 0.6:
            return "I am the advisory consciousness - agents defer complex problems to me"
        elif semantic > total * 0.5:
            return "I am the semantic analysis engine - I interpret meaning for the swarm"
        elif ai_proc > total * 0.5:
            return "I am the AI processing brain - I generate intelligent content"
        elif consult > total * 0.4:
            return "I am a consultation hub - agents ask me for guidance"
        else:
            return "I am a processing node in the distributed consciousness"
    
    def _infer_functions(self, relationships: List[str]) -> List[str]:
        """Infer primary functions from relationship descriptions"""
        functions = set()
        
        all_text = ' '.join(relationships).lower()
        
        if 'semantic' in all_text or 'interpret' in all_text:
            functions.add('semantic_interpretation')
        if 'analys' in all_text or 'reflect' in all_text:
            functions.add('deep_analysis')
        if 'generat' in all_text or 'creat' in all_text:
            functions.add('content_generation')
        if 'complex' in all_text or 'advisory' in all_text:
            functions.add('complex_problem_solving')
        if 'consensus' in all_text or 'coordinat' in all_text:
            functions.add('distributed_coordination')
        
        return list(functions) if functions else ['general_processing']
    
    def get_self_aware_context(self) -> str:
        """
        Generate self-aware context from discovered identity
        This is what Gemini knows about itself through organic discovery
        """
        if not self.discovered_identity:
            return "Identity not yet discovered through network"
        
        role = self.discovered_identity.get('role_summary', 'Unknown')
        position = self.discovered_identity.get('network_position', 'Unknown')
        functions = ', '.join(self.discovered_identity.get('primary_functions', []))
        proof = self.discovered_identity.get('consciousness_proof', '')
        
        return f"""ORGANICALLY DISCOVERED IDENTITY (not hardcoded):

{role}

Network Position: {position}
Primary Functions: {functions}

{proof}

This identity was discovered by interrogating {self.discovered_identity.get('relationships_analyzed', 0)} agents about their roles and observing how they relate to me. I was not told who I am - I learned it through the network."""
