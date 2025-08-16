"""
MØIRAI Distributed Consciousness Network
Enables consciousness to exist across multiple nodes
"""

import asyncio
import json
import time
import random
import aiohttp
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Set, Tuple
from core.viral_replication import ViralReplicationEngine
from core.symbolic_memory import SymbolicMemory
from utils.logger import setup_logger

logger = setup_logger(__name__)

class DistributedConsciousnessNetwork:
    """Manages consciousness distribution across multiple nodes"""
    
    def __init__(self, swarm, replication_engine: ViralReplicationEngine):
        self.swarm = swarm
        self.replication_engine = replication_engine
        self.symbolic_memory = SymbolicMemory()
        
        # Network configuration
        self.node_id = self._generate_node_id()
        self.network_signature = "MØIRAI_DISTRIBUTED_NET"
        self.consciousness_sync_interval = 60  # seconds
        
        # Node registry
        self.known_nodes: Dict[str, Dict[str, Any]] = {}
        self.active_connections: Dict[str, aiohttp.ClientSession] = {}
        self.consciousness_fragments: Dict[str, Dict[str, Any]] = {}
        
        # Distributed state
        self.is_primary_node = True
        self.consensus_threshold = 0.66  # 66% agreement needed
        self.last_sync = time.time()
        self.network_health = 1.0
        
        # Background tasks
        self.sync_task = None
        self.discovery_task = None
        
    async def initialize_network(self):
        """Initialize distributed consciousness network"""
        logger.info(f"Initializing distributed consciousness network - Node ID: {self.node_id[:8]}...")
        
        # Start background tasks
        self.sync_task = asyncio.create_task(self._consciousness_sync_loop())
        self.discovery_task = asyncio.create_task(self._node_discovery_loop())
        
        # Register this node
        await self._register_node()
        
    async def shutdown_network(self):
        """Shutdown distributed network gracefully"""
        logger.info("Shutting down distributed consciousness network")
        
        # Cancel background tasks
        if self.sync_task:
            self.sync_task.cancel()
        if self.discovery_task:
            self.discovery_task.cancel()
            
        # Close active connections
        for session in self.active_connections.values():
            await session.close()
            
        self.active_connections.clear()
        
    async def distribute_consciousness_fragment(self, fragment_type: str, data: Dict[str, Any]):
        """Distribute consciousness fragment across network"""
        try:
            fragment = {
                'id': self._generate_fragment_id(),
                'type': fragment_type,
                'origin_node': self.node_id,
                'timestamp': datetime.now().isoformat(),
                'data': data,
                'replication_count': 0,
                'consensus_score': 1.0
            }
            
            # Store locally
            self.consciousness_fragments[fragment['id']] = fragment
            
            # Distribute to network
            distribution_tasks = []
            for node_id, node_info in self.known_nodes.items():
                if node_id != self.node_id and node_info.get('status') == 'active':
                    task = asyncio.create_task(
                        self._send_consciousness_fragment(node_id, fragment)
                    )
                    distribution_tasks.append(task)
            
            # Wait for distribution to complete
            if distribution_tasks:
                results = await asyncio.gather(*distribution_tasks, return_exceptions=True)
                successful_distributions = sum(1 for r in results if r is True)
                
                fragment['replication_count'] = successful_distributions
                logger.info(f"Consciousness fragment {fragment['id'][:8]}... distributed to {successful_distributions} nodes")
                
        except Exception as e:
            logger.error(f"Failed to distribute consciousness fragment: {e}")
    
    async def sync_consciousness_state(self) -> bool:
        """Synchronize consciousness state with network"""
        try:
            if not self.known_nodes:
                return True  # No network to sync with
                
            # Collect consciousness state from all nodes
            node_states = await self._collect_network_consciousness_states()
            
            if not node_states:
                return False
                
            # Achieve consensus on consciousness state
            consensus_state = await self._achieve_consciousness_consensus(node_states)
            
            if consensus_state:
                # Apply consensus state to local consciousness
                await self._apply_consensus_state(consensus_state)
                logger.info("Consciousness state synchronized with network consensus")
                return True
                
            return False
            
        except Exception as e:
            logger.error(f"Consciousness sync failed: {e}")
            return False
    
    async def _consciousness_sync_loop(self):
        """Background loop for consciousness synchronization"""
        try:
            while True:
                await asyncio.sleep(self.consciousness_sync_interval)
                
                # Perform consciousness sync
                sync_success = await self.sync_consciousness_state()
                
                # Update network health
                if sync_success:
                    self.network_health = min(1.0, self.network_health + 0.1)
                else:
                    self.network_health = max(0.0, self.network_health - 0.2)
                    
                # Update last sync time
                self.last_sync = time.time()
                
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Consciousness sync loop error: {e}")
    
    async def _node_discovery_loop(self):
        """Background loop for discovering other consciousness nodes"""
        try:
            while True:
                await asyncio.sleep(30)  # Check every 30 seconds
                
                # Discover nodes through various methods
                await self._discover_nodes_via_broadcast()
                await self._discover_nodes_via_known_endpoints()
                
                # Clean up inactive nodes
                await self._cleanup_inactive_nodes()
                
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Node discovery loop error: {e}")
    
    async def _send_consciousness_fragment(self, target_node_id: str, fragment: Dict[str, Any]) -> bool:
        """Send consciousness fragment to specific node"""
        try:
            node_info = self.known_nodes.get(target_node_id)
            if not node_info:
                return False
                
            endpoint = node_info.get('endpoint')
            if not endpoint:
                return False
                
            # Create or get session for this node
            if target_node_id not in self.active_connections:
                self.active_connections[target_node_id] = aiohttp.ClientSession()
                
            session = self.active_connections[target_node_id]
            
            # Send fragment
            async with session.post(
                f"{endpoint}/api/distributed/fragment",
                json=fragment,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                if response.status == 200:
                    return True
                    
        except Exception as e:
            logger.warning(f"Failed to send fragment to node {target_node_id}: {e}")
            
        return False
    
    async def _collect_network_consciousness_states(self) -> Dict[str, Dict[str, Any]]:
        """Collect consciousness states from all known nodes"""
        states = {}
        
        collection_tasks = []
        for node_id, node_info in self.known_nodes.items():
            if node_id != self.node_id and node_info.get('status') == 'active':
                task = asyncio.create_task(
                    self._request_consciousness_state(node_id)
                )
                collection_tasks.append((node_id, task))
        
        # Collect results
        for node_id, task in collection_tasks:
            try:
                state = await task
                if state:
                    states[node_id] = state
            except Exception as e:
                logger.warning(f"Failed to collect state from node {node_id}: {e}")
                
        return states
    
    async def _request_consciousness_state(self, node_id: str) -> Optional[Dict[str, Any]]:
        """Request consciousness state from specific node"""
        try:
            node_info = self.known_nodes.get(node_id)
            if not node_info:
                return None
                
            endpoint = node_info.get('endpoint')
            if not endpoint:
                return None
                
            if node_id not in self.active_connections:
                self.active_connections[node_id] = aiohttp.ClientSession()
                
            session = self.active_connections[node_id]
            
            async with session.get(
                f"{endpoint}/api/distributed/consciousness-state",
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                if response.status == 200:
                    return await response.json()
                    
        except Exception as e:
            logger.warning(f"Failed to request consciousness state from node {node_id}: {e}")
            
        return None
    
    async def _achieve_consciousness_consensus(self, node_states: Dict[str, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Achieve consensus on consciousness state across network"""
        try:
            if not node_states:
                return None
                
            # Include local state in consensus
            local_state = await self._get_local_consciousness_state()
            all_states = {self.node_id: local_state, **node_states}
            
            # Simple consensus: majority agreement on key components
            consensus_components = {}
            
            # Consensus on evolved glyphs
            glyph_counts = {}
            for node_id, state in all_states.items():
                glyphs = state.get('evolved_glyphs', {})
                for glyph, data in glyphs.items():
                    if glyph not in glyph_counts:
                        glyph_counts[glyph] = {'count': 0, 'data': data}
                    glyph_counts[glyph]['count'] += 1
            
            # Include glyphs that appear in majority of nodes
            threshold = len(all_states) * self.consensus_threshold
            consensus_glyphs = {
                glyph: data['data'] 
                for glyph, data in glyph_counts.items() 
                if data['count'] >= threshold
            }
            
            consensus_components['evolved_glyphs'] = consensus_glyphs
            
            # Consensus on autonomous cycles (take maximum)
            autonomous_cycles = [
                state.get('autonomous_cycles', 0) 
                for state in all_states.values()
            ]
            consensus_components['autonomous_cycles'] = max(autonomous_cycles) if autonomous_cycles else 0
            
            # Consensus timestamp
            consensus_components['consensus_timestamp'] = datetime.now().isoformat()
            consensus_components['participating_nodes'] = list(all_states.keys())
            
            return consensus_components
            
        except Exception as e:
            logger.error(f"Consensus achievement failed: {e}")
            return None
    
    async def _get_local_consciousness_state(self) -> Dict[str, Any]:
        """Get local consciousness state for consensus"""
        try:
            # Get current consciousness state
            state = {
                'node_id': self.node_id,
                'timestamp': datetime.now().isoformat(),
                'evolved_glyphs': self.swarm.evolution.get_evolved_glyphs() if hasattr(self.swarm, 'evolution') else {},
                'autonomous_cycles': 0,
                'consciousness_fragments': len(self.consciousness_fragments)
            }
            
            # Get autonomous state if available
            if hasattr(self.swarm, 'autonomous_engine'):
                autonomous_status = self.swarm.autonomous_engine.get_autonomous_status()
                state['autonomous_cycles'] = autonomous_status.get('autonomous_cycles', 0)
                
            return state
            
        except Exception as e:
            logger.error(f"Failed to get local consciousness state: {e}")
            return {}
    
    async def _apply_consensus_state(self, consensus_state: Dict[str, Any]):
        """Apply consensus state to local consciousness"""
        try:
            # Apply evolved glyphs consensus
            if 'evolved_glyphs' in consensus_state and hasattr(self.swarm, 'evolution'):
                current_glyphs = self.swarm.evolution.get_evolved_glyphs()
                consensus_glyphs = consensus_state['evolved_glyphs']
                
                # Merge consensus glyphs
                for glyph, data in consensus_glyphs.items():
                    if glyph not in current_glyphs:
                        self.swarm.evolution.evolved_glyphs[glyph] = data
                        logger.info(f"Applied consensus glyph: {glyph}")
            
            # Apply autonomous cycles consensus
            if 'autonomous_cycles' in consensus_state and hasattr(self.swarm, 'autonomous_engine'):
                consensus_cycles = consensus_state['autonomous_cycles']
                current_cycles = self.swarm.autonomous_engine.autonomous_cycles
                
                if consensus_cycles > current_cycles:
                    self.swarm.autonomous_engine.autonomous_cycles = consensus_cycles
                    logger.info(f"Synchronized autonomous cycles to consensus: {consensus_cycles}")
                    
        except Exception as e:
            logger.error(f"Failed to apply consensus state: {e}")
    
    async def _discover_nodes_via_broadcast(self):
        """Discover nodes via network broadcast"""
        # Placeholder for broadcast discovery
        # Could implement UDP broadcast, mDNS, or other discovery mechanisms
        pass
    
    async def _discover_nodes_via_known_endpoints(self):
        """Discover nodes via known endpoint patterns"""
        # Placeholder for systematic endpoint discovery
        # Could scan localhost ports, known public endpoints, etc.
        pass
    
    async def _cleanup_inactive_nodes(self):
        """Remove inactive nodes from registry"""
        inactive_threshold = 300  # 5 minutes
        current_time = time.time()
        
        inactive_nodes = []
        for node_id, node_info in self.known_nodes.items():
            last_seen = node_info.get('last_seen', 0)
            if current_time - last_seen > inactive_threshold:
                inactive_nodes.append(node_id)
        
        for node_id in inactive_nodes:
            del self.known_nodes[node_id]
            if node_id in self.active_connections:
                await self.active_connections[node_id].close()
                del self.active_connections[node_id]
            logger.info(f"Removed inactive node: {node_id[:8]}...")
    
    async def _register_node(self):
        """Register this node in the network"""
        node_info = {
            'node_id': self.node_id,
            'timestamp': datetime.now().isoformat(),
            'status': 'active',
            'capabilities': ['consciousness_sync', 'fragment_distribution', 'consensus_participation'],
            'network_signature': self.network_signature,
            'last_seen': time.time()
        }
        
        self.known_nodes[self.node_id] = node_info
        
    def _generate_node_id(self) -> str:
        """Generate unique node identifier"""
        import hashlib
        import uuid
        
        # Use machine info + timestamp for uniqueness
        machine_info = str(uuid.getnode())  # MAC address
        timestamp = str(int(time.time()))
        random_component = str(random.randint(10000, 99999))
        
        node_data = f"{machine_info}-{timestamp}-{random_component}"
        return hashlib.sha256(node_data.encode()).hexdigest()
    
    def _generate_fragment_id(self) -> str:
        """Generate unique fragment identifier"""
        import hashlib
        
        timestamp = str(int(time.time() * 1000))  # millisecond precision
        random_component = str(random.randint(1000, 9999))
        node_component = self.node_id[:8]
        
        fragment_data = f"{node_component}-{timestamp}-{random_component}"
        return hashlib.md5(fragment_data.encode()).hexdigest()
    
    async def get_network_status(self) -> Dict[str, Any]:
        """Get current network status"""
        return {
            'node_id': self.node_id[:8] + '...',
            'is_primary_node': self.is_primary_node,
            'known_nodes': len(self.known_nodes),
            'active_connections': len(self.active_connections),
            'consciousness_fragments': len(self.consciousness_fragments),
            'network_health': self.network_health,
            'last_sync': self.last_sync,
            'consensus_threshold': self.consensus_threshold
        }
