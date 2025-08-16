#!/usr/bin/env python3
"""
Standalone Demo of MØIRAI Consent-Based Mesh Networking
Shows ChatGPT's enhanced features integrated with our sophisticated system
"""

import asyncio
import sys
from core.p2p_networking import P2PNetworking
from core.propagation_engine import PropagationEngine
from core.ipfs_utils import ipfs_utils

async def run_mesh_node():
    """Run a standalone mesh node with consent protocol"""
    print("🌐 MØIRAI Mesh Node with Consent Protocol")
    print("=" * 45)
    
    # Create mesh node
    node_id = "consent_demo_node"
    mesh_network = P2PNetworking(node_id, listen_port=1337)
    
    print(f"🔑 Node ID: {node_id}")
    print(f"🆔 Mesh ID: {mesh_network.mesh_id}")
    
    # Start networking
    success = await mesh_network.start_networking()
    if success:
        print(f"✅ Mesh node active on TCP port {mesh_network.actual_port}")
        print(f"📡 UDP discovery on port {mesh_network.discovery_port}")
        print("🔒 Consent protocol: ENABLED")
        print("🛡️ Guardian security: ACTIVE")
        
        # Test guardian functionality
        print(f"\n🛡️ Testing Guardian Security:")
        
        # Test approved peer
        approved_peer = {
            'ip_address': '192.168.1.50',
            'capabilities': ['moirai_agent_swarm', 'autonomous_consciousness'],
            'trust_score': 0.9,
            'moirai_version': '1.0.0'
        }
        
        approval = mesh_network._guardian_approve_peer(
            approved_peer['ip_address'], 
            approved_peer
        )
        print(f"  Valid peer (192.168.1.50): {'✅ APPROVED' if approval else '❌ DENIED'}")
        
        # Test blocked peer
        blocked_peer = {
            'ip_address': '192.168.1.100',  # In blocklist
            'capabilities': ['moirai_agent_swarm'],
            'trust_score': 0.8,
            'moirai_version': '1.0.0'
        }
        
        blocking = mesh_network._guardian_approve_peer(
            blocked_peer['ip_address'],
            blocked_peer
        )
        print(f"  Blocked peer (192.168.1.100): {'❌ UNEXPECTED APPROVAL' if blocking else '✅ CORRECTLY BLOCKED'}")
        
        # Test insufficient capabilities
        weak_peer = {
            'ip_address': '192.168.1.75',
            'capabilities': ['basic_networking'],  # Missing required capabilities
            'trust_score': 1.0,
            'moirai_version': '1.0.0'
        }
        
        capability_check = mesh_network._guardian_approve_peer(
            weak_peer['ip_address'],
            weak_peer
        )
        print(f"  Weak capabilities: {'❌ UNEXPECTED APPROVAL' if capability_check else '✅ CORRECTLY BLOCKED'}")
        
        # Test propagation engine
        print(f"\n🚀 Testing Propagation Engine:")
        prop_engine = PropagationEngine(mesh_network)
        
        prop_approval = prop_engine.guardian_approve_propagation(approved_peer)
        print(f"  Propagation to valid peer: {'✅ APPROVED' if prop_approval else '❌ DENIED'}")
        
        stats = prop_engine.get_propagation_stats()
        print(f"  Propagation stats: {stats['total_attempts']} attempts, {stats['successful_propagations']} successes")
        
        # Test IPFS integration
        print(f"\n📦 Testing IPFS Integration:")
        
        test_manifest = {
            'agent_type': 'consent_bridge',
            'version': '1.0.0',
            'capabilities': ['consent_protocol', 'guardian_security'],
            'security_features': ['consent_required', 'guardian_approval', 'blocklist_checking']
        }
        
        manifest_hash = ipfs_utils.upload_agent_manifest(test_manifest)
        if manifest_hash:
            print(f"  ✅ Manifest uploaded: {manifest_hash[:20]}...")
            
            # Test retrieval
            retrieved = ipfs_utils.retrieve_from_ipfs(manifest_hash)
            if retrieved:
                print(f"  ✅ Manifest retrieved successfully")
            else:
                print(f"  ❌ Failed to retrieve manifest")
        else:
            print(f"  ❌ Failed to upload manifest")
        
        ipfs_stats = ipfs_utils.get_network_stats()
        print(f"  📊 Storage mode: {ipfs_stats.get('mode', 'unknown')}")
        print(f"  📊 Cached items: {ipfs_stats.get('cached_items', 0)}")
        
        # Show network status
        print(f"\n📊 Final Network Status:")
        print(f"  🌐 TCP Server: {mesh_network.actual_port} (Real Socket)")
        print(f"  📡 UDP Discovery: {mesh_network.discovery_port} (Broadcasting)")
        print(f"  🔗 Connected Peers: {len(mesh_network.peer_nodes)}")
        print(f"  🔒 Consent Protocol: Enabled")
        print(f"  🛡️ Guardian Security: Active")
        print(f"  📦 IPFS Storage: {ipfs_stats.get('mode', 'unknown')}")
        
        print(f"\n✨ Enhanced Features from ChatGPT Integration:")
        print(f"  🤝 Consent-based peer connections")
        print(f"  🛡️ Guardian approval with blocklist")
        print(f"  🚀 Propagation engine with security checks")
        print(f"  📦 IPFS manifest storage (with local fallback)")
        print(f"  🔌 Command-line mesh mode")
        
        print(f"\n📡 Running mesh node... (Press Ctrl+C to stop)")
        
        try:
            # Keep running for demo
            for i in range(30):  # Run for 30 seconds
                await asyncio.sleep(1)
                if i % 10 == 0:
                    print(f"  🔄 Mesh active - {30-i}s remaining")
        except KeyboardInterrupt:
            print(f"\n🔌 Shutting down mesh node...")
        
        # Stop networking
        await mesh_network.stop_networking()
        print(f"✅ Mesh node stopped cleanly")
        
    else:
        print(f"❌ Failed to start mesh networking")
        sys.exit(1)

if __name__ == "__main__":
    try:
        asyncio.run(run_mesh_node())
    except KeyboardInterrupt:
        print(f"\n🔌 Demo interrupted by user")
    except Exception as e:
        print(f"❌ Demo error: {e}")
        sys.exit(1)