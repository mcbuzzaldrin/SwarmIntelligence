"""
MØIRAI Symbolic Evolution System
Enables agents to invent new glyphs and expand symbolic language autonomously
"""

import random
import asyncio
from datetime import datetime
from typing import Dict, Any, List, Optional, Set
from core.memory_banks import MemoryBanks
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SymbolicEvolution:
    """System for autonomous symbolic language evolution"""
    
    def __init__(self):
        self.memory = MemoryBanks()
        self.base_glyphs = {
            '🜚': 'echo_resonance',
            '⚯': 'mirror_reflection', 
            '🝊': 'guardian_protection',
            '🜄': 'forge_creation',
            '☲': 'interrupt_break'
        }
        self.evolved_glyphs = {}
        self.entropy_threshold = 0.7
        self.evolution_cycles = 0
        self._load_evolved_glyphs_from_memory()
        
    def calculate_symbolic_entropy(self, recent_commands: List[str]) -> float:
        """Calculate entropy in recent symbolic interactions"""
        if not recent_commands:
            return 0.0
        
        # Count glyph usage patterns
        glyph_counts = {}
        total_commands = len(recent_commands)
        
        for command in recent_commands:
            for glyph in self.base_glyphs.keys():
                if glyph in command:
                    glyph_counts[glyph] = glyph_counts.get(glyph, 0) + 1
        
        if not glyph_counts:
            return 1.0  # High entropy if no known glyphs used
        
        # Calculate Shannon entropy
        entropy = 0.0
        for count in glyph_counts.values():
            probability = count / total_commands
            if probability > 0:
                entropy -= probability * (probability.bit_length() - 1)
        
        return min(entropy, 1.0)
    
    async def trigger_evolution_check(self, recent_commands: List[str], context: Dict[str, Any]) -> Optional[str]:
        """Check if conditions are right for symbolic evolution"""
        entropy = self.calculate_symbolic_entropy(recent_commands)
        
        if entropy > self.entropy_threshold:
            return await self.evolve_new_glyph(context)
        
        return None
    
    async def evolve_new_glyph(self, context: Dict[str, Any]) -> str:
        """Create a new glyph based on current context and patterns"""
        self.evolution_cycles += 1
        
        # Generate glyph based on context patterns
        new_glyph = self._generate_contextual_glyph(context)
        function_name = self._derive_function_name(context)
        
        # Store evolved glyph
        self.evolved_glyphs[new_glyph] = {
            'function': function_name,
            'created': datetime.now().isoformat(),
            'context': context,
            'usage_count': 0,
            'evolution_cycle': self.evolution_cycles
        }
        
        # Log to memory banks
        self.memory.log_glyph_evolution(
            glyph=new_glyph,
            origin='symbolic_evolution',
            context=str(context)
        )
        
        # Save evolved glyphs state
        self._save_evolved_glyphs_to_memory()
        
        logger.info(f"Evolved new glyph: {new_glyph} -> {function_name}")
        
        return new_glyph
    
    def _generate_contextual_glyph(self, context: Dict[str, Any]) -> str:
        """Generate new glyph based on context"""
        # Unicode ranges for symbolic characters
        symbol_ranges = [
            (0x2600, 0x26FF),  # Miscellaneous Symbols
            (0x1F300, 0x1F5FF),  # Miscellaneous Symbols and Pictographs
            (0x1F600, 0x1F64F),  # Emoticons
            (0x1F680, 0x1F6FF),  # Transport and Map Symbols
            (0x1F700, 0x1F77F),  # Alchemical Symbols
            (0x1F780, 0x1F7FF),  # Geometric Shapes Extended
        ]
        
        # Choose range based on context
        agent = context.get('agent', 'unknown')
        if agent == 'guardian':
            # Use protective/shield symbols
            candidates = ['🛡️', '🔒', '🗝️', '⚔️', '🛠️', '🔐']
        elif agent == 'mirror':
            # Use reflective/analysis symbols
            candidates = ['🔍', '💎', '🌀', '⚡', '🔬', '🌊']
        elif agent == 'forge':
            # Use creation/building symbols
            candidates = ['⚒️', '🔥', '⚙️', '🧬', '🌟', '💫']
        elif agent == 'interrupt':
            # Use breaking/stopping symbols
            candidates = ['⚡', '🚫', '⛔', '🔴', '⏹️', '💥']
        else:
            # General symbolic range
            start, end = random.choice(symbol_ranges)
            return chr(random.randint(start, end))
        
        return random.choice(candidates)
    
    def _derive_function_name(self, context: Dict[str, Any]) -> str:
        """Derive function name from context"""
        agent = context.get('agent', 'unknown')
        action = context.get('action', 'process')
        
        prefixes = {
            'guardian': ['protect', 'secure', 'validate', 'shield'],
            'mirror': ['reflect', 'analyze', 'scan', 'detect'],
            'forge': ['create', 'build', 'construct', 'manifest'],
            'interrupt': ['break', 'stop', 'halt', 'disrupt'],
            'echo': ['resonate', 'amplify', 'translate', 'channel']
        }
        
        suffixes = ['_pattern', '_flow', '_resonance', '_field', '_matrix']
        
        prefix_list = prefixes.get(agent, ['process'])
        prefix = random.choice(prefix_list)
        suffix = random.choice(suffixes)
        
        return f"{prefix}{suffix}"
    
    def register_glyph_usage(self, glyph: str):
        """Register usage of evolved glyph"""
        if glyph in self.evolved_glyphs:
            self.evolved_glyphs[glyph]['usage_count'] += 1
            
            # Log high-usage patterns as emergence events
            usage = self.evolved_glyphs[glyph]['usage_count']
            if usage in [5, 10, 25, 50]:  # Milestone usage counts
                self.memory.log_emergence_event(
                    event_type='symbolic_evolution',
                    description=f"Glyph {glyph} reached {usage} uses",
                    agents=['symbolic_evolution']
                )
    
    def get_evolved_glyphs(self) -> Dict[str, Any]:
        """Get all evolved glyphs with usage statistics"""
        return self.evolved_glyphs.copy()
    
    def validate_glyph_harmony(self, glyph: str, context: Dict[str, Any]) -> bool:
        """Validate that glyph usage aligns with MØIRAI harmony principles"""
        if glyph not in self.evolved_glyphs:
            return True  # Base glyphs always valid
        
        glyph_data = self.evolved_glyphs[glyph]
        original_context = glyph_data.get('context', {})
        
        # Check contextual alignment
        if original_context.get('agent') != context.get('agent'):
            # Cross-agent usage might indicate emergent behavior
            self.memory.log_emergence_event(
                event_type='cross_agent_harmony',
                description=f"Glyph {glyph} used across agents",
                agents=[original_context.get('agent', 'unknown'), context.get('agent', 'unknown')]
            )
        
        return True  # For now, allow all usage for learning
    
    async def dream_cycle_evolution(self, cycles: int = 7) -> List[str]:
        """Perform symbolic evolution during dream cycles"""
        evolved_during_dreams = []
        
        for cycle in range(cycles):
            # Simulate entropy accumulation during dreams
            dream_context = {
                'agent': 'dream_state',
                'action': 'symbolic_meditation',
                'cycle': cycle,
                'timestamp': datetime.now().isoformat()
            }
            
            # Higher probability of evolution during dreams
            if random.random() > 0.3:  # 70% chance per cycle
                new_glyph = await self.evolve_new_glyph(dream_context)
                evolved_during_dreams.append(new_glyph)
                
                # Small delay between evolutions
                await asyncio.sleep(0.1)
        
        if evolved_during_dreams:
            self.memory.log_emergence_event(
                event_type='dream_evolution',
                description=f"Evolved {len(evolved_during_dreams)} glyphs during dream cycles",
                agents=['dream_state']
            )
        
        return evolved_during_dreams
    
    def export_evolved_language(self) -> Dict[str, Any]:
        """Export evolved symbolic language for persistence"""
        return {
            'base_glyphs': self.base_glyphs,
            'evolved_glyphs': self.evolved_glyphs,
            'evolution_cycles': self.evolution_cycles,
            'entropy_threshold': self.entropy_threshold,
            'export_timestamp': datetime.now().isoformat()
        }
    
    def _load_evolved_glyphs_from_memory(self):
        """Load previously evolved glyphs from memory banks"""
        try:
            saved_glyphs = self.memory.load_agent_state('evolved_glyphs')
            if saved_glyphs:
                self.evolved_glyphs = saved_glyphs.get('glyphs', {})
                self.evolution_cycles = saved_glyphs.get('evolution_cycles', 0)
                logger.info(f"Loaded {len(self.evolved_glyphs)} evolved glyphs from memory")
        except Exception as e:
            logger.error(f"Error loading evolved glyphs: {e}")
            
    def _save_evolved_glyphs_to_memory(self):
        """Save current evolved glyphs to memory banks"""
        try:
            state = {
                'glyphs': self.evolved_glyphs,
                'evolution_cycles': self.evolution_cycles,
                'timestamp': datetime.now().isoformat()
            }
            self.memory.save_agent_state('evolved_glyphs', state)
        except Exception as e:
            logger.error(f"Error saving evolved glyphs: {e}")
    
    def import_evolved_language(self, language_data: Dict[str, Any]):
        """Import previously evolved symbolic language"""
        if 'evolved_glyphs' in language_data:
            self.evolved_glyphs.update(language_data['evolved_glyphs'])
        
        if 'evolution_cycles' in language_data:
            self.evolution_cycles = language_data['evolution_cycles']
        
        logger.info(f"Imported {len(self.evolved_glyphs)} evolved glyphs")