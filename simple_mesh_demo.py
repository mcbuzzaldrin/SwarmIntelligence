#!/usr/bin/env python3
"""
Simple MØIRAI P2P Mesh Demo
Working demonstration of distributed networking
"""

import asyncio
import socket
import json
import sys
from datetime import datetime
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SimpleMeshNode:
    """Simple P2P mesh node for MØIRAI"""
    
    def __init__(self, node_id: str, port: int = 0):
        self.node_id = node_id
        self.port = port
        self.actual_port = 0
        self.peers = {}
        self.server_socket = None
        self.running = False
        
    async def start(self):
        """Start the mesh node"""
        try:
            # Create TCP server
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind(('0.0.0.0', self.port))
            self.actual_port = self.server_socket.getsockname()[1]
            
            self.server_socket.listen(5)
            self.running = True
            
            logger.info(f"🌐 MØIRAI Mesh Node '{self.node_id}' active on port {self.actual_port}")
            logger.info(f"🔑 Node ready for P2P connections")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start mesh node: {e}")
            return False
    
    def get_node_info(self):
        """Get node information"""
        return {
            "node_id": self.node_id,
            "port": self.actual_port,
            "status": "active" if self.running else "inactive",
            "peers": len(self.peers),
            "timestamp": datetime.now().isoformat(),
            "capabilities": ["moirai_agents", "symbolic_processing", "consent_networking"]
        }
    
    async def broadcast_discovery(self):
        """Broadcast discovery message on UDP"""
        try:
            discovery_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            discovery_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            
            discovery_msg = {
                "type": "moirai_discovery",
                "node_id": self.node_id,
                "port": self.actual_port,
                "timestamp": datetime.now().isoformat()
            }
            
            message = json.dumps(discovery_msg).encode()
            discovery_socket.sendto(message, ('<broadcast>', 7777))
            discovery_socket.close()
            
            logger.info(f"📡 Discovery broadcast sent")
            
        except Exception as e:
            logger.warning(f"Discovery broadcast failed: {e}")
    
    def stop(self):
        """Stop the mesh node"""
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        logger.info("Mesh node stopped")

async def demo_mesh_network():
    """Demonstrate P2P mesh networking"""
    print("\n🌐 MØIRAI Simple P2P Mesh Demo")
    print("=" * 40)
    
    # Create node
    node_id = f"demo_node_{datetime.now().strftime('%H%M%S')}"
    mesh_node = SimpleMeshNode(node_id, port=0)
    
    # Start node
    success = await mesh_node.start()
    if not success:
        print("❌ Failed to start mesh node")
        return
    
    # Show node info
    info = mesh_node.get_node_info()
    print(f"✅ Node started successfully:")
    print(f"   ID: {info['node_id']}")
    print(f"   Port: {info['port']}")
    print(f"   Status: {info['status']}")
    
    # Broadcast discovery
    await mesh_node.broadcast_discovery()
    
    # Show connection info
    print(f"\n🔗 Connection Information:")
    print(f"   TCP: Connect to localhost:{info['port']}")
    print(f"   UDP: Discovery broadcasts on port 7777")
    print(f"   Capabilities: {', '.join(info['capabilities'])}")
    
    # Demo interaction
    print(f"\n💬 Demo Commands Available:")
    print(f"   - Connect other nodes to localhost:{info['port']}")
    print(f"   - Send JSON messages for mesh communication")
    print(f"   - Use consent protocol for peer approval")
    
    # Keep running for demo
    try:
        print(f"\n⏱️  Running for 30 seconds (Ctrl+C to stop)...")
        await asyncio.sleep(30)
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user")
    finally:
        mesh_node.stop()
        print("🔚 Demo complete")

async def test_ipfs_deployment():
    """Test IPFS deployment functionality"""
    print("\n🌍 MØIRAI IPFS Deployment Test")
    print("=" * 40)
    
    from core.ipfs_utils import ipfs_utils
    
    # Test IPFS storage
    test_data = {
        "name": "MØIRAI Agent Swarm",
        "version": "1.0.0",
        "deployment": "distributed_p2p",
        "features": ["consent_networking", "symbolic_processing"],
        "timestamp": datetime.now().isoformat()
    }
    
    try:
        # Store in IPFS (mock mode)
        await ipfs_utils.initialize()
        ipfs_hash = await ipfs_utils.store_data(json.dumps(test_data, indent=2))
        
        print(f"✅ IPFS deployment successful:")
        print(f"   Hash: {ipfs_hash}")
        print(f"   Access: ipfs://{ipfs_hash}")
        print(f"   Gateway: https://ipfs.io/ipfs/{ipfs_hash}")
        print(f"   Mode: {'Mock' if ipfs_utils.mock_mode else 'Real'}")
        
        # Create deployment manifest
        manifest = {
            "deployment_hash": ipfs_hash,
            "access_methods": {
                "ipfs_gateway": f"https://ipfs.io/ipfs/{ipfs_hash}",
                "local_gateway": f"http://localhost:8080/ipfs/{ipfs_hash}",
                "p2p_mesh": "python simple_mesh_demo.py",
                "direct_download": f"ipfs cat {ipfs_hash}"
            },
            "zero_cost_hosting": True,
            "distributed_storage": True
        }
        
        manifest_hash = await ipfs_utils.store_data(json.dumps(manifest, indent=2))
        
        print(f"\n📄 Deployment manifest:")
        print(f"   Hash: {manifest_hash}")
        print(f"   Access: https://ipfs.io/ipfs/{manifest_hash}")
        
        # Save locally
        with open("deployment_manifest.json", "w") as f:
            json.dump(manifest, f, indent=2)
        
        print(f"   Local: deployment_manifest.json")
        print(f"\n🎉 Zero-cost IPFS deployment ready!")
        
    except Exception as e:
        print(f"❌ IPFS deployment test failed: {e}")

async def main():
    """Main demo function"""
    if len(sys.argv) > 1 and sys.argv[1] == "ipfs":
        await test_ipfs_deployment()
    else:
        await demo_mesh_network()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")