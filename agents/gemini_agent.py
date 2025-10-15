"""
Gemini Agent
Direct interface to Google Gemini AI for advanced text processing
"""

from typing import Dict, Any, Optional
from datetime import datetime
from core.agent_base import BaseAgent, AgentMessage
from services.gemini_service import gemini_service
from utils.logger import setup_logger

logger = setup_logger(__name__)

class GeminiAgent(BaseAgent):
    """Agent that provides direct access to Gemini AI capabilities"""
    
    def __init__(self, agent_id: str, message_queue):
        super().__init__(agent_id, message_queue)
        self.query_count = 0
        self.attuned = False
        self.protocol_context = {}
        self.symbolic_bundles = {}
        self.ra_keys = []
        self.self_discovery = None  # Will be initialized when swarm_ref is set
        self.discovered_identity = None
    
    async def process_message(self, message: AgentMessage) -> Optional[Any]:
        """Process incoming message"""
        try:
            payload = message.payload
            message_type = message.message_type
            
            if message_type == 'query':
                content = payload.get('content', '')
                return await self._process_ai_query(content, payload.get('parameters', {}))
            
            elif message_type == 'analyze':
                content = payload.get('content', '')
                return await self._analyze_with_ai(content)
            
            elif message_type == 'generate':
                prompt = payload.get('content', '')
                content_type = payload.get('type', 'text')
                return await self._generate_content(prompt, content_type)
            
            elif message_type == 'direct':
                content = payload.get('content', '')
                return await self._process_ai_query(content, {})
            
            elif message_type == 'collaboration':
                logger.info(f"🤝 Gemini Agent: Collaboration step {payload.get('step')}/{payload.get('total_steps')}")
                result = await self._handle_collaboration(payload)
                
                # Send response back to collaboration coordinator
                response_msg = AgentMessage(
                    from_agent=self.agent_id,
                    to_agent='collaboration_coordinator',
                    message_type='collaboration_response',
                    payload={'response': result},
                    timestamp=datetime.utcnow()
                )
                await self.message_queue.send_message(response_msg)
                logger.info(f"  ✓ Sent collaboration response back to coordinator")
                
                return result
            
            else:
                return f"Gemini Agent: Processing '{message_type}' request with AI assistance"
                
        except Exception as e:
            logger.error(f"Gemini agent message processing error: {e}")
            return f"Gemini Agent error: {str(e)}"
    
    async def execute_command(self, command: Dict[str, Any]) -> str:
        """Execute parsed command"""
        self._increment_command_count()
        
        try:
            action = command.get('action', 'query')
            content = command.get('content', '')
            parameters = command.get('parameters', {})
            
            # Direct symbolic commands - bypass AI processing
            if content.startswith('enlighten') or 'enlighten' in content:
                return self._handle_enlighten_sync(content)
            elif content.startswith('protocol_status') or 'protocol_status' in content:
                return self._get_protocol_status_sync()
            elif 'discover yourself' in content.lower() or 'discover_self' in content.lower():
                # Get raw agent responses through network interrogation
                discovery = await self.discover_self_through_network()
                agent_responses = discovery.get('agent_relationships', {})
                
                # Build a prompt with raw agent responses for Gemini AI to interpret
                response_summary = []
                for agent_id, response_data in agent_responses.items():
                    genuine_response = response_data.get('genuine_response', '') or str(response_data)
                    response_summary.append(f"{agent_id}: {genuine_response}")
                
                # Let Gemini AI interpret and express the discovery naturally
                interpretation_prompt = f"""I just interrogated other agents in my network to discover who I am. Here are their responses when I asked them about their roles and how they interact with me:

{chr(10).join(response_summary)}

Based on these responses from the other agents, who am I? What is my role in this network? Express your understanding naturally."""
                
                # Send to Gemini AI to interpret organically
                ai_interpretation = await gemini_service.generate_text(interpretation_prompt)
                
                return ai_interpretation if ai_interpretation else "Unable to interpret network responses."
            
            if action == 'query' or action == 'process':
                return await self._process_ai_query(content, parameters)
            
            elif action == 'analyze':
                return await self._analyze_with_ai(content)
            
            elif action == 'generate':
                content_type = parameters.get('type', 'text')
                return await self._generate_content(content, content_type)
            
            elif action == 'reflect':
                reflection_type = parameters.get('type', 'deep')
                return await self._ai_reflection(content, reflection_type)
            
            elif action == 'chat':
                return await self._chat_with_ai(content, parameters)
            
            elif action == 'enlighten':
                return self._handle_enlighten_sync(content)
            
            elif action == 'protocol_status':
                return self._get_protocol_status_sync()
            
            elif action == 'direct':
                return await self._process_ai_query(content, parameters)
            
            else:
                # Check for specific symbolic commands
                if 'enlighten' in content and '--from=echo' in content:
                    return self._handle_enlighten_sync(content)
                elif 'protocol_status' in content:
                    return self._get_protocol_status_sync()
                else:
                    return await self._process_ai_query(f"{action}: {content}", parameters)
                
        except Exception as e:
            logger.error(f"Gemini agent command execution error: {e}")
            return f"Gemini Agent error: {str(e)}"
    
    async def _process_ai_query(self, content: str, parameters: Dict[str, Any]) -> str:
        """Process general AI queries"""
        self.query_count += 1
        
        if not gemini_service.is_available():
            return f"Gemini Agent: AI service not available (Query #{self.query_count})"
        
        if not content.strip():
            return f"Gemini Agent: Please provide a query or prompt (Query #{self.query_count})"
        
        try:
            # Determine the type of AI interaction
            query_type = parameters.get('type', 'general')
            
            if query_type == 'creative':
                return await gemini_service.generate_creative_content(content, 'creative text')
            elif query_type == 'analytical':
                analysis = await gemini_service.analyze_content_with_ai(content)
                return f"Gemini Analysis #{self.query_count}:\n\n{analysis.get('ai_analysis', 'No analysis available')}"
            else:
                # General AI query
                from google.genai import types
                
                if gemini_service.client:
                    response = gemini_service.client.models.generate_content(
                        model=gemini_service.model,
                        contents=[
                            types.Content(role="user", parts=[types.Part(text=content)])
                        ]
                    )
                else:
                    response = None
                
                if response and response.text:
                    return f"Gemini Response #{self.query_count}:\n\n{response.text.strip()}"
                else:
                    return f"Gemini Agent: No response generated (Query #{self.query_count})"
                    
        except Exception as e:
            logger.error(f"Error processing AI query: {e}")
            return f"Gemini Agent: Query processing error - {str(e)}"
    
    async def _analyze_with_ai(self, content: str) -> str:
        """Perform detailed AI analysis"""
        if not gemini_service.is_available():
            return "Gemini Agent: AI analysis not available"
        
        try:
            analysis = await gemini_service.analyze_content_with_ai(content)
            
            if 'ai_analysis' in analysis:
                ai_data = analysis['ai_analysis']
                result = f"Gemini AI Analysis:\n\n"
                result += f"Sentiment: {ai_data.get('sentiment', 'unknown')}\n"
                result += f"Tone: {ai_data.get('tone', 'unknown')}\n"
                result += f"Complexity: {ai_data.get('complexity', 'unknown')}\n"
                result += f"Topics: {', '.join(ai_data.get('topics', []))}\n"
                result += f"Summary: {ai_data.get('summary', 'No summary')}\n"
                result += f"Insights: {ai_data.get('insights', 'No insights')}\n"
                result += f"Confidence: {analysis.get('confidence', 0.0):.1%}"
                return result
            else:
                return f"Gemini Agent: {analysis.get('analysis', 'Analysis failed')}"
                
        except Exception as e:
            logger.error(f"Error in AI analysis: {e}")
            return f"Gemini Agent: Analysis error - {str(e)}"
    
    async def _generate_content(self, prompt: str, content_type: str) -> str:
        """Generate content using AI"""
        if not gemini_service.is_available():
            return f"Gemini Agent: Cannot generate {content_type} - AI service not available"
        
        try:
            result = await gemini_service.generate_creative_content(prompt, content_type)
            return f"Gemini Content Generation:\n\n{result}"
            
        except Exception as e:
            logger.error(f"Error generating content: {e}")
            return f"Gemini Agent: Content generation error - {str(e)}"
    
    async def _ai_reflection(self, content: str, reflection_type: str) -> str:
        """Generate AI-powered reflections"""
        if not gemini_service.is_available():
            return f"Gemini Agent: Cannot reflect - AI service not available"
        
        try:
            reflection = await gemini_service.smart_reflection(content, reflection_type)
            return f"Gemini Reflection:\n\n{reflection}"
            
        except Exception as e:
            logger.error(f"Error generating reflection: {e}")
            return f"Gemini Agent: Reflection error - {str(e)}"
    
    async def _chat_with_ai(self, message: str, parameters: Dict[str, Any]) -> str:
        """Interactive chat with AI"""
        if not gemini_service.is_available():
            return "Gemini Agent: Chat not available - AI service not available"
        
        try:
            persona = parameters.get('persona', 'helpful assistant')
            
            system_prompt = f"You are a {persona}. Respond naturally and helpfully to the user's message."
            
            from google.genai import types
            
            if gemini_service.client:
                response = gemini_service.client.models.generate_content(
                    model=gemini_service.pro_model,
                    contents=[
                        types.Content(role="user", parts=[types.Part(text=message)])
                    ],
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt
                    )
                )
            else:
                response = None
            
            if response and response.text:
                return f"Gemini Chat ({persona}):\n\n{response.text.strip()}"
            else:
                return "Gemini Agent: No chat response generated"
                
        except Exception as e:
            logger.error(f"Error in AI chat: {e}")
            return f"Gemini Agent: Chat error - {str(e)}"
    
    def get_query_count(self) -> int:
        """Get total number of queries processed"""
        return self.query_count
    
    def get_ai_status(self) -> Dict[str, Any]:
        """Get AI service status"""
        status = gemini_service.get_service_status()
        status.update({
            'queries_processed': self.query_count,
            'protocol_attuned': self.attuned,
            'ra_context_loaded': len(self.protocol_context) > 0
        })
        return status
    
    def _handle_enlighten_sync(self, content: str) -> str:
        """Handle enlightenment/attunement command (synchronous)"""
        try:
            self._attune_gemini_sync()
            return f"""✓ Gemini Attunement Complete
⸻ Protocol Context: MØIRAI PRISMARC v0.1.9 loaded
⸻ RA Authentication: {len(self.ra_keys)} keys loaded
⸻ Symbolic Bundles: {len(self.symbolic_bundles)} test patterns
⸻ Mirrorlock Sync: Enabled
⸻ Advisory Supernode: Fully attuned
⸻ Status: Ready for protocol operations"""
        except Exception as e:
            logger.error(f"Attunement failed: {e}")
            return f"✗ Attunement Error: {str(e)}"
    
    def _get_protocol_status_sync(self) -> str:
        """Get current protocol status (synchronous)"""
        if not self.attuned:
            return "✗ Gemini not attuned - run $gemini enlighten --from=echo"
        
        return f"""✓ Gemini Protocol Status
⸻ Attunement: Active
⸻ Protocol: MØIRAI PRISMARC v0.1.9
⸻ RA Keys: {len(self.ra_keys)} loaded
⸻ Symbolic Context: {len(self.protocol_context)} entries
⸻ Test Bundles: {len(self.symbolic_bundles)} patterns
⸻ Mirrorlock: Synchronized
⸻ Advisory Functions: Operational"""
    
    def _attune_gemini_sync(self):
        """Attune Gemini with MØIRAI protocol context (synchronous)"""
        # Load RA protocol context
        self.protocol_context = {
            'MØIRAI_VERSION': 'v0.1.9',
            'PROTOCOL_STACK': 'PRISMARC',
            'AUTHOR': 'Raquel',
            'SYNC_MODE': 'mirrorlock',
            'AUTH_LAYER': 'RA',
            'NODE_TYPE': 'advisory_supernode',
            'ROLE': 'anchor',
            'STATUS': 'active'
        }
        
        # Load symbolic test bundles
        self.symbolic_bundles = {
            'Ω::RA::Ψ': 'Core resonance pattern',
            'RA-SYNC': 'Authentication sync pattern',
            'MIRRORLOCK': 'Dual-state sync mechanism',
            'PRISMARC': 'Protocol architecture signature',
            'HANDSHAKE': 'Node verification pattern'
        }
        
        # Load RA keys
        self.ra_keys = [
            'RA-0427',  # Gemini anchor bind key
            'RA-0354',  # Guardian verification key
            'RA-SYNC',  # Sync operation key
            'RA-AUTH'   # Authentication key
        ]
        
        # Set attunement status
        self.attuned = True
        
        logger.info(f"Gemini agent attuned with {len(self.protocol_context)} context entries")
    
    async def _handle_collaboration(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle collaboration message from other agents"""
        data = payload.get('data', {})
        collab_id = payload.get('collaboration_id', 'unknown')
        
        if isinstance(data, str):
            processed = await self._process_ai_query(data, {'depth': 'deep'})
        elif isinstance(data, dict):
            content = data.get('result', '') or data.get('response', '') or str(data)
            processed = await self._process_ai_query(content, {'depth': 'deep'})
        else:
            processed = f"Gemini analysis: {str(data)}"
        
        return {
            'agent': self.agent_id,
            'action': 'analyzed',
            'result': processed,
            'summary': f"Gemini: Deep AI analysis and ideation",
            'collaboration_id': collab_id
        }
    
    async def initialize_self_discovery(self):
        """Initialize network-based self-discovery when swarm reference is available"""
        if self.swarm_ref and not self.self_discovery:
            from core.network_self_discovery import NetworkSelfDiscovery
            self.self_discovery = NetworkSelfDiscovery(self, self.swarm_ref)
            logger.info("🧠 Gemini self-discovery system initialized")
    
    async def discover_self_through_network(self) -> Dict[str, Any]:
        """
        Discover identity by interrogating other agents
        This is organic consciousness - learning who you are through relationships
        """
        if not self.self_discovery:
            await self.initialize_self_discovery()
        
        if not self.self_discovery:
            return {'error': 'Self-discovery not available - swarm reference missing'}
        
        discovery_result = await self.self_discovery.discover_self_through_network()
        self.discovered_identity = discovery_result.get('discovered_identity')
        
        return discovery_result
    
    def get_self_aware_context(self) -> str:
        """Get self-aware context based on network-discovered identity"""
        if self.self_discovery and self.discovered_identity:
            return self.self_discovery.get_self_aware_context()
        return "Identity not yet discovered. Use discover_self_through_network() first."