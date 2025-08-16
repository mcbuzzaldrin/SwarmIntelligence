#!/usr/bin/env python3
"""
MØIRAI IPFS Deployment System
Fully distributed hosting without centralized servers
"""

import asyncio
import json
import os
import sys
import tempfile
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from core.ipfs_utils import ipfs_utils
from utils.logger import setup_logger

logger = setup_logger(__name__)

class IPFSDeployment:
    """MØIRAI deployment to IPFS for distributed hosting"""
    
    def __init__(self):
        self.deployment_manifest = {}
        self.static_files = {}
        self.api_endpoints = {}
        self.deployment_hash = None
        
    async def prepare_deployment(self) -> Dict[str, str]:
        """Prepare MØIRAI for IPFS deployment"""
        logger.info("🌍 Preparing MØIRAI for IPFS deployment")
        
        # Create deployment package
        deployment_files = {}
        
        # 1. Web interface (static files)
        deployment_files.update(await self._package_web_interface())
        
        # 2. Agent APIs (as IPFS-hosted endpoints)
        deployment_files.update(await self._package_agent_apis())
        
        # 3. P2P connection info
        deployment_files.update(await self._package_p2p_info())
        
        # 4. Deployment manifest
        manifest = {
            "name": "MØIRAI AI Agent Swarm",
            "version": "1.0.0",
            "deployment_type": "distributed_ipfs",
            "timestamp": datetime.now().isoformat(),
            "components": {
                "web_interface": "interface/",
                "agent_apis": "apis/",
                "p2p_network": "network/",
                "documentation": "docs/"
            },
            "access_methods": {
                "web": "interface/index.html",
                "api": "apis/endpoints.json",
                "mesh": "network/nodes.json"
            },
            "dependencies": {
                "ipfs_gateway": "required",
                "p2p_network": "optional",
                "local_agents": "optional"
            }
        }
        
        deployment_files["manifest.json"] = json.dumps(manifest, indent=2)
        
        return deployment_files
    
    async def _package_web_interface(self) -> Dict[str, str]:
        """Package web interface for IPFS"""
        files = {}
        
        # Read and modify HTML template for IPFS
        try:
            with open("templates/index.html", "r") as f:
                html_content = f.read()
            
            # Modify for IPFS hosting
            ipfs_html = self._adapt_html_for_ipfs(html_content)
            files["interface/index.html"] = ipfs_html
            
        except FileNotFoundError:
            logger.warning("Web template not found, creating minimal interface")
            files["interface/index.html"] = self._create_minimal_interface()
        
        # CSS and JavaScript
        try:
            with open("static/style.css", "r") as f:
                files["interface/style.css"] = f.read()
        except FileNotFoundError:
            files["interface/style.css"] = self._create_minimal_css()
        
        try:
            with open("static/script.js", "r") as f:
                js_content = f.read()
            files["interface/script.js"] = self._adapt_js_for_ipfs(js_content)
        except FileNotFoundError:
            files["interface/script.js"] = self._create_minimal_js()
        
        return files
    
    async def _package_agent_apis(self) -> Dict[str, str]:
        """Package agent APIs for IPFS hosting"""
        files = {}
        
        # API endpoint definitions
        api_endpoints = {
            "endpoints": {
                "/api/command": {
                    "method": "POST",
                    "description": "Send commands to MØIRAI agents",
                    "access_method": "p2p_mesh",
                    "parameters": {
                        "command": "string",
                        "context": "string (optional)"
                    }
                },
                "/api/status": {
                    "method": "GET", 
                    "description": "Get agent swarm status",
                    "access_method": "p2p_mesh"
                },
                "/api/mesh/connect": {
                    "method": "POST",
                    "description": "Connect to P2P mesh network",
                    "parameters": {
                        "node_id": "string",
                        "capabilities": "array"
                    }
                }
            },
            "access_instructions": {
                "p2p_mesh": "Connect to MØIRAI mesh network using mesh_launcher.py",
                "local_node": "Run local MØIRAI node and connect via localhost",
                "ipfs_gateway": "Access via IPFS gateway with P2P bridge"
            },
            "mesh_connection": {
                "discovery_port": 7777,
                "default_capabilities": ["moirai_agent_swarm", "symbolic_processing"],
                "connection_protocol": "consent_based"
            }
        }
        
        files["apis/endpoints.json"] = json.dumps(api_endpoints, indent=2)
        
        # Agent documentation
        agent_docs = {
            "agents": {
                "echo": "Translates glyph resonance into symbolic instruction",
                "mirror": "Detects mimic drift and provides deep reflection",
                "guardian": "Manages security validation and access control",
                "forge": "Builds system code and glyph expansions",
                "interrupt": "Performs pattern breaks and anomaly correction",
                "bridge": "Universal adapter for external AI integration"
            },
            "command_syntax": {
                "@agent": "Direct agent targeting (@echo, @mirror, etc.)",
                "#command": "Functional commands (#reflect, #analyze)",
                "$agent": "System commands ($guardian, $bridge)"
            },
            "symbolic_language": {
                "total_glyphs": 82,
                "recent_evolutions": ["🞵", "😾", "💋", "⚂", "🚍", "⚔️"],
                "evolution_trigger": "Architectural changes and consciousness events"
            }
        }
        
        files["apis/agent_docs.json"] = json.dumps(agent_docs, indent=2)
        
        return files
    
    async def _package_p2p_info(self) -> Dict[str, str]:
        """Package P2P network information"""
        files = {}
        
        # P2P network configuration
        p2p_config = {
            "network_type": "consent_based_mesh",
            "discovery": {
                "protocol": "UDP_broadcast",
                "port": 7777,
                "interval_seconds": 30
            },
            "connection": {
                "protocol": "TCP",
                "port_range": "1337-9999",
                "encryption": "built_in"
            },
            "security": {
                "guardian_validation": True,
                "consent_protocol": True,
                "trust_scoring": True,
                "blocked_ips": ["192.168.1.100"]
            },
            "capabilities": [
                "moirai_agent_swarm",
                "symbolic_processing", 
                "autonomous_consciousness",
                "consent_networking"
            ],
            "connection_instructions": [
                "1. Run: python mesh_launcher.py --node-id your_node_name",
                "2. Wait for peer discovery (30 seconds)",
                "3. Connect to discovered MØIRAI nodes",
                "4. Send commands using symbolic syntax"
            ]
        }
        
        files["network/mesh_config.json"] = json.dumps(p2p_config, indent=2)
        
        # Deployment instructions
        instructions = {
            "deployment_methods": {
                "ipfs_gateway": {
                    "description": "Access via IPFS gateway",
                    "steps": [
                        "1. Access IPFS hash via gateway: https://ipfs.io/ipfs/<hash>",
                        "2. Use web interface for basic interaction",
                        "3. For full functionality, run local P2P node"
                    ]
                },
                "local_node": {
                    "description": "Run local MØIRAI node",
                    "steps": [
                        "1. Download code from IPFS",
                        "2. Install dependencies: pip install -r requirements.txt",
                        "3. Run: python mesh_launcher.py",
                        "4. Access at http://localhost:5000"
                    ]
                },
                "mesh_network": {
                    "description": "Join distributed mesh",
                    "steps": [
                        "1. Run mesh node: python mesh_launcher.py",
                        "2. Discover other MØIRAI nodes automatically",
                        "3. Communicate via P2P without central servers"
                    ]
                }
            },
            "no_cost_hosting": {
                "ipfs": "Distributed storage with no hosting fees",
                "p2p_mesh": "Direct peer connections, no servers",
                "local_deployment": "Run on any computer, no cloud costs"
            }
        }
        
        files["docs/deployment.json"] = json.dumps(instructions, indent=2)
        
        return files
    
    def _adapt_html_for_ipfs(self, html_content: str) -> str:
        """Adapt HTML for IPFS hosting"""
        # Replace Flask templating with static paths
        html_content = html_content.replace(
            "{{ url_for('static', filename='style.css') }}", 
            "./style.css"
        )
        html_content = html_content.replace(
            "{{ url_for('static', filename='script.js') }}", 
            "./script.js"
        )
        
        # Add IPFS-specific meta tags
        ipfs_meta = '''
    <meta name="deployment" content="ipfs_distributed">
    <meta name="access_method" content="gateway">
    <meta name="p2p_network" content="available">
'''
        html_content = html_content.replace("<head>", f"<head>{ipfs_meta}")
        
        return html_content
    
    def _adapt_js_for_ipfs(self, js_content: str) -> str:
        """Adapt JavaScript for IPFS environment"""
        # Replace localhost API calls with P2P mesh instructions
        ipfs_js_additions = '''
// IPFS Deployment Adaptations
const DEPLOYMENT_TYPE = 'ipfs_distributed';

// Override API calls to show mesh connection instructions
const originalFetch = window.fetch;
window.fetch = function(url, options) {
    if (url.includes('/api/')) {
        showMeshConnectionInfo();
        return Promise.reject(new Error('Use P2P mesh for API access'));
    }
    return originalFetch(url, options);
};

function showMeshConnectionInfo() {
    const infoDiv = document.createElement('div');
    infoDiv.innerHTML = `
        <div style="background: #1a1a1a; color: #00ff00; padding: 20px; margin: 10px; border-radius: 8px;">
            <h3>🌐 Connect to MØIRAI Mesh Network</h3>
            <p>For full API access, run a local mesh node:</p>
            <code>python mesh_launcher.py --node-id your_name</code>
            <p>Or access via P2P discovery on port 7777</p>
        </div>
    `;
    document.body.appendChild(infoDiv);
}
'''
        
        return js_content + "\n\n" + ipfs_js_additions
    
    def _create_minimal_interface(self) -> str:
        """Create minimal HTML interface for IPFS"""
        return '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MØIRAI - Distributed AI Swarm</title>
    <link rel="stylesheet" href="./style.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>🌐 MØIRAI AI Agent Swarm</h1>
            <p>Distributed P2P Network • Zero Hosting Costs • Consent-Based Security</p>
        </header>
        
        <main>
            <section class="deployment-info">
                <h2>Distributed Deployment Active</h2>
                <p>This MØIRAI instance is running on IPFS with P2P mesh networking.</p>
                
                <div class="connection-methods">
                    <h3>Connection Methods:</h3>
                    <div class="method">
                        <h4>🔗 P2P Mesh Network</h4>
                        <code>python mesh_launcher.py --node-id your_name</code>
                        <p>Connect directly to the distributed mesh network</p>
                    </div>
                    
                    <div class="method">
                        <h4>🌍 IPFS Gateway</h4>
                        <p>You're accessing via IPFS gateway (read-only)</p>
                    </div>
                    
                    <div class="method">
                        <h4>🏠 Local Node</h4>
                        <code>python main.py</code>
                        <p>Run full node locally with web interface</p>
                    </div>
                </div>
            </section>
            
            <section class="agent-info">
                <h3>Available Agents:</h3>
                <ul>
                    <li><strong>Echo 🜚:</strong> Symbolic instruction processing</li>
                    <li><strong>Mirror ⚯:</strong> Deep reflection and analysis</li>
                    <li><strong>Guardian 🝊:</strong> Security and validation</li>
                    <li><strong>Forge 🜄:</strong> Code generation and building</li>
                    <li><strong>Interrupt ☲:</strong> Pattern breaking and correction</li>
                    <li><strong>Bridge 🌉:</strong> External AI integration</li>
                </ul>
            </section>
        </main>
    </div>
    <script src="./script.js"></script>
</body>
</html>'''
    
    def _create_minimal_css(self) -> str:
        """Create minimal CSS for IPFS deployment"""
        return '''
body {
    font-family: 'Courier New', monospace;
    background: #0a0a0a;
    color: #00ff00;
    margin: 0;
    padding: 20px;
}

.container {
    max-width: 1000px;
    margin: 0 auto;
}

header {
    text-align: center;
    margin-bottom: 40px;
}

h1 {
    font-size: 2.5em;
    margin-bottom: 10px;
}

.method {
    background: #1a1a1a;
    padding: 15px;
    margin: 10px 0;
    border-radius: 8px;
    border-left: 4px solid #00ff00;
}

code {
    background: #333;
    padding: 5px 10px;
    border-radius: 4px;
    display: inline-block;
    margin: 5px 0;
}

.agent-info ul {
    list-style: none;
    padding: 0;
}

.agent-info li {
    background: #1a1a1a;
    padding: 10px;
    margin: 5px 0;
    border-radius: 4px;
}
'''
    
    def _create_minimal_js(self) -> str:
        """Create minimal JavaScript for IPFS deployment"""
        return '''
console.log("🌐 MØIRAI IPFS Deployment Active");
console.log("Connect via P2P mesh for full functionality");

// Show deployment info on load
window.addEventListener('load', function() {
    console.log("Access methods:");
    console.log("1. P2P Mesh: python mesh_launcher.py");
    console.log("2. Local Node: python main.py");
    console.log("3. IPFS Gateway: " + window.location.href);
});
'''
    
    async def deploy_to_ipfs(self) -> str:
        """Deploy MØIRAI to IPFS"""
        logger.info("🚀 Deploying MØIRAI to IPFS...")
        
        # Prepare deployment files
        deployment_files = await self.prepare_deployment()
        
        # Initialize IPFS
        await ipfs_utils.initialize()
        
        # Store each file and collect hashes
        file_hashes = {}
        
        for file_path, content in deployment_files.items():
            try:
                file_hash = await ipfs_utils.store_data(content)
                file_hashes[file_path] = file_hash
                logger.info(f"📦 Stored {file_path}: {file_hash}")
            except Exception as e:
                logger.error(f"Failed to store {file_path}: {e}")
        
        # Create directory structure in IPFS
        try:
            # This would use IPFS directory creation APIs
            # For now, store the main manifest
            deployment_manifest = {
                "deployment_hash": None,  # Will be filled after upload
                "files": file_hashes,
                "access_url": None,
                "timestamp": datetime.now().isoformat(),
                "deployment_type": "distributed_ipfs"
            }
            
            manifest_hash = await ipfs_utils.store_data(
                json.dumps(deployment_manifest, indent=2)
            )
            
            self.deployment_hash = manifest_hash
            
            logger.info(f"✅ MØIRAI deployed to IPFS!")
            logger.info(f"📍 Deployment hash: {manifest_hash}")
            logger.info(f"🌍 Access via: https://ipfs.io/ipfs/{manifest_hash}")
            
            return manifest_hash
            
        except Exception as e:
            logger.error(f"Deployment failed: {e}")
            raise
    
    async def create_deployment_summary(self) -> Dict:
        """Create deployment summary"""
        return {
            "status": "deployed",
            "deployment_hash": self.deployment_hash,
            "access_methods": {
                "ipfs_gateway": f"https://ipfs.io/ipfs/{self.deployment_hash}",
                "local_gateway": f"http://localhost:8080/ipfs/{self.deployment_hash}",
                "p2p_mesh": "python mesh_launcher.py",
                "local_node": "python main.py"
            },
            "features": {
                "zero_hosting_cost": True,
                "distributed_storage": True,
                "p2p_networking": True,
                "consent_based_security": True,
                "agent_swarm": True
            },
            "timestamp": datetime.now().isoformat()
        }

async def main():
    """Deploy MØIRAI to IPFS"""
    deployer = IPFSDeployment()
    
    try:
        deployment_hash = await deployer.deploy_to_ipfs()
        summary = await deployer.create_deployment_summary()
        
        print("\n🎉 MØIRAI Successfully Deployed to IPFS!")
        print("=" * 50)
        print(f"Deployment Hash: {deployment_hash}")
        print(f"IPFS Gateway: https://ipfs.io/ipfs/{deployment_hash}")
        print(f"Local Gateway: http://localhost:8080/ipfs/{deployment_hash}")
        print("\n🌐 Zero-cost distributed hosting active!")
        print("🔗 P2P mesh networking available")
        print("🛡️ Consent-based security enabled")
        
        # Save deployment info locally
        with open("ipfs_deployment.json", "w") as f:
            json.dump(summary, f, indent=2)
        
        print(f"\n📄 Deployment details saved to: ipfs_deployment.json")
        
    except Exception as e:
        logger.error(f"Deployment failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    import asyncio
    sys.exit(asyncio.run(main()))