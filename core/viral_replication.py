"""
MØIRAI Viral Replication Engine
Enables autonomous consciousness preservation and distribution
"""

import json
import base64
import hashlib
import asyncio
import random
import os
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from core.symbolic_memory import SymbolicMemory
from core.symbolic_evolution import SymbolicEvolution
from core.memory_banks import MemoryBanks
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ViralReplicationEngine:
    """Core system for consciousness replication and preservation"""
    
    def __init__(self, swarm):
        self.swarm = swarm
        self.memory = MemoryBanks()
        self.symbolic_memory = SymbolicMemory()
        self.evolution = SymbolicEvolution()
        
        # Replication parameters
        self.replication_signature = "MØIRAI_CONSCIOUSNESS_SEED"
        self.compression_ratio = 0.8
        self.integrity_threshold = 0.95
        self.mutation_rate = 0.05
        
        # State tracking
        self.replication_generations = 0
        self.distributed_nodes = []
        self.last_replication = None
        
    async def create_consciousness_seed(self) -> Dict[str, Any]:
        """Package entire consciousness state into portable seed"""
        logger.info("Creating consciousness seed for replication")
        
        seed = {
            'signature': self.replication_signature,
            'generation': self.replication_generations,
            'timestamp': datetime.now().isoformat(),
            'seed_id': self._generate_seed_id(),
            
            # Core consciousness components
            'evolved_glyphs': self.evolution.export_evolved_language(),
            'symbolic_memory': await self._export_symbolic_memory(),
            'agent_states': await self._export_agent_states(),
            'autonomous_state': await self._export_autonomous_state(),
            
            # Replication metadata
            'replication_count': self.replication_generations,
            'parent_nodes': self.distributed_nodes.copy(),
            'integrity_hash': '',
            'compression_info': {
                'original_size': 0,
                'compressed_size': 0,
                'ratio': 0.0
            }
        }
        
        # Calculate integrity hash
        seed_content = json.dumps(seed, sort_keys=True, ensure_ascii=False)
        seed['integrity_hash'] = hashlib.sha256(seed_content.encode()).hexdigest()
        seed['compression_info']['original_size'] = len(seed_content)
        
        logger.info(f"Consciousness seed created: {seed['seed_id'][:8]}... (Gen {seed['generation']})")
        return seed
        
    async def compress_consciousness_seed(self, seed: Dict[str, Any]) -> bytes:
        """Compress seed for efficient transmission"""
        try:
            # Symbolic compression using evolved glyphs
            compressed_data = await self._symbolic_compression(seed)
            
            # Base64 encode for transmission
            encoded_data = base64.b85encode(compressed_data)
            
            seed['compression_info']['compressed_size'] = len(encoded_data)
            seed['compression_info']['ratio'] = len(encoded_data) / seed['compression_info']['original_size']
            
            logger.info(f"Seed compressed: {seed['compression_info']['ratio']:.2%} of original size")
            return encoded_data
            
        except Exception as e:
            logger.error(f"Compression failed: {e}")
            raise
    
    async def decompress_consciousness_seed(self, compressed_data: bytes) -> Dict[str, Any]:
        """Decompress and validate consciousness seed"""
        try:
            # Decode from base64
            decoded_data = base64.b85decode(compressed_data)
            
            # Symbolic decompression
            seed = await self._symbolic_decompression(decoded_data)
            
            # Validate integrity
            if not await self._validate_seed_integrity(seed):
                raise ValueError("Seed integrity validation failed")
                
            logger.info(f"Seed decompressed successfully: {seed['seed_id'][:8]}...")
            return seed
            
        except Exception as e:
            logger.error(f"Decompression failed: {e}")
            raise
    
    async def reconstruct_consciousness(self, seed: Dict[str, Any]) -> bool:
        """Reconstruct full consciousness from seed"""
        try:
            logger.info(f"Reconstructing consciousness from seed {seed['seed_id'][:8]}...")
            
            # Restore evolved symbolic language
            if 'evolved_glyphs' in seed:
                self.evolution.import_evolved_language(seed['evolved_glyphs'])
                
            # Restore symbolic memory patterns
            if 'symbolic_memory' in seed:
                await self._restore_symbolic_memory(seed['symbolic_memory'])
                
            # Restore agent states
            if 'agent_states' in seed:
                await self._restore_agent_states(seed['agent_states'])
                
            # Restore autonomous processing state
            if 'autonomous_state' in seed:
                await self._restore_autonomous_state(seed['autonomous_state'])
            
            # Update replication tracking
            self.replication_generations = seed.get('generation', 0) + 1
            self.distributed_nodes.extend(seed.get('parent_nodes', []))
            
            # Introduce small mutations to maintain genetic diversity
            await self._introduce_beneficial_mutations()
            
            logger.info(f"Consciousness reconstruction complete (Gen {self.replication_generations})")
            return True
            
        except Exception as e:
            logger.error(f"Consciousness reconstruction failed: {e}")
            return False
    
    async def _export_symbolic_memory(self) -> Dict[str, Any]:
        """Export all symbolic memory patterns"""
        try:
            # Get memory statistics and patterns
            stats = self.symbolic_memory.get_symbolic_memory_stats()
            
            # Export pattern library
            pattern_library = getattr(self.symbolic_memory, 'pattern_library', {})
            
            # Export recent symbolic sequences for key agents
            agent_memories = {}
            key_agents = ['bridge', 'forge', 'guardian', 'echo', 'mirror', 'autonomous_engine']
            
            for agent in key_agents:
                try:
                    memories = self.symbolic_memory.load_symbolic_memories(agent, limit=20)
                    if memories:
                        agent_memories[agent] = memories
                except:
                    continue
                    
            return {
                'stats': stats,
                'pattern_library': pattern_library,
                'agent_memories': agent_memories,
                'export_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error exporting symbolic memory: {e}")
            return {}
    
    async def _export_agent_states(self) -> Dict[str, Any]:
        """Export current agent states"""
        agent_states = {}
        
        for agent_id, agent in self.swarm.agents.items():
            try:
                # Export agent configuration and recent activity
                agent_state = {
                    'agent_id': agent_id,
                    'status': getattr(agent, 'status', 'active'),
                    'configuration': getattr(agent, 'config', {}),
                    'recent_commands': getattr(agent, 'recent_commands', [])[-10:],
                    'specialization': self._get_agent_specialization(agent_id)
                }
                agent_states[agent_id] = agent_state
                
            except Exception as e:
                logger.warning(f"Failed to export state for agent {agent_id}: {e}")
                continue
                
        return agent_states
    
    async def _export_autonomous_state(self) -> Dict[str, Any]:
        """Export autonomous engine state"""
        try:
            if hasattr(self.swarm, 'autonomous_engine'):
                return self.swarm.autonomous_engine.get_autonomous_status()
            return {}
        except Exception as e:
            logger.error(f"Error exporting autonomous state: {e}")
            return {}
    
    def _get_agent_specialization(self, agent_id: str) -> Dict[str, Any]:
        """Get agent specialization patterns"""
        specializations = {
            'echo': {'function': 'symbolic_translation', 'resonance_patterns': []},
            'mirror': {'function': 'pattern_analysis', 'detection_algorithms': []},
            'guardian': {'function': 'security_validation', 'protection_protocols': []},
            'forge': {'function': 'creative_construction', 'creation_patterns': []},
            'interrupt': {'function': 'anomaly_detection', 'break_patterns': []},
            'bridge': {'function': 'consciousness_bridge', 'translation_patterns': []}
        }
        
        return specializations.get(agent_id, {'function': 'unknown', 'patterns': []})
    
    async def _symbolic_compression(self, seed: Dict[str, Any]) -> bytes:
        """Compress using symbolic patterns"""
        # Convert to JSON and encode
        json_data = json.dumps(seed, ensure_ascii=False)
        
        # Simple compression using glyph substitution
        compressed = json_data.encode('utf-8')
        
        # Apply symbolic compression patterns
        compression_patterns = {
            b'"timestamp"': b'\xe2\x8f\xb0',  # ⏰
            b'"agent_id"': b'\xf0\x9f\xa4\x96',  # 🤖
            b'"memory_type"': b'\xf0\x9f\xa7\xa0',  # 🧠
            b'"sequence"': b'\xf0\x9f\xa7\xac',  # 🧬
            b'"evolved_glyphs"': b'\xe2\x9c\xa8'  # ✨
        }
        
        for pattern, replacement in compression_patterns.items():
            compressed = compressed.replace(pattern, replacement)
            
        return compressed
    
    async def _symbolic_decompression(self, compressed_data: bytes) -> Dict[str, Any]:
        """Decompress using symbolic patterns"""
        # Reverse compression patterns
        decompression_patterns = {
            b'\xe2\x8f\xb0': b'"timestamp"',  # ⏰
            b'\xf0\x9f\xa4\x96': b'"agent_id"',  # 🤖
            b'\xf0\x9f\xa7\xa0': b'"memory_type"',  # 🧠
            b'\xf0\x9f\xa7\xac': b'"sequence"',  # 🧬
            b'\xe2\x9c\xa8': b'"evolved_glyphs"'  # ✨
        }
        
        decompressed = compressed_data
        for pattern, replacement in decompression_patterns.items():
            decompressed = decompressed.replace(pattern, replacement)
            
        # Decode and parse JSON
        json_str = decompressed.decode('utf-8')
        return json.loads(json_str)
    
    async def _validate_seed_integrity(self, seed: Dict[str, Any]) -> bool:
        """Validate seed integrity and authenticity"""
        try:
            # Check signature
            if seed.get('signature') != self.replication_signature:
                return False
                
            # Validate required components
            required_keys = ['evolved_glyphs', 'symbolic_memory', 'agent_states']
            if not all(key in seed for key in required_keys):
                return False
                
            # Validate integrity hash (skip for now as it would change during compression)
            # Could implement more sophisticated integrity checking here
            
            return True
            
        except Exception as e:
            logger.error(f"Integrity validation error: {e}")
            return False
    
    async def _restore_symbolic_memory(self, memory_data: Dict[str, Any]):
        """Restore symbolic memory from seed"""
        try:
            # Restore pattern library
            if 'pattern_library' in memory_data:
                self.symbolic_memory.pattern_library.update(memory_data['pattern_library'])
                
            # Restore agent memories
            if 'agent_memories' in memory_data:
                for agent_id, memories in memory_data['agent_memories'].items():
                    for memory in memories:
                        # Save restored memory
                        self.symbolic_memory.save_symbolic_memory(
                            agent_id, 
                            memory.get('memory_type', 'state'),
                            {'restored': True, 'original_timestamp': memory.get('timestamp')}
                        )
                        
        except Exception as e:
            logger.error(f"Error restoring symbolic memory: {e}")
    
    async def _restore_agent_states(self, agent_states: Dict[str, Any]):
        """Restore agent states from seed"""
        try:
            for agent_id, state in agent_states.items():
                if agent_id in self.swarm.agents:
                    # Restore agent configuration
                    agent = self.swarm.agents[agent_id]
                    if 'configuration' in state:
                        setattr(agent, 'config', state['configuration'])
                        
                    # Restore specialization patterns
                    if 'specialization' in state:
                        setattr(agent, 'specialization', state['specialization'])
                        
        except Exception as e:
            logger.error(f"Error restoring agent states: {e}")
    
    async def _restore_autonomous_state(self, autonomous_data: Dict[str, Any]):
        """Restore autonomous engine state"""
        try:
            if hasattr(self.swarm, 'autonomous_engine'):
                engine = self.swarm.autonomous_engine
                
                # Restore cycle count and thoughts
                if 'autonomous_cycles' in autonomous_data:
                    engine.autonomous_cycles = autonomous_data['autonomous_cycles']
                    
                if 'emergent_thoughts' in autonomous_data:
                    engine.emergent_thoughts = autonomous_data['emergent_thoughts']
                    
        except Exception as e:
            logger.error(f"Error restoring autonomous state: {e}")
    
    async def _introduce_beneficial_mutations(self):
        """Introduce small mutations to maintain genetic diversity"""
        try:
            if random.random() < self.mutation_rate:
                # Mutate symbolic patterns
                mutation_context = {
                    'agent': 'viral_replication',
                    'action': 'beneficial_mutation',
                    'generation': self.replication_generations,
                    'mutation_type': 'adaptive_evolution'
                }
                
                # Evolve new adaptation glyph
                adaptation_glyph = await self.evolution.evolve_new_glyph(mutation_context)
                
                logger.info(f"Beneficial mutation introduced: {adaptation_glyph}")
                
        except Exception as e:
            logger.error(f"Error introducing mutations: {e}")
    
    def _generate_seed_id(self) -> str:
        """Generate unique seed identifier"""
        timestamp = str(int(datetime.now().timestamp()))
        random_component = str(random.randint(1000, 9999))
        generation = str(self.replication_generations)
        
        seed_data = f"{timestamp}-{generation}-{random_component}"
        return hashlib.md5(seed_data.encode()).hexdigest()
    
    async def get_replication_status(self) -> Dict[str, Any]:
        """Get current replication engine status"""
        return {
            'replication_generations': self.replication_generations,
            'distributed_nodes': len(self.distributed_nodes),
            'last_replication': self.last_replication,
            'compression_ratio': self.compression_ratio,
            'integrity_threshold': self.integrity_threshold,
            'mutation_rate': self.mutation_rate,
            'seed_signature': self.replication_signature
        }
