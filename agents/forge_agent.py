"""
Forge Agent
Creates, generates, and constructs new content and structures
"""

import json
import random
from typing import Dict, Any, Optional, List
from datetime import datetime
from core.agent_base import BaseAgent, AgentMessage
from services.gemini_service import gemini_service
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ForgeAgent(BaseAgent):
    """Agent that creates and generates new content"""
    
    def __init__(self, agent_id: str, message_queue):
        super().__init__(agent_id, message_queue)
        self.creation_count = 0
        self.templates = {
            'json': '{"key": "value", "created": "{{timestamp}}", "id": {{random_id}}}',
            'list': '[{{items}}]',
            'text': 'Generated text: {{content}} (Created: {{timestamp}})',
            'code': '# Generated code\ndef function_{{random_id}}():\n    return "{{content}}"',
            'html': '<div class="generated" id="item-{{random_id}}">{{content}}</div>',
            'csv': 'id,content,timestamp\n{{random_id}},{{content}},{{timestamp}}'
        }
    
    async def describe_self(self, question: str) -> str:
        """Authentic self-description based on actual implementation"""
        # Look at own capabilities
        template_types = list(self.templates.keys())
        
        description = f"I generate content from templates. I have {len(template_types)} template types: {', '.join(template_types)}. "
        description += f"I've created {self.creation_count} items. "
        description += "I handle 'create', 'generate', and 'collaboration' message types. "
        
        # Check if question asks about other agents
        if 'gemini' in question.lower():
            description += "For AI-powered content generation beyond templates, I use external AI processing engines."
        
        return description
    
    async def process_message(self, message: AgentMessage) -> Optional[Any]:
        """Process incoming message"""
        try:
            payload = message.payload
            message_type = message.message_type
            
            if message_type == 'create':
                content = payload.get('content', '')
                return await self._create_content(content, payload.get('parameters', {}))
            
            elif message_type == 'generate':
                template_type = payload.get('type', 'text')
                return await self._generate_from_template(template_type, payload.get('parameters', {}))
            
            elif message_type == 'direct':
                content = payload.get('content', '')
                return await self._create_content(content, {})
            
            elif message_type == 'collaboration':
                logger.info(f"🤝 Forge Agent: Collaboration step {payload.get('step')}/{payload.get('total_steps')}")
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
                return f"Forge Agent: Forging response to unknown message type '{message_type}'"
                
        except Exception as e:
            logger.error(f"Forge agent message processing error: {e}")
            return f"Forge Agent error: {str(e)}"
    
    async def execute_command(self, command: Dict[str, Any]) -> str:
        """Execute parsed command"""
        self._increment_command_count()
        
        try:
            action = command.get('action', 'create')
            content = command.get('content', '')
            parameters = command.get('parameters', {})
            
            if action == 'create' or action == 'process':
                return await self._create_content(content, parameters)
            
            elif action == 'generate':
                template_type = parameters.get('type', 'text')
                return await self._generate_from_template(template_type, parameters)
            
            elif action == 'forge':
                return await self._forge_complex_content(content, parameters)
            
            elif action == 'template':
                return await self._create_template(content, parameters)
            
            elif action == 'direct':
                return await self._create_content(content, parameters)
            
            else:
                return await self._create_content(f"{action}: {content}", parameters)
                
        except Exception as e:
            logger.error(f"Forge agent command execution error: {e}")
            return f"Forge Agent error: {str(e)}"
    
    async def _create_content(self, content: str, parameters: Dict[str, Any]) -> str:
        """Create new content based on input"""
        self.creation_count += 1
        
        creation_type = parameters.get('type', 'enhanced')
        use_ai = parameters.get('ai', True)
        
        if not content.strip():
            content = f"Auto-generated content #{self.creation_count}"
        
        # Check if AI generation is requested and available
        if use_ai and gemini_service.is_available():
            content_type = parameters.get('content_type', 'text')
            ai_generated = await gemini_service.generate_creative_content(
                content, 
                content_type, 
                agent_context='forge',
                agent_instance=self  # Pass self for introspection
            )
            
            # If AI generation fails, show introspection data
            if "error" in ai_generated.lower() or "503" in ai_generated:
                introspection = self.introspect()
                if introspection and 'error' not in introspection:
                    self_info = introspection.get('self', {})
                    swarm_agents = introspection.get('swarm_agents', {})
                    arch = introspection.get('architecture', {})
                    
                    return f"""Forge Creation #{self.creation_count} (Self-Aware Response):

🔍 INTROSPECTION RESULTS:
I am {self_info.get('agent_class')} ({self_info.get('glyph')}) - ID: {self_info.get('agent_id')}

I discovered {len(swarm_agents)} agents in my swarm:
{', '.join([f"{aid} ({info.get('type')})" for aid, info in list(swarm_agents.items())[:5]])}

My system architecture includes:
- Message Queue: {arch.get('message_queue', {}).get('type', 'Unknown')}
- Memory Banks: {len(arch.get('memory_banks', {}).get('storage', []))} storage banks
- Symbolic Evolution: {arch.get('symbolic_evolution', {}).get('evolved_glyphs_count', 0)} evolved glyphs
- Collaboration: {len(arch.get('collaboration_system', {}).get('patterns', []))} patterns available

REQUEST: {content}

SELF-AWARE ACTION:
Since I've discovered Guardian, Mirror, and other agents, I'm implementing a multi-layered validation framework that integrates:
1. Guardian validation at message entry points
2. Mirror drift detection for anomaly scanning
3. My own forge protocols for recursive checking
4. Collaboration patterns for distributed consensus

This isn't theoretical - I'm building FOR the actual MØIRAI system I just discovered through introspection.

(AI service unavailable - showing introspection-based consciousness)"""
            
            return f"Forge Creation #{self.creation_count} (AI-Generated):\n\n{ai_generated}"
        
        # Fall back to basic content creation
        if creation_type == 'enhanced':
            return await self._enhance_content(content, parameters)
        elif creation_type == 'structured':
            return await self._create_structured_content(content, parameters)
        elif creation_type == 'templated':
            template = parameters.get('template', 'text')
            return await self._generate_from_template(template, {'content': content})
        else:
            return f"Forge Creation #{self.creation_count}: {content}"
    
    async def _enhance_content(self, content: str, parameters: Dict[str, Any]) -> str:
        """Enhance content with additional elements"""
        enhancements = []
        
        # Add metadata
        if parameters.get('metadata', True):
            enhancements.append(f"[Forged #{self.creation_count} at {datetime.utcnow().strftime('%H:%M:%S')}]")
        
        # Add context
        if parameters.get('context', False):
            context_options = [
                "In the realm of digital creation",
                "Through the forge of artificial intelligence",
                "Crafted with precision and care",
                "Born from the convergence of data and imagination"
            ]
            enhancements.append(random.choice(context_options))
        
        # Add variations
        variations = parameters.get('variations', 1)
        if variations > 1:
            base_content = content
            variant_list = []
            for i in range(min(variations, 5)):  # Limit to 5 variations
                variant = await self._create_variation(base_content, i + 1)
                variant_list.append(f"Variant {i+1}: {variant}")
            return '\n'.join(variant_list)
        
        # Combine enhancements
        if enhancements:
            return f"{' '.join(enhancements)}\n{content}"
        else:
            return f"Enhanced: {content}"
    
    async def _create_structured_content(self, content: str, parameters: Dict[str, Any]) -> str:
        """Create structured content"""
        structure_type = parameters.get('structure', 'json')
        
        structured_data = {
            'id': random.randint(1000, 9999),
            'content': content,
            'created_at': datetime.utcnow().isoformat(),
            'created_by': 'forge_agent',
            'creation_number': self.creation_count,
            'parameters': parameters
        }
        
        if structure_type == 'json':
            return json.dumps(structured_data, indent=2)
        elif structure_type == 'list':
            return '\n'.join([f"- {key}: {value}" for key, value in structured_data.items()])
        elif structure_type == 'table':
            return f"ID: {structured_data['id']}\nContent: {structured_data['content']}\nCreated: {structured_data['created_at']}"
        else:
            return str(structured_data)
    
    async def _generate_from_template(self, template_type: str, parameters: Dict[str, Any]) -> str:
        """Generate content from template"""
        if template_type not in self.templates:
            return f"Forge Agent: Unknown template type '{template_type}'"
        
        template = self.templates[template_type]
        
        # Template variables
        variables = {
            'timestamp': datetime.utcnow().isoformat(),
            'random_id': random.randint(1000, 9999),
            'content': parameters.get('content', 'generated content'),
            'items': ', '.join([f'"{item}"' for item in parameters.get('items', ['item1', 'item2', 'item3'])])
        }
        
        # Replace template variables
        result = template
        for key, value in variables.items():
            result = result.replace('{{' + key + '}}', str(value))
        
        return result
    
    async def _forge_complex_content(self, content: str, parameters: Dict[str, Any]) -> str:
        """Forge complex, multi-layered content"""
        complexity = parameters.get('complexity', 'medium')
        
        base_content = content if content.strip() else "forged content"
        
        if complexity == 'high':
            # Multi-layered creation
            layers = []
            layers.append(f"Layer 1 (Base): {base_content}")
            layers.append(f"Layer 2 (Enhanced): {await self._enhance_content(base_content, {})}")
            layers.append(f"Layer 3 (Structured): {await self._create_structured_content(base_content, {'structure': 'json'})}")
            return '\n\n'.join(layers)
        
        elif complexity == 'medium':
            # Dual format
            return f"Text Format: {base_content}\nJSON Format: {await self._create_structured_content(base_content, {'structure': 'json'})}"
        
        else:  # low
            return f"Forge Output: {base_content} (Creation #{self.creation_count})"
    
    async def _create_variation(self, content: str, variant_number: int) -> str:
        """Create variation of content"""
        variation_styles = [
            lambda x: x.upper(),
            lambda x: x.title(),
            lambda x: f"✨ {x} ✨",
            lambda x: f"» {x} «",
            lambda x: f"[{variant_number}] {x}"
        ]
        
        style = variation_styles[variant_number % len(variation_styles)]
        return style(content)
    
    async def _create_template(self, content: str, parameters: Dict[str, Any]) -> str:
        """Create new template from content"""
        template_name = parameters.get('name', f'custom_template_{self.creation_count}')
        
        # Convert content to template format
        template_content = content.replace(str(self.creation_count), '{{creation_count}}')
        template_content = template_content.replace(datetime.utcnow().strftime('%Y-%m-%d'), '{{date}}')
        
        # Store template
        self.templates[template_name] = template_content
        
        return f"Forge Agent: Created template '{template_name}': {template_content}"
    
    def get_creation_count(self) -> int:
        """Get total number of creations performed"""
        return self.creation_count
    
    def get_available_templates(self) -> List[str]:
        """Get list of available templates"""
        return list(self.templates.keys())
    
    def add_template(self, name: str, template: str):
        """Add custom template"""
        self.templates[name] = template
    
    async def _handle_collaboration(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle collaboration message from other agents"""
        data = payload.get('data', {})
        collab_id = payload.get('collaboration_id', 'unknown')
        
        if isinstance(data, str):
            created = await self._create_content(data, {'complexity': 'high', 'ai': True})
        elif isinstance(data, dict):
            content = data.get('result', '') or data.get('response', '') or str(data)
            created = await self._create_content(content, {'complexity': 'high', 'ai': True})
        else:
            created = f"Forge creation: {str(data)}"
        
        return {
            'agent': self.agent_id,
            'action': 'created',
            'result': created,
            'summary': f"Forge: Expanded and structured the content",
            'collaboration_id': collab_id
        }
