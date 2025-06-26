"""
Gemini Agent
Direct interface to Google Gemini AI for advanced text processing
"""

from typing import Dict, Any, Optional
from core.agent_base import BaseAgent, AgentMessage
from services.gemini_service import gemini_service
from utils.logger import setup_logger

logger = setup_logger(__name__)

class GeminiAgent(BaseAgent):
    """Agent that provides direct access to Gemini AI capabilities"""
    
    def __init__(self, agent_id: str, message_queue):
        super().__init__(agent_id, message_queue)
        self.query_count = 0
    
    async def process_message(self, message: AgentMessage) -> Optional[str]:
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
            
            elif action == 'direct':
                return await self._process_ai_query(content, parameters)
            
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
                
                response = gemini_service.client.models.generate_content(
                    model=gemini_service.model,
                    contents=[
                        types.Content(role="user", parts=[types.Part(text=content)])
                    ]
                )
                
                if response.text:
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
            
            response = gemini_service.client.models.generate_content(
                model=gemini_service.pro_model,
                contents=[
                    types.Content(role="user", parts=[types.Part(text=message)])
                ],
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt
                )
            )
            
            if response.text:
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
        return gemini_service.get_service_status()