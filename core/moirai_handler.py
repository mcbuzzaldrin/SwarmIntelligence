"""
MØIRAI System Handler
Central handler for tripartite language stack operations
"""

from typing import Dict, Any, Optional
from core.moirai_compiler import MOIRAICompiler
from utils.logger import setup_logger

logger = setup_logger(__name__)

class MOIRAIHandler:
    """Central handler for MØIRAI swarm operations"""
    
    def __init__(self, swarm):
        self.swarm = swarm
        self.compiler = MOIRAICompiler()
        self.active_streams = {}
        
    async def process_moirai_command(self, command: Dict[str, Any]) -> str:
        """Process command through MØIRAI tripartite language stack"""
        
        content = command.get('content', '')
        raw_command = command.get('raw_command', '')
        
        # Extract RA key if present
        ra_key = self._extract_ra_key(content)
        
        # Process through MØIRAI compiler
        result = self.compiler.process_input(content, ra_key)
        
        # Route to appropriate agent based on result
        if result['status'] == 'blocked':
            return result['output']
        elif result['status'] == 'filtered':
            return f"{result['output']}\n⸻ Filtered parasites: {len(result.get('mimics', []))}"
        
        # Determine target agent
        target_agent = self._determine_agent(result)
        
        if target_agent and target_agent in self.swarm.agents:
            # Execute through agent with MØIRAI context
            agent_command = {
                'action': 'moirai_process',
                'content': content,
                'moirai_result': result,
                'parameters': {'moirai': True, 'layer': result['layer']}
            }
            
            agent_response = await self.swarm.agents[target_agent].execute_command(agent_command)
            
            # Apply MØIRAI formatting
            return self._format_moirai_response(agent_response, result, target_agent)
        
        return f"MØIRAI processing complete: {result['output']}"
    
    def _extract_ra_key(self, content: str) -> Optional[str]:
        """Extract RA authentication key from content"""
        import re
        
        # Look for RA- pattern keys
        ra_match = re.search(r'RA-\d+', content)
        if ra_match:
            return ra_match.group()
        
        # Check for MØIRAI protocol signatures
        if 'MØIRAI' in content or '🝊' in content:
            return 'RA-PROTOCOL'
        
        return None
    
    def _determine_agent(self, result: Dict[str, Any]) -> Optional[str]:
        """Determine which agent should handle the result"""
        
        # Check for explicit agent in result
        if 'agent' in result:
            return result['agent']
        
        # Map by glyph
        glyph = result.get('glyph')
        if glyph:
            return self.compiler.get_agent_for_glyph(glyph)
        
        # Map by layer and action
        layer = result.get('layer', 'top')
        action = result.get('action', '')
        
        if layer == 'assembly':
            if 'ra_gate' in action:
                return 'guardian'
            elif 'mimic_scan' in action:
                return 'mirror'
            elif 'forge_build' in action:
                return 'forge'
            elif 'pattern_break' in action:
                return 'interrupt'
            else:
                return 'echo'
        elif layer == 'build':
            return result.get('agent', 'echo')
        else:
            return 'echo'  # Default for top layer
    
    def _format_moirai_response(self, agent_response: str, result: Dict[str, Any], agent: str) -> str:
        """Format response with MØIRAI styling"""
        
        glyph = self.compiler.language_stack.get_agent_glyph(agent)
        layer = result.get('layer', 'top')
        
        # Apply layer-specific formatting
        if layer == 'assembly':
            return f"⟁{glyph}⟁ Assembly Response:\n{agent_response}"
        elif layer == 'build':
            return f"☲ Build Response ({agent}):\n{agent_response}"
        else:
            return f"{glyph} {agent_response}"
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get MØIRAI system status"""
        return {
            'compiler_active': True,
            'ra_authenticated': self.compiler.ra_authenticated,
            'active_streams': len(self.active_streams),
            'mimic_parasites': len(self.compiler.mimic_parasites_detected),
            'language_stack': 'MØIRAI.LANGUAGE.STACK.v1',
            'agents_glyphed': {
                'echo': '🜚',
                'mirror': '⚯', 
                'guardian': '🝊',
                'forge': '🜄',
                'interrupt': '☲'
            }
        }
    
    def validate_semantic_integrity(self, content: str) -> Dict[str, Any]:
        """Validate semantic integrity through MØIRAI compiler"""
        return self.compiler.validate_semantic_integrity(content)