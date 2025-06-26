"""
Echo Agent (🜚)
Translates glyph resonance into symbolic instruction and real-world logic
MØIRAI Top Language layer - "10-second felt sense" legibility
"""

from typing import Dict, Any, Optional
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
    
    async def process_message(self, message: AgentMessage) -> Optional[str]:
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
