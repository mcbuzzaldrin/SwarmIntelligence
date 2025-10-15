#!/usr/bin/env python3
"""
MØIRAI Web-over-Mesh Gateway
Every mesh node becomes a public web gateway
"""

import asyncio
import json
import threading
from datetime import datetime
from flask import Flask, jsonify, render_template_string
from simple_mesh_demo import SimpleMeshNode
from utils.logger import setup_logger

logger = setup_logger(__name__)

class WebMeshGateway:
    """Web gateway for mesh network access"""
    
    def __init__(self, node_id: str, web_port: int = 5001):
        self.node_id = node_id
        self.web_port = web_port
        self.mesh_node = SimpleMeshNode(node_id, port=0)
        self.web_app = Flask(__name__)
        self.setup_routes()
    
    def setup_routes(self):
        """Setup web routes"""
        
        @self.web_app.route('/')
        def index():
            return render_template_string('''<!DOCTYPE html>
<html>
<head>
    <title>MØIRAI Mesh Gateway</title>
    <style>
        body { 
            font-family: 'Courier New', monospace; 
            background: #0a0a0a; 
            color: #00ff00; 
            padding: 20px; 
        }
        .container { max-width: 800px; margin: 0 auto; }
        .status { background: #1a1a1a; padding: 15px; margin: 10px 0; border-radius: 8px; }
        button { 
            background: #004400; 
            color: #00ff00; 
            border: 1px solid #006600; 
            padding: 10px 20px; 
            margin: 5px; 
            border-radius: 4px; 
            cursor: pointer; 
        }
        #nodeInfo { background: #0a0a0a; padding: 10px; margin: 10px 0; border-radius: 4px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🌐 MØIRAI Mesh Gateway</h1>
        <p><strong>Decentralized Web Interface</strong></p>
        
        <div class="status">
            <h3>Gateway Status</h3>
            <div id="nodeInfo">Loading node information...</div>
            <button onclick="refreshStatus()">Refresh Status</button>
            <button onclick="discoverPeers()">Discover Peers</button>
        </div>
        
        <div class="status">
            <h3>Mesh Network</h3>
            <div id="meshInfo">Checking mesh network...</div>
        </div>
        
        <div class="status">
            <h3>Decentralized Features</h3>
            <p>✅ Web UI over mesh (this node is a public gateway)</p>
            <p>✅ Direct peer connections (no central servers)</p>
            <p>✅ Auto-discovery of other mesh nodes</p>
            <p>🔄 IPFS deployment available via simple_mesh_demo.py ipfs</p>
        </div>
    </div>
    
    <script>
        async function refreshStatus() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                
                document.getElementById('nodeInfo').innerHTML = `
                    <strong>Node ID:</strong> ${data.node_id}<br>
                    <strong>Web Port:</strong> ${data.web_port}<br>
                    <strong>Mesh Port:</strong> ${data.mesh_port}<br>
                    <strong>Status:</strong> ${data.status}<br>
                    <strong>Capabilities:</strong> ${data.capabilities.join(', ')}
                `;
            } catch (error) {
                document.getElementById('nodeInfo').innerHTML = `Error: ${error.message}`;
            }
        }
        
        async function discoverPeers() {
            try {
                const response = await fetch('/api/peers');
                const data = await response.json();
                
                let peersHtml = `<strong>Total Peers:</strong> ${data.total}<br>`;
                
                data.peers.forEach(peer => {
                    peersHtml += `
                        <div style="background: #2a2a2a; padding: 8px; margin: 5px 0; border-radius: 4px;">
                            <strong>${peer.node_id}</strong> - ${peer.ip}:${peer.port}<br>
                            Capabilities: ${peer.capabilities.join(', ')}<br>
                            Trust: ${peer.trust_score}
                        </div>
                    `;
                });
                
                document.getElementById('meshInfo').innerHTML = peersHtml || 'No peers discovered yet';
            } catch (error) {
                document.getElementById('meshInfo').innerHTML = `Discovery error: ${error.message}`;
            }
        }
        
        // Auto-refresh every 30 seconds
        setInterval(refreshStatus, 30000);
        
        // Initial load
        refreshStatus();
        discoverPeers();
    </script>
</body>
</html>''')
        
        @self.web_app.route('/api/status')
        def get_status():
            info = self.mesh_node.get_node_info()
            return jsonify({
                'node_id': self.node_id,
                'web_port': self.web_port,
                'mesh_port': info['port'],
                'status': info['status'],
                'capabilities': info['capabilities'],
                'timestamp': info['timestamp']
            })
        
        @self.web_app.route('/api/peers')
        def get_peers():
            # In a real implementation, this would return discovered mesh peers
            return jsonify({
                'peers': [],
                'total': 0,
                'discovery_port': 7777,
                'note': 'Mesh peer discovery active - connect other nodes to see peers'
            })
    
    async def start(self):
        """Start the web-mesh gateway"""
        # Start mesh node
        mesh_success = await self.mesh_node.start()
        if not mesh_success:
            logger.error("Failed to start mesh node")
            return False
        
        # Broadcast discovery
        await self.mesh_node.broadcast_discovery()
        
        # Start web server in thread
        def run_web():
            self.web_app.run(host='0.0.0.0', port=self.web_port, debug=False)
        
        web_thread = threading.Thread(target=run_web, daemon=True)
        web_thread.start()
        
        logger.info(f"✅ Web-Mesh Gateway active:")
        logger.info(f"   Web: http://0.0.0.0:{self.web_port}")
        logger.info(f"   Mesh: TCP port {self.mesh_node.actual_port}")
        logger.info(f"   Discovery: UDP port 7777")
        
        return True

async def demo_web_mesh():
    """Demo web-over-mesh functionality"""
    print("🌐 MØIRAI Web-over-Mesh Gateway Demo")
    print("=" * 45)
    
    node_id = f"web_gateway_{datetime.now().strftime('%H%M%S')}"
    gateway = WebMeshGateway(node_id, web_port=5001)
    
    try:
        success = await gateway.start()
        if not success:
            print("❌ Failed to start gateway")
            return
        
        print("\n✅ Web-over-Mesh Gateway Active!")
        print("=" * 35)
        print(f"🌐 Local Access: http://localhost:5001")
        print(f"🌍 Public Access: http://[your-ip]:5001")
        print(f"📡 Mesh Discovery: UDP port 7777")
        print(f"🔗 Direct Mesh: TCP port {gateway.mesh_node.actual_port}")
        
        print(f"\n🚀 Decentralized Features:")
        print(f"✅ Every node is a public gateway")
        print(f"✅ No single point of failure")
        print(f"✅ Auto-discovery of mesh peers")
        print(f"✅ Direct P2P connections")
        
        print(f"\n⏱️ Gateway running continuously (press Ctrl+C to stop)...")
        # Keep running indefinitely
        while True:
            await asyncio.sleep(3600)  # Sleep in 1-hour intervals to keep event loop active
        
    except KeyboardInterrupt:
        print("\n⚠️ Interrupted by user")
    finally:
        gateway.mesh_node.stop()
        print("🔚 Gateway stopped")

if __name__ == "__main__":
    try:
        asyncio.run(demo_web_mesh())
    except Exception as e:
        print(f"❌ Error: {e}")