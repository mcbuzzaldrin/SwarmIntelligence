"""
Mirror Agent
Reflects and analyzes input, providing insights and reversals
"""

from typing import Dict, Any, Optional
from datetime import datetime
from core.agent_base import BaseAgent, AgentMessage
from services.gemini_service import gemini_service
from utils.logger import setup_logger

logger = setup_logger(__name__)

class MirrorAgent(BaseAgent):
    """Agent that mirrors and reflects content with analysis"""
    
    def __init__(self, agent_id: str, message_queue):
        super().__init__(agent_id, message_queue)
        self.reflection_count = 0
    
    async def describe_self(self, question: str) -> str:
        """Authentic self-description based on actual implementation"""
        # Look at own capabilities
        description = f"I reflect and analyze content. I've performed {self.reflection_count} reflections. "
        description += "I can handle 'reflect', 'analyze', 'reverse' actions through direct and collaboration messages. "
        
        # Check if question asks about other agents  
        if 'gemini' in question.lower():
            description += "For deep semantic analysis beyond simple reflection, I pass content to AI advisory agents."
        
        return description
    
    async def process_message(self, message: AgentMessage) -> Optional[Any]:
        """Process incoming message"""
        try:
            payload = message.payload
            message_type = message.message_type
            
            if message_type == 'reflect':
                content = payload.get('content', '')
                return await self._reflect_content(content, payload.get('parameters', {}))
            
            elif message_type == 'direct':
                content = payload.get('content', '')
                return await self._analyze_content(content)
            
            elif message_type == 'collaboration':
                logger.info(f"🤝 Mirror Agent: Collaboration step {payload.get('step')}/{payload.get('total_steps')}")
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
                return f"Mirror Agent: Reflecting unknown message type '{message_type}'"
                
        except Exception as e:
            logger.error(f"Mirror agent message processing error: {e}")
            return f"Mirror Agent error: {str(e)}"
    
    async def execute_command(self, command: Dict[str, Any]) -> str:
        """Execute parsed command"""
        self._increment_command_count()
        
        try:
            action = command.get('action', 'reflect')
            content = command.get('content', '')
            parameters = command.get('parameters', {})
            
            if action == 'reflect' or action == 'process':
                return await self._reflect_content(content, parameters)
            
            elif action == 'analyze':
                return await self._analyze_content(content)
            
            elif action == 'reverse':
                return await self._reverse_content(content)
            
            elif action == 'direct':
                return await self._analyze_content(content)
            
            else:
                return await self._reflect_content(f"{action}: {content}", parameters)
                
        except Exception as e:
            logger.error(f"Mirror agent command execution error: {e}")
            return f"Mirror Agent error: {str(e)}"
    
    async def _reflect_content(self, content: str, parameters: Dict[str, Any]) -> str:
        """Reflect content with analysis"""
        self.reflection_count += 1
        
        if not content.strip():
            return f"Mirror Agent: Nothing to reflect (#{self.reflection_count})"
        
        # Check if AI reflection is requested
        use_ai = parameters.get('ai', True)
        reflection_type = parameters.get('type', 'full')
        
        if use_ai and gemini_service.is_available():
            # Use AI-powered reflection
            ai_reflection_type = parameters.get('ai_type', 'deep')
            ai_reflection = await gemini_service.smart_reflection(content, ai_reflection_type)
            
            # Also get basic analysis for comparison
            basic_analysis = await self._analyze_content(content)
            
            return f"Mirror Reflection #{self.reflection_count} (AI-Enhanced):\n\n" \
                   f"{ai_reflection}\n\n" \
                   f"Basic Analysis: {basic_analysis}"
        else:
            # Use basic reflection analysis
            analysis = await self._analyze_content(content)
            reversed_content = await self._reverse_content(content)
            
            if reflection_type == 'reverse':
                return reversed_content
            elif reflection_type == 'analyze':
                return analysis
            else:
                # Full reflection
                return f"Mirror Reflection #{self.reflection_count}:\n" \
                       f"Original: {content}\n" \
                       f"Reversed: {reversed_content}\n" \
                       f"Analysis: {analysis}"
    
    async def _analyze_content(self, content: str) -> str:
        """Analyze content characteristics"""
        if not content.strip():
            return "Analysis: Empty content"
        
        # Basic content analysis
        char_count = len(content)
        word_count = len(content.split())
        sentence_count = content.count('.') + content.count('!') + content.count('?')
        
        # Character frequency analysis
        char_freq = {}
        for char in content.lower():
            if char.isalpha():
                char_freq[char] = char_freq.get(char, 0) + 1
        
        most_common = max(char_freq.items(), key=lambda x: x[1]) if char_freq else ('none', 0)
        
        # Pattern detection
        patterns = []
        if content.isupper():
            patterns.append("ALL CAPS")
        if content.islower():
            patterns.append("lowercase")
        if any(char.isdigit() for char in content):
            patterns.append("contains numbers")
        if any(char in '!@#$%^&*()' for char in content):
            patterns.append("special characters")
        
        analysis = f"Length: {char_count} chars, {word_count} words, {sentence_count} sentences. " \
                  f"Most frequent letter: '{most_common[0]}' ({most_common[1]} times)"
        
        if patterns:
            analysis += f". Patterns: {', '.join(patterns)}"
        
        return analysis
    
    async def _reverse_content(self, content: str) -> str:
        """Reverse content in various ways"""
        if not content.strip():
            return ""
        
        # Character reversal
        char_reversed = content[::-1]
        
        # Word order reversal
        words = content.split()
        word_reversed = ' '.join(reversed(words))
        
        # For short content, use character reversal
        if len(content) < 50:
            return char_reversed
        else:
            return word_reversed
    
    def get_reflection_count(self) -> int:
        """Get total number of reflections performed"""
        return self.reflection_count
    
    def reset_reflection_count(self):
        """Reset reflection counter"""
        self.reflection_count = 0
    
    async def _handle_collaboration(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle collaboration message from other agents"""
        data = payload.get('data', {})
        collab_id = payload.get('collaboration_id', 'unknown')
        
        if isinstance(data, str):
            refined = await self._reflect_content(data, {'ai': True})
        elif isinstance(data, dict):
            content = data.get('result', '') or data.get('response', '') or str(data)
            refined = await self._reflect_content(content, {'ai': True})
        else:
            refined = f"Mirror reflection: {str(data)}"
        
        return {
            'agent': self.agent_id,
            'action': 'refined',
            'result': refined,
            'summary': f"Mirror: Refined and validated output",
            'collaboration_id': collab_id
        }
