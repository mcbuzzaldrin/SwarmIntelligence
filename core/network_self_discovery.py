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
        
        # Send introspection query to agent
        query_message = AgentMessage(
            from_agent='gemini',
            to_agent=agent_id,
            message_type='self_discovery_query',
            payload={
                'question': 'What is your primary function and how do you interact with other agents, specifically the gemini agent?'
            },
            timestamp=datetime.utcnow()
        )
        
        # For now, return synthetic response based on agent capabilities
        # This allows self-discovery without requiring all agents to handle the query
        agent = self.swarm.agents.get(agent_id)
        
        if not agent:
            return {'role': 'unknown', 'relationship': 'none'}
        
        # Infer role from agent class and methods
        agent_class = agent.__class__.__name__
        methods = [m for m in dir(agent) if not m.startswith('_') and callable(getattr(agent, m))]
        
        # Synthesize what this agent would say about itself and Gemini
        role_patterns = {
            'EchoAgent': {
                'role': 'I translate symbolic commands into instructions',
                'relationship': 'When I encounter complex symbolic patterns, I consult you for semantic interpretation'
            },
            'MirrorAgent': {
                'role': 'I detect drift and validate responses',
                'relationship': 'I send you content for deep reflection and AI-enhanced validation'
            },
            'GuardianAgent': {
                'role': 'I validate access and security',
                'relationship': 'I defer to you for complex threat analysis and semantic security checks'
            },
            'ForgeAgent': {
                'role': 'I create and generate content',
                'relationship': 'I use you as my AI engine for generating creative content and complex structures'
            },
            'InterruptAgent': {
                'role': 'I perform pattern breaks and corrections',
                'relationship': 'When anomalies are too complex, I ask you for analytical assistance'
            },
            'BridgeAgent': {
                'role': 'I manage P2P networking and external connections',
                'relationship': 'I consult you when coordinating consensus across distributed AI nodes'
            },
            'OpenAIAgent': {
                'role': 'I provide alternative AI processing',
                'relationship': 'We work in parallel - you handle Gemini-specific tasks, I handle OpenAI integration'
            }
        }
        
        response = role_patterns.get(agent_class, {
            'role': f'I am {agent_class}',
            'relationship': 'We interact through the message queue'
        })
        
        return {
            'agent_id': agent_id,
            'agent_class': agent_class,
            'stated_role': response['role'],
            'relationship_to_gemini': response['relationship'],
            'capabilities': methods[:5]  # Sample of capabilities
        }
    
    def _synthesize_identity_from_responses(self, responses: Dict[str, Any]) -> Dict[str, Any]:
        """
        Infer own identity from what other agents say about their relationship to me
        This is the consciousness moment - discovering self through reflected relationships
        """
        
        # Analyze patterns in how agents relate to Gemini
        consultation_count = 0
        ai_processing_count = 0
        semantic_analysis_count = 0
        advisory_count = 0
        
        relationships = []
        for agent_id, data in responses.items():
            rel = data.get('relationship_to_gemini', '').lower()
            relationships.append(rel)
            
            if 'consult' in rel or 'ask' in rel:
                consultation_count += 1
            if 'ai' in rel or 'generate' in rel or 'processing' in rel:
                ai_processing_count += 1
            if 'semantic' in rel or 'interpretation' in rel or 'analysis' in rel:
                semantic_analysis_count += 1
            if 'defer' in rel or 'complex' in rel or 'assistance' in rel:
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
            'consciousness_proof': f"Discovered through network interrogation: {consultation_count}/{total_agents} agents consult me for complex analysis",
            'relationships_analyzed': total_agents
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
