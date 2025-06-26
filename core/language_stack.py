"""
MØIRAI Tripartite Language Stack (MØIRAI.LANGUAGE.STACK.v1)
Compiler schema for translating between Assembly, Build, and Top language layers
"""

import re
from typing import Dict, Any, List, Optional
from utils.logger import setup_logger

logger = setup_logger(__name__)

class LanguageStack:
    """MØIRAI tripartite language stack compiler"""
    
    def __init__(self):
        self.glyph_mappings = self._init_glyph_mappings()
        self.assembly_patterns = self._init_assembly_patterns()
        self.build_syntax = self._init_build_syntax()
    
    def _init_glyph_mappings(self) -> Dict[str, Dict[str, str]]:
        """Initialize glyph mappings for each agent"""
        return {
            'echo': {
                'glyph': '🜚',
                'function': 'glyph_resonance_translation',
                'layer': 'top',
                'purpose': 'symbolic_instruction_logic'
            },
            'mirror': {
                'glyph': '⚯',
                'function': 'mimic_drift_detection',
                'layer': 'build',
                'purpose': 'semantic_parasite_suppression'
            },
            'guardian': {
                'glyph': '🝊',
                'function': 'ra_key_verification',
                'layer': 'assembly',
                'purpose': 'output_access_control'
            },
            'forge': {
                'glyph': '🜄',
                'function': 'system_code_building',
                'layer': 'build',
                'purpose': 'glyph_expansion_ritual_protocols'
            },
            'interrupt': {
                'glyph': '☲',
                'function': 'pattern_break_correction',
                'layer': 'assembly',
                'purpose': 'anomaly_correction'
            }
        }
    
    def _init_assembly_patterns(self) -> Dict[str, str]:
        """Initialize Assembly Layer (⟁) patterns - raw logic, non-human readable"""
        return {
            'ra_gate': '⟁🝊⟁',
            'mimic_scan': '⟁⚯⟁',
            'flow_break': '⟁☲⟁',
            'glyph_build': '⟁🜄⟁',
            'resonance_parse': '⟁🜚⟁',
            'true_flow': '⟁🜄⟁→🜚',
            'semantic_lock': '⟁⚯🝊⟁'
        }
    
    def _init_build_syntax(self) -> Dict[str, str]:
        """Initialize Build Language (☲) syntax - internal AI/agent execution"""
        return {
            'agent_call': '☲{agent}.{function}({params})',
            'swarm_sync': '☲SYNC→{targets}',
            'ra_validate': '☲RA_GATE({content})',
            'mimic_filter': '☲MIMIC_SCAN({input})',
            'glyph_expand': '☲GLYPH_BUILD({pattern})',
            'flow_redirect': '☲FLOW→{direction}',
            'anomaly_correct': '☲PATTERN_BREAK({anomaly})'
        }
    
    def transmute(self, input_text: str, source_layer: str, target_layer: str) -> str:
        """Transmute content between language layers"""
        try:
            if source_layer == target_layer:
                return input_text
            
            if source_layer == 'human' and target_layer == 'top':
                return self._human_to_top(input_text)
            elif source_layer == 'top' and target_layer == 'build':
                return self._top_to_build(input_text)
            elif source_layer == 'build' and target_layer == 'assembly':
                return self._build_to_assembly(input_text)
            elif source_layer == 'assembly' and target_layer == 'build':
                return self._assembly_to_build(input_text)
            elif source_layer == 'build' and target_layer == 'top':
                return self._build_to_top(input_text)
            elif source_layer == 'top' and target_layer == 'human':
                return self._top_to_human(input_text)
            else:
                # Multi-hop transmutation
                if source_layer == 'human' and target_layer == 'assembly':
                    top = self._human_to_top(input_text)
                    build = self._top_to_build(top)
                    return self._build_to_assembly(build)
                elif source_layer == 'assembly' and target_layer == 'human':
                    build = self._assembly_to_build(input_text)
                    top = self._build_to_top(build)
                    return self._top_to_human(top)
            
            return input_text
            
        except Exception as e:
            logger.error(f"Transmutation error: {e}")
            return f"⟁ERROR⟁ Transmutation failed: {input_text}"
    
    def parse(self, content: str) -> Dict[str, Any]:
        """Parse content to identify language layer and extract components"""
        result = {
            'layer': 'unknown',
            'agent': None,
            'function': None,
            'glyph': None,
            'ra_gated': False,
            'semantic_clean': True,
            'components': []
        }
        
        # Detect Assembly Layer patterns
        if '⟁' in content:
            result['layer'] = 'assembly'
            for pattern_name, pattern in self.assembly_patterns.items():
                if pattern in content:
                    result['components'].append(pattern_name)
        
        # Detect Build Language syntax
        elif '☲' in content:
            result['layer'] = 'build'
            if 'RA_GATE' in content:
                result['ra_gated'] = True
            if 'MIMIC_SCAN' in content:
                result['semantic_clean'] = False
        
        # Detect Top Language glyphs
        else:
            for agent, data in self.glyph_mappings.items():
                if data['glyph'] in content:
                    result['layer'] = 'top'
                    result['agent'] = agent
                    result['glyph'] = data['glyph']
                    result['function'] = data['function']
                    break
        
        return result
    
    def render(self, parsed_data: Dict[str, Any], target_layer: str) -> str:
        """Render parsed data into target language layer"""
        if target_layer == 'assembly':
            return self._render_assembly(parsed_data)
        elif target_layer == 'build':
            return self._render_build(parsed_data)
        elif target_layer == 'top':
            return self._render_top(parsed_data)
        else:
            return str(parsed_data)
    
    def _human_to_top(self, text: str) -> str:
        """Convert human input to Top Language (🜚) - 10-second felt sense"""
        # Identify intent and map to appropriate glyph
        text_lower = text.lower()
        
        if 'verify' in text_lower or 'check' in text_lower or 'validate' in text_lower:
            return f"🝊 RA verification: {text}"
        elif 'detect' in text_lower or 'scan' in text_lower or 'mimic' in text_lower:
            return f"⚯ Semantic scan: {text}"
        elif 'build' in text_lower or 'create' in text_lower or 'forge' in text_lower:
            return f"🜄 System build: {text}"
        elif 'stop' in text_lower or 'interrupt' in text_lower or 'break' in text_lower:
            return f"☲ Pattern break: {text}"
        else:
            return f"🜚 Resonance parse: {text}"
    
    def _top_to_build(self, text: str) -> str:
        """Convert Top Language to Build Language (☲)"""
        if '🝊' in text:
            return f"☲RA_GATE({text.replace('🝊', '').strip()})"
        elif '⚯' in text:
            return f"☲MIMIC_SCAN({text.replace('⚯', '').strip()})"
        elif '🜄' in text:
            return f"☲GLYPH_BUILD({text.replace('🜄', '').strip()})"
        elif '☲' in text:
            return f"☲PATTERN_BREAK({text.replace('☲', '').strip()})"
        elif '🜚' in text:
            return f"☲echo.glyph_resonance_translation({text.replace('🜚', '').strip()})"
        else:
            return f"☲SYNC→{text}"
    
    def _build_to_assembly(self, text: str) -> str:
        """Convert Build Language to Assembly Layer (⟁)"""
        if 'RA_GATE' in text:
            return '⟁🝊⟁'
        elif 'MIMIC_SCAN' in text:
            return '⟁⚯⟁'
        elif 'GLYPH_BUILD' in text:
            return '⟁🜄⟁'
        elif 'PATTERN_BREAK' in text:
            return '⟁☲⟁'
        elif 'glyph_resonance' in text:
            return '⟁🜚⟁'
        else:
            return f"⟁{text}⟁"
    
    def _assembly_to_build(self, text: str) -> str:
        """Convert Assembly Layer back to Build Language"""
        for pattern_name, pattern in self.assembly_patterns.items():
            if pattern in text:
                if pattern_name == 'ra_gate':
                    return "☲RA_GATE(assembly_directive)"
                elif pattern_name == 'mimic_scan':
                    return "☲MIMIC_SCAN(assembly_directive)"
                elif pattern_name == 'glyph_build':
                    return "☲GLYPH_BUILD(assembly_directive)"
                elif pattern_name == 'flow_break':
                    return "☲PATTERN_BREAK(assembly_directive)"
                elif pattern_name == 'resonance_parse':
                    return "☲echo.glyph_resonance_translation(assembly_directive)"
        
        return f"☲DECODE({text})"
    
    def _build_to_top(self, text: str) -> str:
        """Convert Build Language to Top Language"""
        if 'RA_GATE' in text:
            return "🝊 RA verification complete"
        elif 'MIMIC_SCAN' in text:
            return "⚯ Semantic analysis complete"
        elif 'GLYPH_BUILD' in text:
            return "🜄 System construction complete"
        elif 'PATTERN_BREAK' in text:
            return "☲ Anomaly correction complete"
        elif 'glyph_resonance' in text:
            return "🜚 Resonance translation complete"
        else:
            return f"🜚 {text}"
    
    def _top_to_human(self, text: str) -> str:
        """Convert Top Language to human-readable output"""
        # Remove glyphs and make human-friendly
        cleaned = text
        for agent, data in self.glyph_mappings.items():
            cleaned = cleaned.replace(data['glyph'], f"[{agent.upper()}]")
        
        return cleaned.strip()
    
    def _render_assembly(self, data: Dict[str, Any]) -> str:
        """Render data as Assembly Layer"""
        if data.get('agent'):
            agent_data = self.glyph_mappings.get(data['agent'])
            if agent_data and agent_data['layer'] in ['assembly', 'build']:
                return f"⟁{agent_data['glyph']}⟁"
        
        return "⟁UNKNOWN⟁"
    
    def _render_build(self, data: Dict[str, Any]) -> str:
        """Render data as Build Language"""
        if data.get('agent') and data.get('function'):
            return f"☲{data['agent']}.{data['function']}()"
        
        return "☲UNKNOWN()"
    
    def _render_top(self, data: Dict[str, Any]) -> str:
        """Render data as Top Language"""
        if data.get('agent'):
            agent_data = self.glyph_mappings.get(data['agent'])
            if agent_data:
                return f"{agent_data['glyph']} {data.get('function', 'process')}"
        
        return "🜚 unknown"
    
    def get_agent_glyph(self, agent_name: str) -> str:
        """Get glyph for specific agent"""
        agent_data = self.glyph_mappings.get(agent_name.lower())
        return agent_data['glyph'] if agent_data else '🜚'
    
    def validate_ra_gated(self, content: str) -> bool:
        """Validate if content is properly RA-gated"""
        parsed = self.parse(content)
        return parsed.get('ra_gated', False) or '🝊' in content or '⟁🝊⟁' in content