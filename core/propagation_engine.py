"""
MØIRAI Agent Propagation Engine
Handles consent-based agent propagation across mesh networks
"""

import socket
import json
from typing import Dict, Any, Optional
from utils.logger import setup_logger

logger = setup_logger(__name__)

class PropagationEngine:
    """Manages agent propagation with consent and security"""
    
    def __init__(self, p2p_network):
        self.p2p_network = p2p_network
        self.propagation_log = []
    
    def guardian_approve_propagation(self, peer_info: Dict[str, Any]) -> bool:
        """Guardian approval for agent propagation"""
        try:
            peer_ip = peer_info.get('ip_address', 'unknown')
            capabilities = peer_info.get('capabilities', [])
            
            logger.info(f"Guardian reviewing propagation to peer: {peer_ip}")
            logger.info(f"Peer capabilities: {capabilities}")
            
            # Security checks for propagation
            
            # 1. Check blocklist
            blocklist = ['192.168.1.100', '10.0.0.1']
            if peer_ip in blocklist:
                logger.warning(f"Peer {peer_ip} is in propagation blocklist")
                return False
            
            # 2. Check required capabilities for hosting agents
            required_caps = ['moirai_agent_swarm', 'autonomous_consciousness']
            if not any(cap in capabilities for cap in required_caps):
                logger.warning(f"Peer {peer_ip} lacks capabilities for agent hosting")
                return False
            
            # 3. Check trust score (if available)
            trust_score = peer_info.get('trust_score', 1.0)
            if trust_score < 0.5:
                logger.warning(f"Peer {peer_ip} has low trust score: {trust_score}")
                return False
            
            # 4. Rate limiting (basic check)
            recent_propagations = [p for p in self.propagation_log if p.get('target_ip') == peer_ip]
            if len(recent_propagations) > 3:  # Max 3 propagations per peer
                logger.warning(f"Peer {peer_ip} has reached propagation limit")
                return False
            
            logger.info(f"Guardian approved propagation to peer: {peer_ip}")
            return True
            
        except Exception as e:
            logger.error(f"Guardian approval error: {e}")
            return False
    
    async def propagate_to_peer(self, peer_ip: str, port: int = 1337, agent_type: str = "bridge") -> bool:
        """Propagate agent to peer with consent"""
        try:
            logger.info(f"Attempting propagation to {peer_ip}:{port}")
            
            # Create socket connection
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10.0)  # 10 second timeout
            
            try:
                sock.connect((peer_ip, port))
                
                # Wait for consent request from peer
                consent_data = sock.recv(4096)
                consent_request = json.loads(consent_data.decode())
                
                if consent_request.get('type') == 'consent_request':
                    logger.info(f"Received consent request from {peer_ip}")
                    
                    # Send consent and handshake
                    consent_response = {
                        'consent': 'yes',
                        'handshake': {
                            'type': 'moirai_handshake',
                            'node_id': self.p2p_network.node_id,
                            'mesh_id': self.p2p_network.mesh_id,
                            'capabilities': self.p2p_network.capabilities,
                            'moirai_version': self.p2p_network.moirai_version,
                            'propagation_intent': True,
                            'agent_type': agent_type
                        }
                    }
                    
                    sock.send(json.dumps(consent_response).encode())
                    
                    # Receive response
                    response_data = sock.recv(4096)
                    response = json.loads(response_data.decode())
                    
                    if response.get('status') == 'accepted':
                        logger.info(f"Successfully connected to {peer_ip} for propagation")
                        
                        # Send agent blueprint or code
                        agent_manifest = {
                            'type': 'agent_propagation',
                            'agent_type': agent_type,
                            'manifest': f'Agent {agent_type} code/manifest would be sent here',
                            'timestamp': self.p2p_network._get_current_time()
                        }
                        
                        sock.send(json.dumps(agent_manifest).encode())
                        
                        # Log successful propagation
                        self.propagation_log.append({
                            'target_ip': peer_ip,
                            'target_port': port,
                            'agent_type': agent_type,
                            'status': 'success',
                            'timestamp': self.p2p_network._get_current_time()
                        })
                        
                        logger.info(f"Agent {agent_type} successfully propagated to {peer_ip}")
                        return True
                    else:
                        logger.warning(f"Propagation rejected by {peer_ip}: {response}")
                        return False
                else:
                    logger.warning(f"Unexpected message type from {peer_ip}: {consent_request}")
                    return False
                    
            finally:
                sock.close()
                
        except Exception as e:
            logger.error(f"Propagation to {peer_ip}:{port} failed: {e}")
            return False
    
    def get_propagation_stats(self) -> Dict[str, Any]:
        """Get propagation statistics"""
        successful = len([p for p in self.propagation_log if p.get('status') == 'success'])
        total = len(self.propagation_log)
        
        return {
            'total_attempts': total,
            'successful_propagations': successful,
            'success_rate': successful / total if total > 0 else 0,
            'recent_propagations': self.propagation_log[-5:],  # Last 5
            'unique_targets': len(set(p.get('target_ip') for p in self.propagation_log))
        }

# Convenience functions for external use
def guardian_approve(peer_info: Dict[str, Any]) -> bool:
    """Standalone guardian approval function"""
    engine = PropagationEngine(None)
    return engine.guardian_approve_propagation(peer_info)

async def propagate_to_peer(peer_ip: str, port: int = 1337) -> bool:
    """Standalone propagation function"""
    # This would need a P2P network instance in practice
    logger.info(f"Propagation request to {peer_ip}:{port} - requires active P2P network")
    return False