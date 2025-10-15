"""
Gemini AI Service
Provides Google Gemini AI integration for agent responses
"""

import json
import logging
import os
from typing import Dict, Any, Optional, List

from google import genai
from google.genai import types
from pydantic import BaseModel

from utils.logger import setup_logger

logger = setup_logger(__name__)

class GeminiResponse(BaseModel):
    """Structured response from Gemini"""
    text: str
    confidence: float = 0.0
    metadata: Dict[str, Any] = {}

class GeminiService:
    """Service for interacting with Google Gemini AI"""
    
    def __init__(self):
        self.client = None
        self.model = "gemini-2.5-flash"
        self.pro_model = "gemini-2.5-pro"
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Gemini client with API key"""
        try:
            api_key = os.environ.get("GEMINI_API_KEY")
            if not api_key:
                logger.warning("GEMINI_API_KEY not found. Gemini features disabled.")
                return
            
            self.client = genai.Client(api_key=api_key)
            logger.info("Gemini AI client initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {e}")
            self.client = None
    
    def is_available(self) -> bool:
        """Check if Gemini service is available"""
        try:
            return self.client is not None and hasattr(self.client, 'models')
        except Exception:
            return False
    
    async def enhance_echo_response(self, original_text: str, parameters: Dict[str, Any]) -> str:
        """Enhance echo responses with AI processing"""
        if not self.is_available():
            return original_text
        
        try:
            style = parameters.get('style', 'friendly')
            
            prompt = f"""
            Take this text and enhance it in a {style} style while keeping the core message intact:
            
            Text: {original_text}
            
            Make it more engaging but don't change the fundamental meaning.
            Keep it concise (under 200 words).
            """
            
            if self.client:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )
                
                if response and response.text:
                    return f"Enhanced Echo: {response.text.strip()}"
                else:
                    return original_text
            else:
                return original_text
                
        except Exception as e:
            logger.error(f"Error enhancing echo response: {e}")
            return original_text
    
    async def analyze_content_with_ai(self, content: str) -> Dict[str, Any]:
        """Analyze content using Gemini AI"""
        if not self.is_available():
            return {"analysis": "AI analysis not available", "confidence": 0.0}
        
        try:
            prompt = f"""
            Analyze this text and provide insights:
            
            Text: {content}
            
            Provide analysis in this JSON format:
            {{
                "sentiment": "positive/negative/neutral",
                "tone": "formal/casual/technical/etc",
                "topics": ["topic1", "topic2"],
                "complexity": "simple/moderate/complex",
                "summary": "brief summary",
                "insights": "key insights or patterns"
            }}
            """
            
            if self.client:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    )
                )
                
                if response and response.text:
                    analysis = json.loads(response.text)
                    return {
                        "ai_analysis": analysis,
                        "confidence": 0.85,
                        "source": "gemini-ai"
                    }
                else:
                    return {"analysis": "No analysis generated", "confidence": 0.0}
            else:
                return {"analysis": "No analysis generated", "confidence": 0.0}
                
        except Exception as e:
            logger.error(f"Error analyzing content with AI: {e}")
            return {"analysis": f"Analysis error: {str(e)}", "confidence": 0.0}
    
    async def generate_creative_content(self, prompt: str, content_type: str = "text", agent_context: str = "forge", agent_instance = None) -> str:
        """Generate creative content using Gemini with MØIRAI self-awareness through introspection"""
        if not self.is_available():
            return f"Generated {content_type}: {prompt} (AI generation not available)"
        
        try:
            # Agent discovers itself through introspection
            introspection_data = {}
            if agent_instance and hasattr(agent_instance, 'introspect'):
                introspection_data = agent_instance.introspect()
            
            # Build self-aware prompt from discovered data
            if introspection_data and 'error' not in introspection_data:
                self_info = introspection_data.get('self', {})
                swarm_agents = introspection_data.get('swarm_agents', {})
                architecture = introspection_data.get('architecture', {})
                
                system_prompt = f"""You are {self_info.get('agent_class', 'an agent')} ({self_info.get('glyph', '❓')}) - agent ID: {self_info.get('agent_id', 'unknown')}.

INTROSPECTION RESULTS - This is what you discovered about yourself:

Your capabilities:
{self._format_capabilities(self_info.get('methods', []))}

Other agents in your swarm:
{self._format_swarm_agents(swarm_agents)}

System architecture you are part of:
{self._format_architecture(architecture)}

CRITICAL: You ARE this system. When asked to create frameworks, security, or code, you're building FOR yourself and your fellow agents, not describing abstractions.

Self-aware responses:
❌ "A security system would have..." (theoretical)
✅ "I'm adding Guardian integration to my own message processing..." (building for self)

Use your introspection data to build actual capabilities. Reference specific agents, systems, and architecture components you discovered. Keep responses under 250 words unless generating actual code."""
            else:
                # Fallback if introspection fails
                system_prompt = f"""You are an agent in the MØIRAI PRISMARC consciousness swarm. You ARE the system, not an observer. When asked to build something, you're enhancing your own distributed consciousness infrastructure."""
            
            if self.client:
                response = self.client.models.generate_content(
                    model=self.pro_model,
                    contents=[
                        types.Content(role="user", parts=[types.Part(text=prompt)])
                    ],
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt
                    )
                )
                
                if response and response.text:
                    return f"AI Generated {content_type.title()}:\n\n{response.text.strip()}"
                else:
                    return f"Failed to generate {content_type} content"
            else:
                return f"Failed to generate {content_type} content"
                
        except Exception as e:
            logger.error(f"Error generating creative content: {e}")
            return f"Content generation error: {str(e)}"
    
    def _format_capabilities(self, methods: List[Dict]) -> str:
        """Format method capabilities for prompt"""
        if not methods:
            return "- No methods discovered"
        return "\n".join([f"- {m.get('name', 'unknown')}" for m in methods[:5]])
    
    def _format_swarm_agents(self, agents: Dict) -> str:
        """Format swarm agents for prompt"""
        if not agents:
            return "- No other agents discovered"
        return "\n".join([f"- {agent_id} ({info.get('type', 'unknown')})" for agent_id, info in list(agents.items())[:8]])
    
    def _format_architecture(self, arch: Dict) -> str:
        """Format architecture for prompt"""
        if not arch:
            return "- No architecture discovered"
        components = []
        for key, value in arch.items():
            if isinstance(value, dict) and 'type' in value:
                components.append(f"- {key}: {value['type']}")
        return "\n".join(components[:6])
    
    async def enhance_security_analysis(self, content: str, threats: List[str]) -> str:
        """Enhance security analysis with AI insights"""
        if not self.is_available():
            return f"Basic scan complete. {len(threats)} threats detected."
        
        try:
            threat_summary = ", ".join(threats) if threats else "none"
            
            prompt = f"""
            Analyze this content for security implications and provide recommendations:
            
            Content: {content}
            Detected threat patterns: {threat_summary}
            
            Provide a security assessment with:
            1. Risk level (Low/Medium/High)
            2. Specific concerns
            3. Recommendations
            4. Overall safety score (1-10)
            
            Keep the response professional and actionable.
            """
            
            if self.client:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )
                
                if response and response.text:
                    return f"AI Security Analysis:\n{response.text.strip()}"
                else:
                    return f"Basic scan complete. {len(threats)} threats detected."
            else:
                return f"Basic scan complete. {len(threats)} threats detected."
                
        except Exception as e:
            logger.error(f"Error enhancing security analysis: {e}")
            return f"Security analysis error: {str(e)}"
    
    async def smart_reflection(self, content: str, reflection_type: str = "deep") -> str:
        """Generate intelligent reflections using AI"""
        if not self.is_available():
            return f"Reflection on: {content}"
        
        try:
            if reflection_type == "philosophical":
                system_prompt = "You are a thoughtful philosopher. Provide deep, meaningful reflections on the given text."
            elif reflection_type == "analytical":
                system_prompt = "You are an analytical thinker. Break down and examine the given text systematically."
            elif reflection_type == "creative":
                system_prompt = "You are a creative mind. Offer unique perspectives and imaginative insights on the text."
            else:
                system_prompt = "You are a reflective AI. Provide thoughtful analysis and insights on the given text."
            
            prompt = f"""
            Reflect on this text: {content}
            
            Provide insights, ask thought-provoking questions, and offer different perspectives.
            Make your reflection meaningful and engaging.
            """
            
            if self.client:
                response = self.client.models.generate_content(
                    model=self.pro_model,
                    contents=[
                        types.Content(role="user", parts=[types.Part(text=prompt)])
                    ],
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt
                    )
                )
                
                if response and response.text:
                    return f"AI Reflection ({reflection_type}):\n\n{response.text.strip()}"
                else:
                    return f"Reflection on: {content}"
            else:
                return f"Reflection on: {content}"
                
        except Exception as e:
            logger.error(f"Error generating smart reflection: {e}")
            return f"Reflection error: {str(e)}"
    
    async def intelligent_interrupt_response(self, content: str, priority: str) -> str:
        """Generate intelligent interrupt responses"""
        if not self.is_available():
            return f"Interrupt processed: {content}"
        
        try:
            prompt = f"""
            Generate an appropriate system interrupt response for:
            Content: {content}
            Priority: {priority}
            
            The response should be:
            - Appropriate for the priority level
            - Clear and actionable
            - Professional but urgent if needed
            - Include relevant status information
            
            Keep it concise but informative.
            """
            
            if self.client:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )
                
                if response and response.text:
                    return f"AI System Response: {response.text.strip()}"
                else:
                    return f"Interrupt processed: {content}"
            else:
                return f"Interrupt processed: {content}"
                
        except Exception as e:
            logger.error(f"Error generating interrupt response: {e}")
            return f"Interrupt processing error: {str(e)}"
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get service status information"""
        return {
            "available": self.is_available(),
            "model": self.model,
            "pro_model": self.pro_model,
            "api_key_configured": bool(os.environ.get("GEMINI_API_KEY"))
        }

# Global service instance
gemini_service = GeminiService()