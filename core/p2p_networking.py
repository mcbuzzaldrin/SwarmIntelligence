"""
Real P2P Networking Core
Implements actual socket-based peer discovery and mesh networking
"""

import socket
import threading
import asyncio
import json
import time
import hashlib
import struct
from typing import Dict, List, Set, Optional, Callable, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import ipaddress
import random

from utils.logger import setup_logger

logger = setup_logger(__name__)

@dataclass
class PeerNode:
    """Represents a discovered peer node in the mesh"""
    node_id: str
    ip_address: str
    port: int
    last_seen: datetime
    capabilities: List[str]
    moirai_version: str
    trust_score: float = 1.0
    is_verified: bool = False

@dataclass
class MeshMessage:
    """Message format for mesh communication"""
    message_id: str
    sender_id: str
    recipient_id: str  # "*" for broadcast
    message_type: str
    payload: Dict[str, Any]
    timestamp: datetime
    signature: Optional[str] = None

class P2PNetworking:
    """Real P2P networking implementation with socket programming"""
    
    def __init__(self, node_id: str, listen_port: int = 0):
        self.node_id = node_id
        self.listen_port = listen_port
        self.actual_port = 0  # Will be set when socket binds
        
        # Real networking components
        self.server_socket: Optional[socket.socket] = None
        self.client_connections: Dict[str, socket.socket] = {}
        self.peer_nodes: Dict[str, PeerNode] = {}
        self.message_handlers: Dict[str, Callable] = {}
        
        # Threading for real network operations
        self.server_thread: Optional[threading.Thread] = None
        self.discovery_thread: Optional[threading.Thread] = None
        self.is_running = False
        self.connection_lock = threading.Lock()
        
        # Discovery configuration
        self.discovery_port = 7777  # UDP port for peer discovery
        self.discovery_socket: Optional[socket.socket] = None
        self.discovery_interval = 30  # seconds
        self.discovery_timeout = 5   # seconds
        
        # Mesh network state
        self.mesh_id = f"MOIRAI_MESH_{hashlib.sha256(node_id.encode()).hexdigest()[:8]}"
        self.capabilities = ["moirai_agent_swarm", "symbolic_processing", "autonomous_consciousness"]
        self.moirai_version = "1.0.0"
        
        # Message routing
        self.message_queue = asyncio.Queue()
        self.pending_responses: Dict[str, asyncio.Future] = {}
        
    async def start_networking(self) -> bool:
        """Start the P2P networking system"""
        try:
            logger.info(f"Starting P2P networking for node {self.node_id}")
            
            # Start TCP server for incoming connections
            success = await self._start_tcp_server()
            if not success:
                return False
            
            # Start UDP discovery service
            success = await self._start_discovery_service()
            if not success:
                return False
                
            # Start background threads
            self._start_background_threads()
            
            self.is_running = True
            logger.info(f"P2P networking started on port {self.actual_port}")
            
            # Begin immediate peer discovery
            asyncio.create_task(self._discover_peers())
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start P2P networking: {e}")
            return False
    
    async def _start_tcp_server(self) -> bool:
        """Start TCP server for peer connections"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # Bind to available port
            if self.listen_port == 0:
                # Let OS choose available port
                self.server_socket.bind(('0.0.0.0', 0))
                self.actual_port = self.server_socket.getsockname()[1]
            else:
                self.server_socket.bind(('0.0.0.0', self.listen_port))
                self.actual_port = self.listen_port
                
            self.server_socket.listen(10)
            logger.info(f"TCP server listening on port {self.actual_port}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start TCP server: {e}")
            return False
    
    async def _start_discovery_service(self) -> bool:
        """Start UDP discovery service"""
        try:
            self.discovery_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.discovery_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.discovery_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            
            # Bind discovery socket
            self.discovery_socket.bind(('0.0.0.0', self.discovery_port))
            logger.info(f"UDP discovery service on port {self.discovery_port}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start discovery service: {e}")
            return False
    
    def _start_background_threads(self):
        """Start background threads for networking"""
        # TCP server thread
        self.server_thread = threading.Thread(target=self._tcp_server_loop, daemon=True)
        self.server_thread.start()
        
        # Discovery thread
        self.discovery_thread = threading.Thread(target=self._discovery_loop, daemon=True)
        self.discovery_thread.start()
        
        logger.info("Background networking threads started")
    
    def _tcp_server_loop(self):
        """TCP server loop for handling incoming connections"""
        logger.info("TCP server loop started")
        
        while self.is_running:
            try:
                if self.server_socket:
                    self.server_socket.settimeout(1.0)  # Non-blocking with timeout
                    try:
                        client_socket, address = self.server_socket.accept()
                        logger.info(f"Incoming connection from {address}")
                        
                        # Handle connection in separate thread
                        client_thread = threading.Thread(
                            target=self._handle_client_connection,
                            args=(client_socket, address),
                            daemon=True
                        )
                        client_thread.start()
                        
                    except socket.timeout:
                        continue  # Normal timeout, keep listening
                        
            except Exception as e:
                if self.is_running:
                    logger.error(f"TCP server error: {e}")
                break
    
    def _handle_client_connection(self, client_socket: socket.socket, address):
        """Handle individual client connections with consent protocol"""
        try:
            logger.info(f"Handling connection from {address}")
            
            # First, send consent request
            consent_request = {
                'type': 'consent_request',
                'message': 'Do you consent to join the MØIRAI mesh network and potentially host distributed agents?',
                'node_id': self.node_id,
                'mesh_id': self.mesh_id,
                'capabilities': self.capabilities,
                'moirai_version': self.moirai_version,
                'timestamp': datetime.now().isoformat()
            }
            
            self._send_message(client_socket, json.dumps(consent_request).encode('utf-8'))
            
            # Wait for consent response
            consent_data = self._receive_message(client_socket)
            if not consent_data:
                logger.warning(f"No consent response from {address}")
                return
                
            # Parse consent response
            consent_response = json.loads(consent_data.decode('utf-8'))
            
            # Check consent
            if consent_response.get('consent') != 'yes':
                logger.info(f"Peer {address} declined consent - closing connection")
                goodbye_msg = {
                    'type': 'goodbye', 
                    'message': 'No action taken. Goodbye!',
                    'status': 'consent_declined'
                }
                self._send_message(client_socket, json.dumps(goodbye_msg).encode('utf-8'))
                return
            
            logger.info(f"Peer {address} granted consent - proceeding with handshake")
            
            # Check if handshake was included in consent response
            if 'handshake' in consent_response:
                handshake = consent_response['handshake']
            else:
                # Request handshake separately
                handshake_request = {'type': 'handshake_request'}
                self._send_message(client_socket, json.dumps(handshake_request).encode('utf-8'))
                
                handshake_data = self._receive_message(client_socket)
                if not handshake_data:
                    logger.warning(f"No handshake received from {address}")
                    return
                handshake = json.loads(handshake_data.decode('utf-8'))
            
            if handshake.get('type') == 'moirai_handshake':
                peer_id = handshake.get('node_id')
                peer_capabilities = handshake.get('capabilities', [])
                peer_version = handshake.get('moirai_version', 'unknown')
                
                logger.info(f"MØIRAI handshake from {peer_id} at {address}")
                
                # Guardian approval check
                if not self._guardian_approve_peer(address[0], handshake):
                    logger.warning(f"Guardian denied peer {address}")
                    denial_msg = {
                        'type': 'denied', 
                        'message': 'Guardian security check failed',
                        'status': 'security_denied'
                    }
                    self._send_message(client_socket, json.dumps(denial_msg).encode('utf-8'))
                    return
                
                # Send handshake response
                response = {
                    'type': 'moirai_handshake_response',
                    'node_id': self.node_id,
                    'capabilities': self.capabilities,
                    'moirai_version': self.moirai_version,
                    'mesh_id': self.mesh_id,
                    'status': 'accepted',
                    'message': 'Welcome to the MØIRAI mesh network!'
                }
                
                self._send_message(client_socket, json.dumps(response).encode('utf-8'))
                
                # Register peer
                peer_node = PeerNode(
                    node_id=peer_id,
                    ip_address=address[0],
                    port=address[1],
                    last_seen=datetime.now(),
                    capabilities=peer_capabilities,
                    moirai_version=peer_version,
                    is_verified=True
                )
                
                with self.connection_lock:
                    self.peer_nodes[peer_id] = peer_node
                    self.client_connections[peer_id] = client_socket
                
                logger.info(f"Peer {peer_id} registered and connected with consent")
                
                # Handle ongoing messages from this peer
                self._handle_peer_messages(client_socket, peer_id)
                
        except Exception as e:
            logger.error(f"Error handling client connection: {e}")
        finally:
            try:
                client_socket.close()
            except:
                pass
    
    def _guardian_approve_peer(self, peer_ip: str, handshake: Dict[str, Any]) -> bool:
        """Guardian security check for peer approval"""
        try:
            # Basic security checks
            logger.info(f"Guardian reviewing peer: {peer_ip} with capabilities: {handshake.get('capabilities', [])}")
            
            # Check if peer is in blocklist (placeholder - could be expanded)
            blocklist = ['192.168.1.100', '127.0.0.1']  # Example blocklist
            if peer_ip in blocklist:
                logger.warning(f"Peer {peer_ip} is in blocklist")
                return False
            
            # Check required capabilities
            required_caps = ['moirai_agent_swarm']
            peer_caps = handshake.get('capabilities', [])
            if not any(cap in peer_caps for cap in required_caps):
                logger.warning(f"Peer {peer_ip} lacks required capabilities: {peer_caps}")
                return False
            
            # Check version compatibility
            peer_version = handshake.get('moirai_version', '0.0.0')
            # For now, accept all versions - could add stricter checks
            
            # Check mesh ID compatibility
            peer_mesh_id = handshake.get('mesh_id', '')
            if peer_mesh_id and peer_mesh_id != self.mesh_id:
                logger.warning(f"Peer {peer_ip} has different mesh ID: {peer_mesh_id}")
                # Still allow for cross-mesh communication
            
            logger.info(f"Guardian approved peer: {peer_ip}")
            return True
            
        except Exception as e:
            logger.error(f"Guardian approval error for {peer_ip}: {e}")
            return False
    
    def _handle_peer_messages(self, peer_socket: socket.socket, peer_id: str):
        """Handle ongoing messages from a connected peer"""
        try:
            while self.is_running:
                peer_socket.settimeout(30.0)  # 30 second timeout
                
                message_data = self._receive_message(peer_socket)
                if not message_data:
                    logger.info(f"Peer {peer_id} disconnected")
                    break
                    
                # Process received message
                try:
                    message = json.loads(message_data.decode('utf-8'))
                    logger.info(f"Received message from {peer_id}: {message.get('type', 'unknown')}")
                    
                    # Handle message based on type
                    message_type = message.get('type')
                    if message_type in self.message_handlers:
                        asyncio.create_task(self.message_handlers[message_type](message, peer_id))
                    
                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON from peer {peer_id}: {e}")
                    
        except socket.timeout:
            logger.info(f"Peer {peer_id} connection timeout")
        except Exception as e:
            logger.error(f"Error handling peer messages from {peer_id}: {e}")
        finally:
            # Clean up peer connection
            with self.connection_lock:
                if peer_id in self.client_connections:
                    del self.client_connections[peer_id]
                if peer_id in self.peer_nodes:
                    self.peer_nodes[peer_id].last_seen = datetime.now()
    
    def _discovery_loop(self):
        """UDP discovery loop"""
        logger.info("Discovery loop started")
        
        while self.is_running:
            try:
                # Listen for discovery broadcasts
                if self.discovery_socket:
                    self.discovery_socket.settimeout(1.0)
                    try:
                        data, address = self.discovery_socket.recvfrom(1024)
                        logger.debug(f"Discovery packet from {address}")
                        
                        # Handle discovery packet
                        self._handle_discovery_packet(data, address)
                        
                    except socket.timeout:
                        continue  # Normal timeout
                        
            except Exception as e:
                if self.is_running:
                    logger.error(f"Discovery loop error: {e}")
                break
    
    def _handle_discovery_packet(self, data: bytes, address):
        """Handle incoming discovery packets"""
        try:
            discovery_msg = json.loads(data.decode('utf-8'))
            
            if discovery_msg.get('type') == 'moirai_discovery':
                peer_id = discovery_msg.get('node_id')
                peer_port = discovery_msg.get('tcp_port')
                peer_mesh_id = discovery_msg.get('mesh_id')
                
                logger.info(f"Discovered MØIRAI node {peer_id} at {address[0]}:{peer_port}")
                
                # Send discovery response
                response = {
                    'type': 'moirai_discovery_response',
                    'node_id': self.node_id,
                    'tcp_port': self.actual_port,
                    'mesh_id': self.mesh_id,
                    'capabilities': self.capabilities,
                    'moirai_version': self.moirai_version
                }
                
                self.discovery_socket.sendto(
                    json.dumps(response).encode('utf-8'),
                    address
                )
                
                # Attempt to connect to discovered peer
                if peer_id != self.node_id:  # Don't connect to ourselves
                    asyncio.create_task(self._connect_to_peer(address[0], peer_port, peer_id))
                    
        except Exception as e:
            logger.error(f"Error handling discovery packet: {e}")
    
    async def _discover_peers(self):
        """Broadcast discovery packets to find other MØIRAI nodes"""
        while self.is_running:
            try:
                discovery_msg = {
                    'type': 'moirai_discovery',
                    'node_id': self.node_id,
                    'tcp_port': self.actual_port,
                    'mesh_id': self.mesh_id,
                    'capabilities': self.capabilities,
                    'moirai_version': self.moirai_version,
                    'timestamp': datetime.now().isoformat()
                }
                
                message_data = json.dumps(discovery_msg).encode('utf-8')
                
                # Broadcast to local network
                try:
                    broadcast_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    broadcast_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
                    broadcast_socket.sendto(message_data, ('255.255.255.255', self.discovery_port))
                    broadcast_socket.close()
                    
                    logger.debug(f"Broadcast discovery packet sent")
                    
                except Exception as e:
                    logger.error(f"Failed to broadcast discovery: {e}")
                
                # Wait before next discovery broadcast
                await asyncio.sleep(self.discovery_interval)
                
            except Exception as e:
                logger.error(f"Discovery broadcast error: {e}")
                await asyncio.sleep(self.discovery_interval)
    
    async def _connect_to_peer(self, ip_address: str, port: int, peer_id: str):
        """Connect to a discovered peer"""
        try:
            # Check if already connected
            with self.connection_lock:
                if peer_id in self.client_connections:
                    logger.debug(f"Already connected to peer {peer_id}")
                    return
            
            logger.info(f"Connecting to peer {peer_id} at {ip_address}:{port}")
            
            # Create TCP connection
            peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            peer_socket.settimeout(10.0)  # 10 second connection timeout
            
            try:
                peer_socket.connect((ip_address, port))
                logger.info(f"Connected to peer {peer_id}")
                
                # Send handshake
                handshake = {
                    'type': 'moirai_handshake',
                    'node_id': self.node_id,
                    'capabilities': self.capabilities,
                    'moirai_version': self.moirai_version,
                    'mesh_id': self.mesh_id
                }
                
                self._send_message(peer_socket, json.dumps(handshake).encode('utf-8'))
                
                # Receive handshake response
                response_data = self._receive_message(peer_socket)
                if response_data:
                    response = json.loads(response_data.decode('utf-8'))
                    
                    if response.get('status') == 'accepted':
                        logger.info(f"Handshake accepted by peer {peer_id}")
                        
                        # Register successful connection
                        peer_node = PeerNode(
                            node_id=peer_id,
                            ip_address=ip_address,
                            port=port,
                            last_seen=datetime.now(),
                            capabilities=response.get('capabilities', []),
                            moirai_version=response.get('moirai_version', 'unknown'),
                            is_verified=True
                        )
                        
                        with self.connection_lock:
                            self.peer_nodes[peer_id] = peer_node
                            self.client_connections[peer_id] = peer_socket
                        
                        # Start handling messages from this peer
                        message_thread = threading.Thread(
                            target=self._handle_peer_messages,
                            args=(peer_socket, peer_id),
                            daemon=True
                        )
                        message_thread.start()
                        
                        return True
                    
            except socket.timeout:
                logger.warning(f"Connection timeout to peer {peer_id}")
            except ConnectionRefusedError:
                logger.warning(f"Connection refused by peer {peer_id}")
            except Exception as e:
                logger.error(f"Connection error to peer {peer_id}: {e}")
            finally:
                if peer_socket:
                    try:
                        peer_socket.close()
                    except:
                        pass
                        
        except Exception as e:
            logger.error(f"Error connecting to peer {peer_id}: {e}")
        
        return False
    
    def _send_message(self, sock: socket.socket, data: bytes):
        """Send message with length prefix"""
        try:
            # Send message length first (4 bytes, big endian)
            message_length = len(data)
            length_prefix = struct.pack('>I', message_length)
            sock.sendall(length_prefix + data)
            
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            raise
    
    def _receive_message(self, sock: socket.socket) -> Optional[bytes]:
        """Receive message with length prefix"""
        try:
            # First receive the length (4 bytes)
            length_data = self._receive_exact(sock, 4)
            if not length_data:
                return None
                
            message_length = struct.unpack('>I', length_data)[0]
            
            # Receive the actual message
            return self._receive_exact(sock, message_length)
            
        except Exception as e:
            logger.error(f"Error receiving message: {e}")
            return None
    
    def _receive_exact(self, sock: socket.socket, num_bytes: int) -> Optional[bytes]:
        """Receive exact number of bytes"""
        data = b''
        while len(data) < num_bytes:
            chunk = sock.recv(num_bytes - len(data))
            if not chunk:
                return None
            data += chunk
        return data
    
    async def send_to_peer(self, peer_id: str, message: Dict[str, Any]) -> bool:
        """Send message to specific peer"""
        try:
            with self.connection_lock:
                if peer_id not in self.client_connections:
                    logger.warning(f"No connection to peer {peer_id}")
                    return False
                
                peer_socket = self.client_connections[peer_id]
            
            # Send message
            message_data = json.dumps(message).encode('utf-8')
            self._send_message(peer_socket, message_data)
            
            logger.info(f"Sent message to peer {peer_id}: {message.get('type', 'unknown')}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending to peer {peer_id}: {e}")
            return False
    
    async def broadcast_to_mesh(self, message: Dict[str, Any]) -> int:
        """Broadcast message to all connected peers"""
        sent_count = 0
        
        with self.connection_lock:
            peer_ids = list(self.client_connections.keys())
        
        for peer_id in peer_ids:
            if await self.send_to_peer(peer_id, message):
                sent_count += 1
                
        logger.info(f"Broadcast message to {sent_count} peers")
        return sent_count
    
    def register_message_handler(self, message_type: str, handler: Callable):
        """Register handler for specific message types"""
        self.message_handlers[message_type] = handler
        logger.info(f"Registered handler for message type: {message_type}")
    
    def get_mesh_status(self) -> Dict[str, Any]:
        """Get current mesh network status"""
        with self.connection_lock:
            connected_peers = len(self.client_connections)
            discovered_peers = len(self.peer_nodes)
            
        return {
            'node_id': self.node_id,
            'mesh_id': self.mesh_id,
            'tcp_port': self.actual_port,
            'discovery_port': self.discovery_port,
            'connected_peers': connected_peers,
            'discovered_peers': discovered_peers,
            'is_running': self.is_running,
            'capabilities': self.capabilities,
            'moirai_version': self.moirai_version,
            'peer_list': [
                {
                    'node_id': peer.node_id,
                    'ip_address': peer.ip_address,
                    'last_seen': peer.last_seen.isoformat(),
                    'is_connected': peer.node_id in self.client_connections,
                    'capabilities': peer.capabilities
                }
                for peer in self.peer_nodes.values()
            ]
        }
    
    async def stop_networking(self):
        """Stop the P2P networking system"""
        logger.info("Stopping P2P networking...")
        
        self.is_running = False
        
        # Close all peer connections
        with self.connection_lock:
            for peer_socket in self.client_connections.values():
                try:
                    peer_socket.close()
                except:
                    pass
            self.client_connections.clear()
        
        # Close server socket
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
                
        # Close discovery socket
        if self.discovery_socket:
            try:
                self.discovery_socket.close()
            except:
                pass
        
        # Wait for threads to finish
        if self.server_thread and self.server_thread.is_alive():
            self.server_thread.join(timeout=2)
            
        if self.discovery_thread and self.discovery_thread.is_alive():
            self.discovery_thread.join(timeout=2)
        
        logger.info("P2P networking stopped")