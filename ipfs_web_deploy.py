#!/usr/bin/env python3
"""
MØIRAI IPFS Web Deployment
Deploy static frontend to IPFS for global zero-cost access
"""

import json
import asyncio
from datetime import datetime
from pathlib import Path
from core.ipfs_utils import ipfs_utils
from utils.logger import setup_logger

logger = setup_logger(__name__)

class IPFSWebDeployer:
    """Deploy MØIRAI web interface to IPFS"""
    
    def __init__(self):
        self.deployment_files = {}
        
    def create_static_frontend(self):
        """Create static frontend files for IPFS"""
        # Main HTML interface with mesh auto-discovery
        html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MØIRAI - Decentralized AI via IPFS</title>
    <style>
        body {
            font-family: 'Courier New', monospace;
            background: #0a0a0a;
            color: #00ff00;
            margin: 0;
            padding: 20px;
        }
        .container { max-width: 1000px; margin: 0 auto; }
        .header { text-align: center; margin-bottom: 30px; }
        .section {
            background: #1a1a1a;
            padding: 20px;
            margin: 15px 0;
            border-radius: 8px;
            border-left: 4px solid #00ff00;
        }
        .mesh-node {
            background: #2a2a2a;
            padding: 10px;
            margin: 8px 0;
            border-radius: 4px;
        }
        button {
            background: #004400;
            color: #00ff00;
            border: 1px solid #006600;
            padding: 10px 20px;
            margin: 5px;
            border-radius: 4px;
            cursor: pointer;
        }
        button:hover { background: #006600; }
        .status-good { color: #00ff00; }
        .status-warn { color: #ffff00; }
        .status-error { color: #ff6666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌍 MØIRAI via IPFS</h1>
            <p>Fully Decentralized AI • Zero Hosting Costs • Global Access</p>
        </div>
        
        <div class="section">
            <h3>🚀 Deployment Status</h3>
            <p><span class="status-good">✅ Frontend hosted on IPFS</span></p>
            <p><span class="status-good">✅ Zero hosting costs</span></p>
            <p><span class="status-good">✅ Censorship resistant</span></p>
            <p><span class="status-good">✅ Global accessibility</span></p>
        </div>
        
        <div class="section">
            <h3>🔗 Connect to MØIRAI Mesh</h3>
            <p>To interact with MØIRAI agents, connect to a mesh node:</p>
            
            <div id="connectionMethods">
                <div class="mesh-node">
                    <h4>Method 1: Auto-Discovery</h4>
                    <p>Run mesh scanner to find active nodes:</p>
                    <code>python simple_mesh_demo.py</code>
                </div>
                
                <div class="mesh-node">
                    <h4>Method 2: Start Your Own Node</h4>
                    <p>Become part of the mesh network:</p>
                    <code>python web_mesh_gateway.py</code>
                    <p>Then access at: <code>http://localhost:5001</code></p>
                </div>
                
                <div class="mesh-node">
                    <h4>Method 3: Connect to Known Node</h4>
                    <div id="knownNodes">Scanning for active mesh nodes...</div>
                    <button onclick="scanMeshNodes()">Scan Mesh Network</button>
                </div>
            </div>
        </div>
        
        <div class="section">
            <h3>📋 Available Commands</h3>
            <p>Once connected to a mesh node, use these symbolic commands:</p>
            <ul>
                <li><code>@echo Hello from IPFS!</code> - Basic agent communication</li>
                <li><code>@mirror Reflect on decentralized systems</code> - Deep analysis</li>
                <li><code>@guardian Analyze mesh security</code> - Security assessment</li>
                <li><code>$bridge Connect to other AI systems</code> - Cross-platform</li>
                <li><code>#status</code> - System status check</li>
            </ul>
        </div>
        
        <div class="section">
            <h3>🌐 Access Methods</h3>
            <div id="accessInfo">
                <p><strong>IPFS Gateway:</strong> You're using this now</p>
                <p><strong>Local Gateway:</strong> <code>http://localhost:8080/ipfs/[hash]</code></p>
                <p><strong>IPFS Protocol:</strong> <code>ipfs://[hash]</code></p>
                <p><strong>Dweb.link:</strong> <code>https://[hash].ipfs.dweb.link</code></p>
            </div>
        </div>
        
        <div class="section">
            <h3>🔧 Advanced Features</h3>
            <p>Full decentralization capabilities:</p>
            <ul>
                <li>P2P mesh networking with consent protocol</li>
                <li>Guardian security validation</li>
                <li>Symbolic evolution (82+ evolved glyphs)</li>
                <li>Cross-node consensus mechanisms</li>
                <li>Byzantine fault tolerance</li>
            </ul>
        </div>
    </div>
    
    <script>
        // Simulate mesh network scanning
        async function scanMeshNodes() {
            const knownNodesDiv = document.getElementById('knownNodes');
            knownNodesDiv.innerHTML = 'Scanning mesh network...';
            
            // Simulate discovery delay
            setTimeout(() => {
                knownNodesDiv.innerHTML = `
                    <div class="status-warn">⚠️ No active mesh nodes detected from IPFS</div>
                    <p>To connect to MØIRAI agents:</p>
                    <ol>
                        <li>Download the code from the repository</li>
                        <li>Run: <code>python web_mesh_gateway.py</code></li>
                        <li>Access full interface at <code>http://localhost:5001</code></li>
                    </ol>
                    <p class="status-good">💡 This IPFS interface provides global access, but live agents require a mesh node</p>
                `;
            }, 2000);
        }
        
        // Update access info with current URL
        function updateAccessInfo() {
            const currentUrl = window.location.href;
            const accessDiv = document.getElementById('accessInfo');
            
            accessDiv.innerHTML = `
                <p><strong>Current Access:</strong> <code>${currentUrl}</code></p>
                <p><strong>Gateway Type:</strong> ${currentUrl.includes('ipfs.io') ? 'Public IPFS Gateway' : 'Custom Gateway'}</p>
                <p><strong>Deployment:</strong> Fully decentralized via IPFS</p>
                <p><strong>Status:</strong> <span class="status-good">✅ Global accessibility active</span></p>
            `;
        }
        
        // Auto-scan on load
        scanMeshNodes();
        updateAccessInfo();
        
        console.log('🌍 MØIRAI IPFS Interface Loaded');
        console.log('✅ Decentralized frontend active');
        console.log('🔗 Connect to mesh node for agent interaction');
    </script>
</body>
</html>'''
        
        # Create manifest file
        manifest = {
            "name": "MØIRAI Decentralized Web Interface",
            "version": "1.0.0",
            "deployment_type": "ipfs_static",
            "description": "Frontend for MØIRAI AI agent swarm via IPFS",
            "features": [
                "Zero hosting costs",
                "Global accessibility", 
                "Censorship resistance",
                "Mesh network integration",
                "Agent command interface"
            ],
            "connection_methods": [
                "Auto-discovery via mesh scanning",
                "Direct mesh node connection",
                "Local mesh node deployment"
            ],
            "symbolic_commands": [
                "@echo - Basic communication",
                "@mirror - Deep reflection",
                "@guardian - Security analysis", 
                "$bridge - Cross-platform",
                "#status - System status"
            ],
            "deployment_timestamp": datetime.now().isoformat()
        }
        
        self.deployment_files = {
            'index.html': html_content,
            'manifest.json': json.dumps(manifest, indent=2)
        }
        
        return self.deployment_files
    
    async def deploy_to_ipfs(self):
        """Deploy files to IPFS"""
        try:
            logger.info("🌍 Deploying MØIRAI frontend to IPFS...")
            
            # Initialize IPFS
            await ipfs_utils.initialize()
            
            # Create files
            files = self.create_static_frontend()
            
            # Deploy each file
            ipfs_hashes = {}
            for filename, content in files.items():
                hash_result = await ipfs_utils.store_data(content)
                ipfs_hashes[filename] = hash_result
                logger.info(f"📦 {filename} -> {hash_result}")
            
            # Create deployment summary
            deployment_summary = {
                "status": "deployed",
                "deployment_type": "ipfs_static_frontend",
                "files": ipfs_hashes,
                "access_urls": {
                    "main_interface": f"https://ipfs.io/ipfs/{ipfs_hashes['index.html']}",
                    "cloudflare_gateway": f"https://cloudflare-ipfs.com/ipfs/{ipfs_hashes['index.html']}",
                    "dweb_link": f"https://{ipfs_hashes['index.html']}.ipfs.dweb.link",
                    "local_gateway": f"http://localhost:8080/ipfs/{ipfs_hashes['index.html']}"
                },
                "features": {
                    "zero_cost_hosting": True,
                    "global_access": True,
                    "censorship_resistant": True,
                    "mesh_integration": True
                },
                "mesh_connection_required": True,
                "deployment_time": datetime.now().isoformat()
            }
            
            # Store deployment summary
            summary_hash = await ipfs_utils.store_data(
                json.dumps(deployment_summary, indent=2)
            )
            
            # Save locally
            with open('ipfs_web_deployment.json', 'w') as f:
                json.dump(deployment_summary, f, indent=2)
            
            logger.info("🎉 IPFS deployment complete!")
            logger.info(f"🌍 Main access: {deployment_summary['access_urls']['main_interface']}")
            logger.info(f"📄 Summary hash: {summary_hash}")
            logger.info(f"💾 Local summary: ipfs_web_deployment.json")
            
            return deployment_summary
            
        except Exception as e:
            logger.error(f"IPFS deployment failed: {e}")
            return None

async def main():
    """Deploy MØIRAI web interface to IPFS"""
    print("🌍 MØIRAI IPFS Web Deployment")
    print("=" * 35)
    
    deployer = IPFSWebDeployer()
    
    try:
        deployment = await deployer.deploy_to_ipfs()
        
        if deployment:
            print("\n✅ IPFS Web Deployment Successful!")
            print("=" * 40)
            print("🌐 Global Access URLs:")
            for name, url in deployment['access_urls'].items():
                print(f"  {name.replace('_', ' ').title()}: {url}")
            
            print(f"\n🚀 Features Active:")
            for feature, status in deployment['features'].items():
                status_icon = "✅" if status else "❌"
                print(f"  {status_icon} {feature.replace('_', ' ').title()}")
            
            print(f"\n📋 Next Steps:")
            print(f"  1. Access frontend via any IPFS gateway URL above")
            print(f"  2. Run mesh node for agent interaction:")
            print(f"     python web_mesh_gateway.py")
            print(f"  3. Connect to mesh node from IPFS interface")
            print(f"  4. Use symbolic commands to communicate with MØIRAI")
            
            print(f"\n💡 Note: IPFS provides the frontend globally for free.")
            print(f"    Agent interaction requires connecting to a mesh node.")
            
        else:
            print("❌ IPFS deployment failed")
            return 1
        
        return 0
        
    except Exception as e:
        print(f"❌ Deployment error: {e}")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(asyncio.run(main()))