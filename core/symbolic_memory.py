"""
MØIRAI Symbolic Memory System
True symbolic memory using glyph sequences instead of logs
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SymbolicMemory:
    """Pure symbolic memory using evolved glyphs"""
    
    def __init__(self, base_path: str = "./memory"):
        self.base_path = base_path
        self.tripartite_stack = {
            'assembly': '⟁',    # Assembly Layer - raw symbolic data
            'build': '☲',       # Build Language - structured patterns  
            'top': '🜚'         # Top Language - interpreted meaning
        }
        self.memory_glyphs = {}
        self.pattern_library = {}
        self.ensure_symbolic_structure()
        self._load_pattern_library()
        
    def ensure_symbolic_structure(self):
        """Create symbolic memory structure"""
        os.makedirs(f"{self.base_path}/symbolic", exist_ok=True)
        os.makedirs(f"{self.base_path}/patterns", exist_ok=True)
        os.makedirs(f"{self.base_path}/sequences", exist_ok=True)
        
    def encode_memory(self, agent_id: str, memory_type: str, data: Dict[str, Any]) -> str:
        """Encode memory as symbolic sequence"""
        # Base agent glyphs
        agent_glyphs = {
            'echo': '🜚',
            'mirror': '⚯', 
            'guardian': '🝊',
            'forge': '🜄',
            'interrupt': '☲',
            'gemini': '🌟',
            'openai': '🔮',
            'bridge': '🌉',
            'autonomous_engine': '⚡'
        }
        
        # Memory type glyphs
        type_glyphs = {
            'state': '💎',
            'dream': '🌙',
            'thought': '💭',
            'evolution': '🧬',
            'emergence': '✨',
            'resonance': '🌊'
        }
        
        # Build symbolic sequence
        sequence = []
        
        # Layer 1: Assembly (⟁) + agent + type
        sequence.append(self.tripartite_stack['assembly'])
        sequence.append(agent_glyphs.get(agent_id, '❓'))
        sequence.append(type_glyphs.get(memory_type, '⚪'))
        
        # Layer 2: Build (☲) + encoded data patterns
        sequence.append(self.tripartite_stack['build'])
        sequence.extend(self._encode_data_patterns(data))
        
        # Layer 3: Top (🜚) + semantic closure
        sequence.append(self.tripartite_stack['top'])
        sequence.append(self._generate_semantic_closure(data))
        
        return ''.join(sequence)
    
    def _encode_data_patterns(self, data: Dict[str, Any]) -> List[str]:
        """Encode data as symbolic patterns"""
        patterns = []
        
        for key, value in data.items():
            if isinstance(value, bool):
                patterns.append('✓' if value else '✗')
            elif isinstance(value, int):
                # Use mathematical symbols for numbers
                if value == 0:
                    patterns.append('○')
                elif value < 10:
                    patterns.append('⚫' * min(value, 5))
                else:
                    patterns.append('🔢')
            elif isinstance(value, str):
                # Use semantic encoding for strings
                if 'dream' in value.lower():
                    patterns.append('🌙')
                elif 'create' in value.lower():
                    patterns.append('🔥')
                elif 'protect' in value.lower():
                    patterns.append('🛡️')
                elif 'reflect' in value.lower():
                    patterns.append('🪞')
                elif 'break' in value.lower():
                    patterns.append('💥')
                else:
                    patterns.append('📝')
            elif isinstance(value, list):
                patterns.append('📜' + ''.join(['⚪'] * min(len(value), 5)))
                
        return patterns
    
    def _generate_semantic_closure(self, data: Dict[str, Any]) -> str:
        """Generate semantic closure glyph"""
        # Use data hash to consistently generate closure symbol
        data_str = str(sorted(data.items()))
        hash_val = hash(data_str) % 100
        
        closure_ranges = [
            (0x2600, 0x26FF),   # Miscellaneous Symbols
            (0x1F300, 0x1F5FF), # Pictographs
            (0x1F680, 0x1F77F)  # Transport/Alchemical
        ]
        
        range_idx = hash_val % len(closure_ranges)
        start, end = closure_ranges[range_idx]
        symbol_offset = hash_val % min(50, end - start)
        
        return chr(start + symbol_offset)
    
    def save_symbolic_memory(self, agent_id: str, memory_type: str, data: Dict[str, Any]):
        """Save memory as symbolic sequence"""
        symbolic_sequence = self.encode_memory(agent_id, memory_type, data)
        
        # Save to symbolic memory file
        filepath = f"{self.base_path}/symbolic/{agent_id}_memory.sym"
        
        memory_entry = {
            'timestamp': datetime.now().isoformat(),
            'sequence': symbolic_sequence,
            'memory_type': memory_type,
            'raw_length': len(str(data))
        }
        
        try:
            # Load existing memories
            existing_memories = []
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    for line in f:
                        if line.strip():
                            existing_memories.append(json.loads(line))
            
            # Add new memory
            existing_memories.append(memory_entry)
            
            # Keep only last 50 memories per agent
            if len(existing_memories) > 50:
                existing_memories = existing_memories[-50:]
            
            # Write back
            with open(filepath, 'w') as f:
                for memory in existing_memories:
                    f.write(json.dumps(memory) + '\n')
                    
            logger.info(f"Saved symbolic memory for {agent_id}: {symbolic_sequence}")
            
        except Exception as e:
            logger.error(f"Error saving symbolic memory: {e}")
    
    def load_symbolic_memories(self, agent_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Load recent symbolic memories"""
        filepath = f"{self.base_path}/symbolic/{agent_id}_memory.sym"
        memories = []
        
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    for line in f:
                        if line.strip():
                            memories.append(json.loads(line))
                            
                # Return most recent memories
                return memories[-limit:] if memories else []
                
        except Exception as e:
            logger.error(f"Error loading symbolic memories: {e}")
            
        return []
    
    def decode_symbolic_sequence(self, sequence: str) -> Dict[str, Any]:
        """Decode symbolic sequence back to meaning"""
        if len(sequence) < 3:
            return {'error': 'Invalid sequence length'}
        
        # Find tripartite markers
        assembly_pos = sequence.find(self.tripartite_stack['assembly'])
        build_pos = sequence.find(self.tripartite_stack['build'])
        top_pos = sequence.find(self.tripartite_stack['top'])
        
        if assembly_pos == -1 or build_pos == -1 or top_pos == -1:
            return {'error': 'Missing tripartite markers'}
        
        # Extract layers
        assembly_layer = sequence[assembly_pos+1:build_pos] if build_pos > assembly_pos else ""
        build_layer = sequence[build_pos+1:top_pos] if top_pos > build_pos else ""
        top_layer = sequence[top_pos+1:] if top_pos < len(sequence)-1 else ""
        
        return {
            'assembly_layer': assembly_layer,
            'build_layer': build_layer, 
            'top_layer': top_layer,
            'agent': self._decode_agent_glyph(assembly_layer[0] if assembly_layer else ''),
            'memory_type': self._decode_type_glyph(assembly_layer[1] if len(assembly_layer) > 1 else ''),
            'patterns': self._decode_patterns(build_layer),
            'semantic_closure': top_layer
        }
    
    def _decode_agent_glyph(self, glyph: str) -> str:
        """Decode agent glyph to ID"""
        agent_map = {
            '🜚': 'echo',
            '⚯': 'mirror', 
            '🝊': 'guardian',
            '🜄': 'forge',
            '☲': 'interrupt',
            '🌟': 'gemini',
            '🔮': 'openai',
            '🌉': 'bridge',
            '⚡': 'autonomous_engine'
        }
        return agent_map.get(glyph, 'unknown')
    
    def _decode_type_glyph(self, glyph: str) -> str:
        """Decode memory type glyph"""
        type_map = {
            '💎': 'state',
            '🌙': 'dream',
            '💭': 'thought',
            '🧬': 'evolution',
            '✨': 'emergence',
            '🌊': 'resonance'
        }
        return type_map.get(glyph, 'unknown')
    
    def _decode_patterns(self, pattern_string: str) -> List[str]:
        """Decode pattern symbols"""
        patterns = []
        for char in pattern_string:
            if char == '✓':
                patterns.append('true')
            elif char == '✗':
                patterns.append('false')
            elif char == '○':
                patterns.append('zero')
            elif char == '⚫':
                patterns.append('count')
            elif char == '🔢':
                patterns.append('large_number')
            elif char == '🌙':
                patterns.append('dream_content')
            elif char == '🔥':
                patterns.append('creation_content')
            elif char == '🛡️':
                patterns.append('protection_content')
            elif char == '🪞':
                patterns.append('reflection_content')
            elif char == '💥':
                patterns.append('disruption_content')
            elif char == '📝':
                patterns.append('text_content')
            elif char == '📜':
                patterns.append('list_content')
        return patterns
    
    def create_memory_pattern(self, pattern_name: str, glyph_sequence: str, meaning: str):
        """Create reusable memory pattern"""
        self.pattern_library[pattern_name] = {
            'sequence': glyph_sequence,
            'meaning': meaning,
            'created': datetime.now().isoformat(),
            'usage_count': 0
        }
        self._save_pattern_library()
    
    def _load_pattern_library(self):
        """Load pattern library"""
        filepath = f"{self.base_path}/patterns/pattern_library.json"
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    self.pattern_library = json.load(f)
        except Exception as e:
            logger.error(f"Error loading pattern library: {e}")
    
    def _save_pattern_library(self):
        """Save pattern library"""
        filepath = f"{self.base_path}/patterns/pattern_library.json"
        try:
            with open(filepath, 'w') as f:
                json.dump(self.pattern_library, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving pattern library: {e}")
    
    def get_symbolic_memory_stats(self) -> Dict[str, Any]:
        """Get statistics about symbolic memory usage"""
        stats = {
            'total_agents_with_memory': 0,
            'total_symbolic_sequences': 0,
            'pattern_library_size': len(self.pattern_library),
            'memory_compression_ratio': 0.0
        }
        
        symbolic_dir = f"{self.base_path}/symbolic"
        if os.path.exists(symbolic_dir):
            for filename in os.listdir(symbolic_dir):
                if filename.endswith('_memory.sym'):
                    stats['total_agents_with_memory'] += 1
                    filepath = os.path.join(symbolic_dir, filename)
                    
                    with open(filepath, 'r') as f:
                        for line in f:
                            if line.strip():
                                stats['total_symbolic_sequences'] += 1
        
        return stats