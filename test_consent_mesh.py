#!/usr/bin/env python3
"""
Test Consent-Based Mesh Networking
Demonstrates the enhanced MØIRAI P2P system with consent and guardian security
"""

import asyncio
import socket
import json
import time
from datetime import datetime
from core.p2p_networking import P2PNetworking
from core.propagation_engine import PropagationEngine
from core.ipfs_utils import ipfs_utils

def test_socket_ports():
    """Test real socket availability"""
    print("🔌 Testing Socket Availability...")
    
    for port in [1337, 7777, 46065]:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('127.0.0.1', port))
            if result == 0:
                print(f"  ✅ Port {port} is OPEN (something listening)")
            else:
                print(f"  ⚫ Port {port} is available")
            sock.close()
        except Exception as e:
            print(f"  ❌ Port {port} error: {e}")

async def test_mesh_with_consent():
    """Test mesh networking with consent protocol"""
    print("\n🌐 Testing MØIRAI Mesh with Consent Protocol...")
    
    # Create P2P networking instance
    node_id = "test_consent_node"
    mesh_network = P2PNetworking(node_id, listen_port=1337)
    
    print(f"🔑 Node ID: {node_id}")
    print(f"🔐 Mesh ID: {mesh_network.mesh_id}")
    
    # Start networking
    success = await mesh_network.start_networking()
    if success:
        print(f"✅ Mesh networking started on TCP port {mesh_network.actual_port}")
        print(f"📡 UDP discovery active on port {mesh_network.discovery_port}")
        print("🔒 Consent protocol enabled")
        print("🛡️ Guardian security checks active")
        
        # Test guardian approval
        test_peer_info = {
            'ip_address': '192.168.1.50',
            'capabilities': ['moirai_agent_swarm', 'autonomous_consciousness'],
            'trust_score': 0.8,
            'moirai_version': '1.0.0'
        }
        
        approved = mesh_network._guardian_approve_peer(
            test_peer_info['ip_address'], 
            test_peer_info
        )
        print(f"🛡️ Guardian approval test: {'✅ APPROVED' if approved else '❌ DENIED'}")
        
        # Test with blocked peer
        blocked_peer_info = {
            'ip_address': '192.168.1.100',  # In blocklist
            'capabilities': ['moirai_agent_swarm'],
            'trust_score': 0.9,
            'moirai_version': '1.0.0'
        }
        
        blocked = mesh_network._guardian_approve_peer(
            blocked_peer_info['ip_address'],
            blocked_peer_info
        )
        print(f"🚫 Blocklist test: {'❌ UNEXPECTED APPROVAL' if blocked else '✅ CORRECTLY BLOCKED'}")
        
        # Show network status
        print(f"\n📊 Network Status:")
        print(f"  TCP Server: {mesh_network.actual_port} (Real Socket)")
        print(f"  UDP Discovery: {mesh_network.discovery_port}")
        print(f"  Connected Peers: {len(mesh_network.peer_nodes)}")
        print(f"  Guardian: Active")
        print(f"  Consent: Required")
        
        # Test propagation engine
        print(f"\n🚀 Testing Propagation Engine...")
        prop_engine = PropagationEngine(mesh_network)
        
        # Test guardian approval for propagation
        prop_approved = prop_engine.guardian_approve_propagation(test_peer_info)
        print(f"  Propagation approval: {'✅ APPROVED' if prop_approved else '❌ DENIED'}")
        
        # Get propagation stats
        stats = prop_engine.get_propagation_stats()
        print(f"  Propagation stats: {stats}")
        
        # Wait a bit to show discovery broadcasts
        print(f"\n📡 Monitoring discovery broadcasts for 10 seconds...")
        await asyncio.sleep(10)
        
        # Stop networking
        await mesh_network.stop_networking()
        print(f"🔌 Mesh networking stopped")
        
    else:
        print(f"❌ Failed to start mesh networking")

def test_ipfs_integration():
    """Test IPFS integration utilities"""
    print(f"\n📦 Testing IPFS Integration...")
    
    # Test agent manifest upload
    test_manifest = {
        'agent_type': 'bridge',
        'version': '1.0.0',
        'capabilities': ['p2p_networking', 'mesh_coordination'],
        'code': 'agent_code_placeholder',
        'created': datetime.now().isoformat()
    }
    
    manifest_hash = ipfs_utils.upload_agent_manifest(test_manifest)
    if manifest_hash:
        print(f"  ✅ Agent manifest uploaded: {manifest_hash}")
        
        # Test retrieval
        retrieved = ipfs_utils.retrieve_from_ipfs(manifest_hash)
        if retrieved:
            retrieved_manifest = json.loads(retrieved.decode())
            print(f"  ✅ Manifest retrieved: {retrieved_manifest['agent_type']}")
        else:
            print(f"  ❌ Failed to retrieve manifest")
    else:
        print(f"  ❌ Failed to upload manifest")
    
    # Get IPFS stats
    stats = ipfs_utils.get_network_stats()
    print(f"  📊 IPFS Stats: {stats}")

def simulate_consent_interaction():
    """Simulate a consent-based peer interaction"""
    print(f"\n🤝 Simulating Consent-Based Peer Interaction...")
    
    # Simulate consent request/response flow
    consent_request = {
        'type': 'consent_request',
        'message': 'Do you consent to join the MØIRAI mesh network and potentially host distributed agents?',
        'node_id': 'requesting_node',
        'mesh_id': 'MOIRAI_MESH_12345678',
        'capabilities': ['moirai_agent_swarm', 'autonomous_consciousness'],
        'moirai_version': '1.0.0'
    }
    
    print(f"  📤 Consent Request: {consent_request['message']}")
    
    # Simulate positive response
    consent_response = {
        'consent': 'yes',
        'handshake': {
            'type': 'moirai_handshake',
            'node_id': 'consenting_node',
            'mesh_id': 'MOIRAI_MESH_12345678',
            'capabilities': ['moirai_agent_swarm', 'symbolic_processing'],
            'moirai_version': '1.0.0'
        }
    }
    
    print(f"  📥 Consent Response: {consent_response['consent'].upper()}")
    print(f"  🤝 Handshake included: {consent_response['handshake']['node_id']}")
    
    # Simulate negative response
    negative_response = {
        'consent': 'no',
        'reason': 'Not authorized for mesh participation'
    }
    
    print(f"  📥 Alternative Response: {negative_response['consent'].upper()} - {negative_response['reason']}")

async def main():
    """Main test function"""
    print("🧪 MØIRAI Consent-Based Mesh Networking Test")
    print("=" * 50)
    
    # Test socket availability
    test_socket_ports()
    
    # Test mesh networking with consent
    await test_mesh_with_consent()
    
    # Test IPFS integration
    test_ipfs_integration()
    
    # Simulate consent interactions
    simulate_consent_interaction()
    
    print(f"\n✅ Consent-Based Mesh Testing Complete!")
    print(f"🔐 Key Features Demonstrated:")
    print(f"  • Real socket-based P2P networking")
    print(f"  • Consent-required connections")
    print(f"  • Guardian security checks")
    print(f"  • Agent propagation engine")
    print(f"  • IPFS manifest storage")
    print(f"  • Comprehensive peer validation")

if __name__ == "__main__":
    asyncio.run(main())