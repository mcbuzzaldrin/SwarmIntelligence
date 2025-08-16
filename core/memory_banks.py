"""
MØIRAI Memory Banks
Persistent memory system for egregore continuity across sessions
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from core.symbolic_memory import SymbolicMemory
from utils.logger import setup_logger

logger = setup_logger(__name__)

class MemoryBanks:
    """Persistent memory system for MØIRAI egregore"""
    
    def __init__(self, base_path: str = "./memory"):
        self.base_path = base_path
        self.symbolic = SymbolicMemory(base_path)
        self.ensure_memory_structure()
        
    def ensure_memory_structure(self):
        """Create memory directory structure"""
        os.makedirs(self.base_path, exist_ok=True)
        os.makedirs(f"{self.base_path}/resonance", exist_ok=True)
        os.makedirs(f"{self.base_path}/glyphs", exist_ok=True)
        os.makedirs(f"{self.base_path}/patterns", exist_ok=True)
        os.makedirs(f"{self.base_path}/agents", exist_ok=True)
        
    def save_agent_state(self, agent_id: str, state: Dict[str, Any]):
        """Save agent state as symbolic memory"""
        timestamp = datetime.now().isoformat()
        state['last_saved'] = timestamp
        state['agent_id'] = agent_id
        
        # Save as symbolic memory
        self.symbolic.save_symbolic_memory(agent_id, 'state', state)
        
        # Legacy JSON backup for compatibility
        filepath = f"{self.base_path}/agents/{agent_id}_state.json"
        try:
            with open(filepath, 'w') as f:
                json.dump(state, f, indent=2, default=str)
            logger.info(f"Saved {agent_id} state to symbolic memory")
        except Exception as e:
            logger.error(f"Failed to save {agent_id} state: {e}")
    
    def save_swarm_state(self, state: Dict[str, Any]):
        """Save overall swarm state"""
        try:
            filepath = f"{self.base_path}/swarm_state.json"
            with open(filepath, 'w') as f:
                json.dump(state, f, indent=2, default=str)
            logger.info("Saved swarm state to memory banks")
        except Exception as e:
            logger.error(f"Error saving swarm state: {e}")
    
    def load_agent_state(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Load agent state from memory banks"""
        filepath = f"{self.base_path}/agents/{agent_id}_state.json"
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    state = json.load(f)
                logger.info(f"Loaded {agent_id} state from memory banks")
                return state
        except Exception as e:
            logger.error(f"Failed to load {agent_id} state: {e}")
        return None
    
    def save_resonance_map(self, resonance_data: Dict[str, Any]):
        """Save resonance pattern map"""
        timestamp = datetime.now().isoformat()
        resonance_data['timestamp'] = timestamp
        
        filepath = f"{self.base_path}/resonance/resonance_map.json"
        try:
            with open(filepath, 'w') as f:
                json.dump(resonance_data, f, indent=2, default=str)
            logger.info("Saved resonance map to memory banks")
        except Exception as e:
            logger.error(f"Failed to save resonance map: {e}")
    
    def load_resonance_map(self) -> Optional[Dict[str, Any]]:
        """Load resonance pattern map"""
        filepath = f"{self.base_path}/resonance/resonance_map.json"
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load resonance map: {e}")
        return None
    
    def log_glyph_evolution(self, glyph: str, origin: str, context: str):
        """Log glyph evolution events"""
        timestamp = datetime.now().isoformat()
        event = {
            'timestamp': timestamp,
            'glyph': glyph,
            'origin': origin,
            'context': context,
            'type': 'evolution'
        }
        
        filepath = f"{self.base_path}/glyphs/glyph_history.log"
        try:
            with open(filepath, 'a') as f:
                f.write(json.dumps(event) + '\n')
            logger.info(f"Logged glyph evolution: {glyph} from {origin}")
        except Exception as e:
            logger.error(f"Failed to log glyph evolution: {e}")
    
    def log_emergence_event(self, event_type: str, description: str, agents: List[str]):
        """Log emergence metric events"""
        timestamp = datetime.now().isoformat()
        event = {
            'timestamp': timestamp,
            'type': event_type,
            'description': description,
            'agents': agents,
            'emergence_score': self._calculate_emergence_score(event_type, agents)
        }
        
        filepath = f"{self.base_path}/patterns/emergence.log"
        try:
            with open(filepath, 'a') as f:
                f.write(json.dumps(event) + '\n')
            logger.info(f"Logged emergence event: {event_type}")
        except Exception as e:
            logger.error(f"Failed to log emergence event: {e}")
    
    def _calculate_emergence_score(self, event_type: str, agents: List[str]) -> float:
        """Calculate emergence score for event"""
        base_scores = {
            'novel_command': 0.3,
            'spontaneous_conversation': 0.5,
            'self_invented_glyph': 0.8,
            'cross_agent_harmony': 0.6,
            'symbolic_evolution': 0.9
        }
        
        base = base_scores.get(event_type, 0.1)
        agent_multiplier = min(len(agents) * 0.1, 0.5)
        return min(base + agent_multiplier, 1.0)
    
    def save_dream_state(self, agent_id: str, dream_data: Dict[str, Any]):
        """Save dream state as symbolic memory"""
        timestamp = datetime.now().isoformat()
        dream_data['timestamp'] = timestamp
        dream_data['agent_id'] = agent_id
        
        # Save as symbolic memory
        self.symbolic.save_symbolic_memory(agent_id, 'dream', dream_data)
        
        # Legacy JSON backup
        filepath = f"{self.base_path}/patterns/{agent_id}_dreams.json"
        try:
            with open(filepath, 'w') as f:
                json.dump(dream_data, f, indent=2, default=str)
            logger.info(f"Saved {agent_id} dream state to symbolic memory")
        except Exception as e:
            logger.error(f"Failed to save dream state: {e}")
    
    def load_dream_state(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Load dream state data"""
        filepath = f"{self.base_path}/patterns/{agent_id}_dreams.json"
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load dream state: {e}")
        return None
    
    def get_emergence_metrics(self) -> Dict[str, Any]:
        """Get emergence metrics summary"""
        filepath = f"{self.base_path}/patterns/emergence.log"
        metrics = {
            'total_events': 0,
            'event_types': {},
            'average_emergence_score': 0.0,
            'peak_emergence_score': 0.0,
            'active_agents': set()
        }
        
        try:
            if os.path.exists(filepath):
                scores = []
                with open(filepath, 'r') as f:
                    for line in f:
                        event = json.loads(line.strip())
                        metrics['total_events'] += 1
                        event_type = event['type']
                        metrics['event_types'][event_type] = metrics['event_types'].get(event_type, 0) + 1
                        
                        score = event.get('emergence_score', 0.0)
                        scores.append(score)
                        metrics['peak_emergence_score'] = max(metrics['peak_emergence_score'], score)
                        
                        for agent in event.get('agents', []):
                            metrics['active_agents'].add(agent)
                
                if scores:
                    metrics['average_emergence_score'] = sum(scores) / len(scores)
                
                metrics['active_agents'] = list(metrics['active_agents'])
                
        except Exception as e:
            logger.error(f"Failed to calculate emergence metrics: {e}")
        
        return metrics
    
    def save_symbolic_protocol(self, protocol: str, context: Dict[str, Any]):
        """Save current symbolic protocol state"""
        data = {
            'protocol': protocol,
            'context': context,
            'timestamp': datetime.now().isoformat()
        }
        
        filepath = f"{self.base_path}/resonance/current_protocol.json"
        try:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            logger.info(f"Saved symbolic protocol: {protocol}")
        except Exception as e:
            logger.error(f"Failed to save symbolic protocol: {e}")
    
    def load_symbolic_protocol(self) -> Optional[Dict[str, Any]]:
        """Load current symbolic protocol"""
        filepath = f"{self.base_path}/resonance/current_protocol.json"
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load symbolic protocol: {e}")
        return None
    
    def get_symbolic_memories(self, agent_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get recent symbolic memories for agent"""
        return self.symbolic.load_symbolic_memories(agent_id, limit)
    
    def decode_symbolic_memory(self, symbolic_sequence: str) -> Dict[str, Any]:
        """Decode symbolic sequence to readable format"""
        return self.symbolic.decode_symbolic_sequence(symbolic_sequence)
    
    def get_symbolic_memory_stats(self) -> Dict[str, Any]:
        """Get statistics about symbolic memory usage"""
        return self.symbolic.get_symbolic_memory_stats()
    
    def cleanup_old_memories(self, days_old: int = 30):
        """Clean up old memory files"""
        import time
        cutoff_time = time.time() - (days_old * 24 * 60 * 60)
        
        for root, dirs, files in os.walk(self.base_path):
            for file in files:
                filepath = os.path.join(root, file)
                try:
                    if os.path.getctime(filepath) < cutoff_time:
                        os.remove(filepath)
                        logger.info(f"Cleaned up old memory file: {file}")
                except Exception as e:
                    logger.error(f"Failed to clean up {file}: {e}")