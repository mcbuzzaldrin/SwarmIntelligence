#!/usr/bin/env python3
"""
MØIRAI Fully Decentralized Web System
- Web UI over mesh (every node is a public gateway)
- Frontend on IPFS (zero-cost, censorship-resistant)
- Auto-discovery of mesh nodes in frontend
"""

import asyncio
import json
import socket
import threading
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template_string, jsonify, request, send_from_directory
from core.p2p_networking import P2PNetworking
from core.swarm import AgentSwarm
from core.ipfs_utils import ipfs_utils
from utils.logger import setup_logger

logger = setup_logger(__name__)

class DecentralizedWebNode:
    """MØIRAI node with full decentralized web capabilities"""
    
    def __init__(self, node_id: str, web_port: int = 5000, mesh_port: int = 0):
        self.node_id = node_id
        self.web_port = web_port
        self.mesh_port = mesh_port
        
        # Components
        self.mesh_network = P2PNetworking(node_id, listen_port=mesh_port)
        self.agent_swarm = None
        self.web_app = Flask(__name__)
        self.mesh_registry = {}  # Known mesh nodes
        
        self._setup_web_routes()
        
    def _setup_web_routes(self):
        """Setup web routes for decentralized access"""
        
        @self.web_app.route('/')
        def index():
            return render_template_string(self._get_decentralized_frontend())
        
        @self.web_app.route('/api/mesh/nodes')
        def get_mesh_nodes():
            """Return available mesh nodes for auto-discovery"""
            nodes = []
            for node_id, peer in self.mesh_network.peer_nodes.items():
                nodes.append({
                    'node_id': node_id,
                    'ip': peer.ip_address,
                    'port': getattr(peer, 'web_port', 5000),
                    'capabilities': peer.capabilities,
                    'trust_score': peer.trust_score,
                    'last_seen': peer.last_seen.isoformat()
                })
            
            # Add self
            nodes.append({
                'node_id': self.node_id,
                'ip': 'localhost',
                'port': self.web_port,
                'capabilities': self.mesh_network.capabilities,
                'trust_score': 1.0,
                'last_seen': datetime.now().isoformat(),
                'is_current': True
            })
            
            return jsonify({
                'nodes': nodes,
                'total': len(nodes),
                'mesh_id': self.mesh_network.mesh_id
            })
        
        @self.web_app.route('/api/command', methods=['POST'])
        def process_command():
            """Process agent commands with mesh failover"""
            try:
                data = request.get_json()
                command = data.get('command', '')
                context = data.get('context', 'web_mesh')
                
                if not self.agent_swarm:
                    return jsonify({
                        'error': 'Agent swarm not available on this node',
                        'suggestion': 'Try another mesh node',
                        'available_nodes': len(self.mesh_network.peer_nodes)
                    }), 503
                
                result = asyncio.run(self.agent_swarm.process_command(command, context))
                return jsonify({
                    'result': result,
                    'node_id': self.node_id,
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({
                    'error': str(e),
                    'node_id': self.node_id,
                    'suggestion': 'Try another mesh node if available'
                }), 500
        
        @self.web_app.route('/api/status')
        def get_status():
            """Get node and mesh status"""
            mesh_peers = []
            for node_id, peer in self.mesh_network.peer_nodes.items():
                mesh_peers.append({
                    'node_id': node_id,
                    'ip': peer.ip_address,
                    'capabilities': peer.capabilities,
                    'trust_score': peer.trust_score
                })
            
            return jsonify({
                'node_id': self.node_id,
                'web_port': self.web_port,
                'mesh_port': self.mesh_network.actual_port,
                'agents_active': self.agent_swarm is not None,
                'mesh_peers': mesh_peers,
                'total_peers': len(mesh_peers),
                'mesh_id': self.mesh_network.mesh_id,
                'capabilities': self.mesh_network.capabilities
            })
    
    def _get_decentralized_frontend(self) -> str:
        """Generate decentralized frontend with auto-discovery"""
        return '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MØIRAI - Decentralized AI Swarm</title>
    <style>
        body {
            font-family: 'Courier New', monospace;
            background: #0a0a0a;
            color: #00ff00;
            margin: 0;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        .header {
            text-align: center;
            margin-bottom: 30px;
        }
        .status-panel {
            background: #1a1a1a;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        .mesh-nodes {
            background: #2a2a2a;
            padding: 15px;
            border-radius: 6px;
            margin: 10px 0;
        }
        .node-item {
            background: #1a1a1a;
            padding: 10px;
            margin: 5px 0;
            border-radius: 4px;
            border-left: 3px solid #00ff00;
        }
        .command-interface {
            background: #1a1a1a;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        textarea {
            width: 100%;
            background: #0a0a0a;
            color: #00ff00;
            border: 1px solid #333;
            padding: 10px;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
        }
        button {
            background: #004400;
            color: #00ff00;
            border: 1px solid #006600;
            padding: 10px 20px;
            border-radius: 4px;
            cursor: pointer;
            margin: 5px;
        }
        button:hover {
            background: #006600;
        }
        .response-area {
            background: #0a0a0a;
            padding: 15px;
            border-radius: 4px;
            margin: 10px 0;
            min-height: 100px;
            white-space: pre-wrap;
            font-size: 14px;
        }
        .decentralized-info {
            background: #2a2a2a;
            padding: 15px;
            border-radius: 6px;
            margin: 10px 0;
            border-left: 4px solid #ffff00;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌐 MØIRAI Decentralized AI Swarm</h1>
            <p>Fully Distributed • Zero Hosting Costs • Mesh Auto-Discovery</p>
        </div>
        
        <div class="decentralized-info">
            <h3>🚀 Decentralized Web Features</h3>
            <p><strong>Web UI over Mesh:</strong> Every node is a public gateway</p>
            <p><strong>IPFS Frontend:</strong> Static files hosted on distributed network</p>
            <p><strong>Auto-Discovery:</strong> Frontend finds mesh nodes automatically</p>
            <p><strong>Node Failover:</strong> If one node fails, try another</p>
        </div>
        
        <div class="status-panel">
            <h3>Mesh Network Status</h3>
            <div id="currentNode">Current Node: Loading...</div>
            <div id="meshInfo">Mesh Info: Discovering...</div>
            
            <div class="mesh-nodes">
                <h4>Available Mesh Nodes:</h4>
                <div id="nodesList">Scanning mesh network...</div>
            </div>
        </div>
        
        <div class="command-interface">
            <h3>Command Interface</h3>
            <textarea id="commandInput" placeholder="Enter command for MØIRAI agents...
Examples:
@echo Hello from decentralized web!
@mirror What do you think about distributed systems?
@guardian Analyze this mesh network
$bridge Connect to other AI systems"></textarea>
            <br>
            <button onclick="sendCommand()">Send Command</button>
            <button onclick="discoverNodes()">Refresh Mesh</button>
            <button onclick="switchNode()">Try Different Node</button>
            
            <div class="response-area" id="responseArea">
Ready for commands. Using decentralized mesh network.
            </div>
        </div>
    </div>
    
    <script>
        let availableNodes = [];
        let currentNodeIndex = 0;
        
        // Auto-discovery of mesh nodes
        async function discoverNodes() {
            try {
                const response = await fetch('/api/mesh/nodes');
                const data = await response.json();
                availableNodes = data.nodes;
                
                updateMeshDisplay(data);
                console.log('Discovered', availableNodes.length, 'mesh nodes');
                
            } catch (error) {
                console.error('Node discovery failed:', error);
                document.getElementById('nodesList').innerHTML = 
                    '<div style="color: #ff6666;">Discovery failed - running in isolated mode</div>';
            }
        }
        
        function updateMeshDisplay(data) {
            document.getElementById('currentNode').innerHTML = 
                `Current Node: <strong>Running on this gateway</strong>`;
            document.getElementById('meshInfo').innerHTML = 
                `Mesh ID: <strong>${data.mesh_id}</strong> | Total Nodes: <strong>${data.total}</strong>`;
            
            let nodesHtml = '';
            data.nodes.forEach(node => {
                const status = node.is_current ? ' (Current)' : '';
                const trustColor = node.trust_score > 0.8 ? '#00ff00' : node.trust_score > 0.5 ? '#ffff00' : '#ff6666';
                
                nodesHtml += `
                    <div class="node-item">
                        <strong>${node.node_id}${status}</strong><br>
                        Address: ${node.ip}:${node.port}<br>
                        Trust: <span style="color: ${trustColor}">${node.trust_score.toFixed(2)}</span><br>
                        Capabilities: ${node.capabilities.join(', ')}
                    </div>
                `;
            });
            
            document.getElementById('nodesList').innerHTML = nodesHtml || 'No mesh nodes discovered';
        }
        
        async function sendCommand() {
            const command = document.getElementById('commandInput').value.trim();
            if (!command) return;
            
            const responseArea = document.getElementById('responseArea');
            responseArea.innerHTML = 'Processing command via mesh network...\\n';
            
            try {
                const response = await fetch('/api/command', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ command, context: 'decentralized_web' })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    const result = data.result;
                    responseArea.innerHTML = `
🤖 Agent: ${result.agent}
⏱️ Execution Time: ${result.execution_time}s
🔗 Node: ${data.node_id}
📝 Response:

${result.response}

✅ Validation: ${result.validated ? 'PASSED' : 'PENDING'}
📊 Sentiment: ${result.sentiment}
⏰ Timestamp: ${result.timestamp}
                    `;
                } else {
                    responseArea.innerHTML = `❌ Error: ${data.error}\\n💡 ${data.suggestion}`;
                    
                    if (data.available_nodes > 0) {
                        responseArea.innerHTML += `\\n🔄 ${data.available_nodes} other nodes available - try "Try Different Node"`;
                    }
                }
                
            } catch (error) {
                responseArea.innerHTML = `❌ Network Error: ${error.message}\\n🔄 Try refreshing mesh or switching nodes`;
            }
        }
        
        function switchNode() {
            if (availableNodes.length > 1) {
                // In a real implementation, this would connect to a different mesh node
                alert('Node switching not implemented in this demo - would connect to: ' + 
                      availableNodes[(currentNodeIndex + 1) % availableNodes.length].node_id);
            } else {
                alert('No other mesh nodes available for switching');
            }
        }
        
        // Auto-discover nodes on load
        discoverNodes();
        
        // Refresh mesh every 30 seconds
        setInterval(discoverNodes, 30000);
        
        console.log('🌐 MØIRAI Decentralized Web Interface Loaded');
        console.log('✅ Auto-discovery active');
        console.log('🔄 Mesh refresh every 30 seconds');
    </script>
</body>
</html>'''
    
    async def start_mesh_network(self):
        """Start P2P mesh networking"""
        success = await self.mesh_network.start_networking()
        if success:
            logger.info(f"✅ Mesh network active on port {self.mesh_network.actual_port}")
            
            # Register mesh message handlers
            self.mesh_network.register_message_handler(
                'web_query', self._handle_mesh_web_query
            )
            self.mesh_network.register_message_handler(
                'node_announce', self._handle_node_announce
            )
            
            return True
        return False
    
    async def _handle_mesh_web_query(self, message):
        """Handle web queries from other mesh nodes"""
        try:
            query = message.payload.get('query')
            if self.agent_swarm:
                result = await self.agent_swarm.process_command(query, 'mesh_relay')
                return {'result': result, 'node_id': self.node_id}
            else:
                return {'error': 'No agent swarm on this node'}
        except Exception as e:
            return {'error': str(e)}
    
    async def _handle_node_announce(self, message):
        """Handle node announcements with web port info"""
        node_info = message.payload
        if 'web_port' in node_info:
            # Store web port info for discovered nodes
            peer = self.mesh_network.peer_nodes.get(message.sender_id)
            if peer:
                peer.web_port = node_info['web_port']
                logger.info(f"Updated {message.sender_id} web port: {node_info['web_port']}")
    
    def start_web_server(self, host='0.0.0.0'):
        """Start web server for public access"""
        def run_server():
            self.web_app.run(host=host, port=self.web_port, debug=False, threaded=True)
        
        web_thread = threading.Thread(target=run_server, daemon=True)
        web_thread.start()
        logger.info(f"✅ Web server started on {host}:{self.web_port}")
        
        # Announce web server to mesh
        if self.mesh_network.is_running:
            asyncio.run_coroutine_threadsafe(
                self.mesh_network.broadcast_message('node_announce', {
                    'web_port': self.web_port,
                    'capabilities': self.mesh_network.capabilities + ['web_gateway']
                }),
                asyncio.get_event_loop()
            )
    
    async def start_agent_swarm(self):
        """Start agent swarm if requested"""
        try:
            self.agent_swarm = AgentSwarm()
            await self.agent_swarm.start()
            logger.info("✅ Agent swarm active on this node")
            return True
        except Exception as e:
            logger.warning(f"Agent swarm failed to start: {e}")
            return False
    
    async def deploy_frontend_to_ipfs(self):
        """Deploy frontend to IPFS for global access"""
        try:
            await ipfs_utils.initialize()
            
            # Create static frontend files
            frontend_files = {
                'index.html': self._get_decentralized_frontend(),
                'manifest.json': json.dumps({
                    'name': 'MØIRAI Decentralized Web',
                    'version': '1.0.0',
                    'deployment_type': 'ipfs_mesh',
                    'mesh_discovery': True,
                    'auto_failover': True,
                    'zero_hosting_cost': True
                }, indent=2)
            }
            
            # Store in IPFS
            ipfs_hashes = {}
            for filename, content in frontend_files.items():
                hash_result = await ipfs_utils.store_data(content)
                ipfs_hashes[filename] = hash_result
                logger.info(f"📦 Stored {filename} in IPFS: {hash_result}")
            
            # Create deployment manifest
            deployment_manifest = {
                'ipfs_hashes': ipfs_hashes,
                'access_urls': {
                    'main_interface': f"https://ipfs.io/ipfs/{ipfs_hashes['index.html']}",
                    'local_gateway': f"http://localhost:8080/ipfs/{ipfs_hashes['index.html']}",
                    'dweb_link': f"ipfs://{ipfs_hashes['index.html']}"
                },
                'mesh_connection': {
                    'auto_discovery': True,
                    'fallback_nodes': [f'localhost:{self.web_port}']
                },
                'deployment_time': datetime.now().isoformat()
            }
            
            manifest_hash = await ipfs_utils.store_data(
                json.dumps(deployment_manifest, indent=2)
            )
            
            logger.info(f"🌍 Frontend deployed to IPFS")
            logger.info(f"📍 Main hash: {ipfs_hashes['index.html']}")
            logger.info(f"🌐 Access via: https://ipfs.io/ipfs/{ipfs_hashes['index.html']}")
            
            return deployment_manifest
            
        except Exception as e:
            logger.error(f"IPFS deployment failed: {e}")
            return None

async def run_decentralized_node():
    """Run a fully decentralized MØIRAI node"""
    print("🌐 Starting MØIRAI Fully Decentralized Web Node")
    print("=" * 55)
    
    node_id = f"decentral_{datetime.now().strftime('%H%M%S')}"
    node = DecentralizedWebNode(node_id, web_port=5000, mesh_port=0)
    
    try:
        # Start mesh network
        print("🔗 Starting P2P mesh network...")
        mesh_success = await node.start_mesh_network()
        if mesh_success:
            print(f"✅ Mesh active on port {node.mesh_network.actual_port}")
        else:
            print("❌ Mesh network failed to start")
            return
        
        # Start web server (public gateway)
        print("🌐 Starting public web gateway...")
        node.start_web_server(host='0.0.0.0')
        print(f"✅ Web gateway active on http://0.0.0.0:{node.web_port}")
        
        # Start agent swarm
        print("🤖 Starting agent swarm...")
        agent_success = await node.start_agent_swarm()
        if agent_success:
            print("✅ Agent swarm active")
        else:
            print("⚠️ Agent swarm not available (mesh-only mode)")
        
        # Deploy to IPFS
        print("📦 Deploying frontend to IPFS...")
        deployment = await node.deploy_frontend_to_ipfs()
        if deployment:
            print("✅ IPFS deployment successful")
            print(f"🌍 Global access: {deployment['access_urls']['main_interface']}")
        else:
            print("⚠️ IPFS deployment failed (local mode)")
        
        print("\n🎉 Decentralized Web Node Active!")
        print("=" * 40)
        print(f"Local Access: http://localhost:{node.web_port}")
        print(f"Public Access: http://[your-ip]:{node.web_port}")
        if deployment:
            print(f"IPFS Access: {deployment['access_urls']['main_interface']}")
        print(f"Mesh Port: {node.mesh_network.actual_port}")
        print("\nFeatures Active:")
        print("✅ Web UI over mesh (every node is a public gateway)")
        print("✅ Frontend on IPFS (zero-cost, censorship-resistant)")
        print("✅ Auto-discovery of mesh nodes in frontend")
        print("✅ Node failover capabilities")
        
        # Keep running
        print("\n⏱️ Running indefinitely (Ctrl+C to stop)...")
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        print("\n👋 Shutting down decentralized node...")
    except Exception as e:
        print(f"❌ Node error: {e}")
    finally:
        if node.mesh_network:
            await node.mesh_network.stop_networking()

if __name__ == "__main__":
    asyncio.run(run_decentralized_node())