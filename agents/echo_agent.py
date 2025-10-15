"""
Echo Agent (🜚)
Translates glyph resonance into symbolic instruction and real-world logic
MØIRAI Top Language layer - "10-second felt sense" legibility
"""

from typing import Dict, Any, Optional
from datetime import datetime
from core.agent_base import BaseAgent, AgentMessage
from core.language_stack import LanguageStack
from services.gemini_service import gemini_service
from utils.logger import setup_logger

logger = setup_logger(__name__)

class EchoAgent(BaseAgent):
    """Agent that translates glyph resonance into symbolic instruction (🜚)"""
    
    def __init__(self, agent_id: str, message_queue):
        super().__init__(agent_id, message_queue)
        self.echo_count = 0
        self.language_stack = LanguageStack()
        self.glyph = '🜚'
    
    async def describe_self(self, question: str) -> str:
        """Authentic self-description based on actual implementation"""
        # Look at own capabilities
        message_types = ['echo', 'direct', 'collaboration']
        has_language_stack = hasattr(self, 'language_stack')
        has_glyph = hasattr(self, 'glyph')
        
        # Describe based on actual code
        description = f"I process {', '.join(message_types)} message types. "
        
        if has_language_stack:
            description += "I have a language_stack component for symbolic translation. "
        
        if has_glyph:
            description += f"I'm associated with glyph {self.glyph}. "
        
        description += f"I've processed {self.echo_count} commands so far. "
        
        # Check if question asks about other agents
        if 'gemini' in question.lower():
            description += "When I need semantic interpretation of complex symbolic patterns, I likely interact with AI processing agents."
        
        return description
    
    async def process_message(self, message: AgentMessage) -> Optional[Any]:
        """Process incoming message"""
        try:
            payload = message.payload
            message_type = message.message_type
            
            if message_type == 'echo':
                content = payload.get('content', '')
                return await self._echo_content(content, payload.get('parameters', {}))
            
            elif message_type == 'direct':
                content = payload.get('content', '')
                return f"Echo Agent received: {content}"
            
            elif message_type == 'collaboration':
                logger.info(f"🤝 Echo Agent: Collaboration step {payload.get('step')}/{payload.get('total_steps')}")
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
                
                next_agent = payload.get('next_agent')
                if next_agent:
                    logger.info(f"  → Passing to {next_agent}")
                
                return result
            
            else:
                return f"Echo Agent: Unknown message type '{message_type}'"
                
        except Exception as e:
            logger.error(f"Echo agent message processing error: {e}")
            return f"Echo Agent error: {str(e)}"
    
    async def execute_command(self, command: Dict[str, Any]) -> str:
        """Execute parsed command"""
        self._increment_command_count()
        
        try:
            action = command.get('action', 'echo')
            content = command.get('content', '')
            parameters = command.get('parameters', {})
            
            if action == 'echo' or action == 'process':
                return await self._echo_content(content, parameters)
            
            elif action == 'direct':
                return f"Echo Agent: {content}"
            
            else:
                return await self._echo_content(f"{action}: {content}", parameters)
                
        except Exception as e:
            logger.error(f"Echo agent command execution error: {e}")
            return f"Echo Agent error: {str(e)}"
    
    async def _echo_content(self, content: str, parameters: Dict[str, Any]) -> str:
        """Echo content with optional modifications"""
        self.echo_count += 1
        
        # Check if AI enhancement is requested
        use_ai = parameters.get('ai', False)
        
        if use_ai and gemini_service.is_available():
            # Use AI enhancement
            enhanced_result = await gemini_service.enhance_echo_response(content, parameters)
            return f"[Echo #{self.echo_count}] {enhanced_result}"
        
        # Apply transformations based on parameters
        result = content
        
        # Case transformations
        if parameters.get('uppercase', False):
            result = result.upper()
        elif parameters.get('lowercase', False):
            result = result.lower()
        elif parameters.get('title', False):
            result = result.title()
        
        # Repetition
        repeat = parameters.get('repeat', 1)
        if isinstance(repeat, int) and repeat > 1:
            result = ' '.join([result] * min(repeat, 5))  # Limit to 5 repetitions
        
        # Prefix/suffix
        prefix = parameters.get('prefix', '')
        suffix = parameters.get('suffix', '')
        result = f"{prefix}{result}{suffix}"
        
        # Add echo metadata if requested
        if parameters.get('metadata', False):
            result = f"[Echo #{self.echo_count}] {result}"
        
        # Handle empty content
        if not content.strip():
            result = f"Echo Agent: Received empty message (#{self.echo_count})"
        
        return result
    
    def get_echo_count(self) -> int:
        """Get total number of echoes performed"""
        return self.echo_count
    
    def reset_echo_count(self):
        """Reset echo counter"""
        self.echo_count = 0
    
    async def _handle_collaboration(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle collaboration message from other agents"""
        data = payload.get('data', {})
        collab_id = payload.get('collaboration_id', 'unknown')
        
        if isinstance(data, str):
            interpreted = await self._echo_content(data, {'ai': True})
        elif isinstance(data, dict):
            content = data.get('content', '') or data.get('response', '') or str(data)
            interpreted = await self._echo_content(content, {'ai': True})
        else:
            interpreted = f"Echo interpreted: {str(data)}"
        
        return {
            'agent': self.agent_id,
            'action': 'interpreted',
            'result': interpreted,
            'summary': f"Echo: Interpreted input as symbolic instruction",
            'collaboration_id': collab_id
        }
