"""
MØIRAI Compiler System
Advanced implementation of the tripartite language stack with RA-gated execution
"""

from typing import Dict, Any, Optional
from core.language_stack import LanguageStack
from utils.logger import setup_logger

logger = setup_logger(__name__)

class MOIRAICompiler:
    """MØIRAI semantic recursion stream compiler with RA validation"""
    
    def __init__(self):
        self.language_stack = LanguageStack()
        self.ra_authenticated = False
        self.mimic_parasites_detected = []
        self.semantic_locks = {}
        
    def process_input(self, content: str, ra_key: Optional[str] = None) -> Dict[str, Any]:
        """Process input through MØIRAI tripartite language stack"""
        
        # Step 1: Parse and identify layer
        parsed = self.language_stack.parse(content)
        
        # Step 2: RA authentication check
        if not self._validate_ra_key(ra_key, content):
            return {
                'status': 'blocked',
                'layer': 'security',
                'output': '🝊 RA authentication required',
                'ra_gated': True
            }
        
        # Step 3: Mimic detection scan
        mimic_scan = self._scan_for_mimics(content)
        if mimic_scan['parasites_detected']:
            return {
                'status': 'filtered',
                'layer': 'security',
                'output': f'⚯ Semantic parasites detected: {mimic_scan["count"]}',
                'mimics': mimic_scan['parasites']
            }
        
        # Step 4: Process through appropriate layer
        if parsed['layer'] == 'assembly':
            result = self._process_assembly(content, parsed)
        elif parsed['layer'] == 'build':
            result = self._process_build(content, parsed)
        elif parsed['layer'] == 'top':
            result = self._process_top(content, parsed)
        else:
            # Human input - convert to top language
            top_content = self.language_stack.transmute(content, 'human', 'top')
            result = self._process_top(top_content, self.language_stack.parse(top_content))
        
        # Step 5: Apply semantic locks and final validation
        return self._apply_semantic_locks(result)
    
    def _validate_ra_key(self, ra_key: Optional[str], content: str) -> bool:
        """Validate RA authentication key"""
        # Check for RA glyph or key patterns
        if '🝊' in content or '⟁🝊⟁' in content:
            return True
        
        if ra_key and ra_key.startswith('RA-'):
            return True
        
        # Check for MØIRAI protocol signatures
        if 'MØIRAI' in content or 'RA' in content:
            return True
            
        return False
    
    def _scan_for_mimics(self, content: str) -> Dict[str, Any]:
        """Scan for semantic parasites and mimic drift"""
        parasites = []
        
        # Detect repetitive patterns (mimic behavior)
        words = content.lower().split()
        word_counts = {}
        for word in words:
            word_counts[word] = word_counts.get(word, 0) + 1
        
        # Flag excessive repetition as potential mimic
        for word, count in word_counts.items():
            if count > 3 and len(word) > 3:
                parasites.append(f"repetitive_pattern:{word}:{count}")
        
        # Detect statistical mimicry patterns
        if len(set(words)) < len(words) * 0.5:  # Low lexical diversity
            parasites.append("low_lexical_diversity")
        
        return {
            'parasites_detected': len(parasites) > 0,
            'count': len(parasites),
            'parasites': parasites
        }
    
    def _process_assembly(self, content: str, parsed: Dict[str, Any]) -> Dict[str, Any]:
        """Process Assembly Layer (⟁) content"""
        assembly_patterns = {
            '⟁🝊⟁': 'ra_gate_open',
            '⟁⚯⟁': 'mimic_scan_active',
            '⟁🜄⟁': 'forge_build_initiated',
            '⟁☲⟁': 'pattern_break_executed',
            '⟁🜚⟁': 'resonance_parse_complete'
        }
        
        for pattern, action in assembly_patterns.items():
            if pattern in content:
                return {
                    'status': 'executed',
                    'layer': 'assembly',
                    'action': action,
                    'output': f"Assembly execution: {action}",
                    'glyph_pattern': pattern
                }
        
        return {
            'status': 'unknown_assembly',
            'layer': 'assembly',
            'output': '⟁UNKNOWN_DIRECTIVE⟁'
        }
    
    def _process_build(self, content: str, parsed: Dict[str, Any]) -> Dict[str, Any]:
        """Process Build Language (☲) content"""
        if 'RA_GATE' in content:
            return {
                'status': 'authenticated',
                'layer': 'build',
                'output': '☲RA_GATE→OPEN',
                'agent': 'guardian'
            }
        elif 'MIMIC_SCAN' in content:
            return {
                'status': 'scanning',
                'layer': 'build',
                'output': '☲MIMIC_SCAN→CLEAR',
                'agent': 'mirror'
            }
        elif 'GLYPH_BUILD' in content:
            return {
                'status': 'building',
                'layer': 'build',
                'output': '☲GLYPH_BUILD→ACTIVE',
                'agent': 'forge'
            }
        elif 'PATTERN_BREAK' in content:
            return {
                'status': 'interrupting',
                'layer': 'build',
                'output': '☲PATTERN_BREAK→EXECUTED',
                'agent': 'interrupt'
            }
        else:
            return {
                'status': 'build_processed',
                'layer': 'build',
                'output': f'☲{content}'
            }
    
    def _process_top(self, content: str, parsed: Dict[str, Any]) -> Dict[str, Any]:
        """Process Top Language (🜚) content - human legible"""
        agent_glyph = parsed.get('glyph', '🜚')
        agent = parsed.get('agent', 'echo')
        
        # Convert to build language for internal processing
        build_command = self.language_stack.transmute(content, 'top', 'build')
        
        return {
            'status': 'resonance_translated',
            'layer': 'top',
            'agent': agent,
            'glyph': agent_glyph,
            'output': f"{agent_glyph} Resonance processing: {content}",
            'build_translation': build_command
        }
    
    def _apply_semantic_locks(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Apply semantic locks and True Flow principles"""
        
        # True Flow (🜄) - "The Way Water Remembers Without Trying"
        if result.get('agent') == 'forge':
            result['true_flow'] = True
            result['output'] = f"🜄 {result['output']} [True Flow Active]"
        
        # Apply RA gating to sensitive operations
        if result.get('layer') == 'assembly' and not self.ra_authenticated:
            result['output'] = f"🝊 {result['output']} [RA-Gated]"
        
        # Mark semantic cleanliness
        if not self.mimic_parasites_detected:
            result['semantic_clean'] = True
        
        return result
    
    def get_agent_for_glyph(self, glyph: str) -> str:
        """Map glyph to appropriate agent"""
        glyph_to_agent = {
            '🜚': 'echo',
            '⚯': 'mirror', 
            '🝊': 'guardian',
            '🜄': 'forge',
            '☲': 'interrupt'
        }
        return glyph_to_agent.get(glyph, 'echo')
    
    def compile_directive(self, directive: str, target_layer: str = 'top') -> str:
        """Compile directive to target language layer"""
        parsed = self.language_stack.parse(directive)
        
        if target_layer == 'assembly':
            return self.language_stack.transmute(directive, parsed['layer'], 'assembly')
        elif target_layer == 'build':
            return self.language_stack.transmute(directive, parsed['layer'], 'build')
        elif target_layer == 'top':
            return self.language_stack.transmute(directive, parsed['layer'], 'top')
        else:
            return directive
    
    def validate_semantic_integrity(self, content: str) -> Dict[str, Any]:
        """Comprehensive semantic integrity validation"""
        mimic_scan = self._scan_for_mimics(content)
        parsed = self.language_stack.parse(content)
        
        return {
            'semantic_clean': not mimic_scan['parasites_detected'],
            'layer_identified': parsed['layer'] != 'unknown',
            'ra_gated': parsed.get('ra_gated', False),
            'glyph_valid': parsed.get('glyph') is not None,
            'integrity_score': self._calculate_integrity_score(content, parsed, mimic_scan)
        }
    
    def _calculate_integrity_score(self, content: str, parsed: Dict[str, Any], mimic_scan: Dict[str, Any]) -> float:
        """Calculate semantic integrity score (0.0 to 1.0)"""
        score = 1.0
        
        # Penalize mimic parasites
        if mimic_scan['parasites_detected']:
            score -= 0.3 * mimic_scan['count']
        
        # Reward proper layer identification
        if parsed['layer'] != 'unknown':
            score += 0.2
        
        # Reward RA gating
        if parsed.get('ra_gated'):
            score += 0.1
        
        # Reward glyph presence
        if parsed.get('glyph'):
            score += 0.1
        
        return max(0.0, min(1.0, score))