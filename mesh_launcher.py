#!/usr/bin/env python3
"""
MØIRAI P2P Mesh Network Launcher
Independent deployment without hosting dependencies
"""

import asyncio
import sys
import argparse
import json
from datetime import datetime
from core.p2p_networking import P2PNetworking
from core.propagation_engine import PropagationEngine
from core.ipfs_utils import ipfs_utils
from core.swarm import AgentSwarm
from utils.logger import setup_logger

logger = setup_logger(__name__)

class MeshNode:
    """Independent MØIRAI mesh node"""
    
    def __init__(self, node_id: str, port: int = 0):
        self.node_id = node_id
        self.mesh_network = P2PNetworking(node_id, listen_port=port)
        self.propagation_engine = None  # Will initialize with mesh network
        self.agent_swarm = None
        self.ipfs_enabled = False
        
    async def start(self, enable_agents=True, enable_ipfs=True):
        """Start the mesh node with optional components"""
        logger.info(f"🌐 Starting MØIRAI Mesh Node: {self.node_id}")
        
        # Start P2P networking
        success = await self.mesh_network.start_networking()
        if not success:
            logger.error("Failed to start P2P networking")
            return False
            
        logger.info(f"✅ P2P mesh active on port {self.mesh_network.actual_port}")
        logger.info(f"📡 Discovery on UDP port {self.mesh_network.discovery_port}")
        
        # Initialize IPFS if enabled
        if enable_ipfs:
            try:
                await ipfs_utils.initialize()
                self.ipfs_enabled = True
                logger.info("🌍 IPFS integration active")
                
                # Publish node info to IPFS
                node_info = {
                    "node_id": self.node_id,
                    "mesh_id": self.mesh_network.mesh_id,
                    "port": self.mesh_network.actual_port,
                    "capabilities": self.mesh_network.capabilities,
                    "timestamp": datetime.now().isoformat(),
                    "public_key": self.mesh_network.public_key if hasattr(self.mesh_network, 'public_key') else None
                }
                
                ipfs_hash = await ipfs_utils.store_data(json.dumps(node_info))
                logger.info(f"📦 Node info published to IPFS: {ipfs_hash}")
                
            except Exception as e:
                logger.warning(f"IPFS initialization failed: {e}")
                logger.info("Continuing without IPFS integration")
        
        # Start agent swarm if enabled
        if enable_agents:
            try:
                from core.swarm import AgentSwarm
                self.agent_swarm = AgentSwarm()
                await self.agent_swarm.start()
                logger.info("🤖 Agent swarm active")
                
                # Register mesh message handlers
                self.mesh_network.register_message_handler(
                    "agent_command", 
                    self._handle_agent_command
                )
                
            except Exception as e:
                logger.warning(f"Agent swarm initialization failed: {e}")
                logger.info("Continuing with networking only")
        
        return True
    
    async def _handle_agent_command(self, message):
        """Handle agent commands received via mesh network"""
        if not self.agent_swarm:
            return {"error": "Agent swarm not available"}
            
        try:
            command = message.payload.get("command")
            context = message.payload.get("context", "mesh_network")
            
            result = await self.agent_swarm.process_command(command, context)
            return {"result": result, "node_id": self.node_id}
            
        except Exception as e:
            logger.error(f"Error processing mesh command: {e}")
            return {"error": str(e)}
    
    async def run_interactive(self):
        """Run interactive mesh node with command interface"""
        print("\n🌐 MØIRAI Mesh Node Interactive Mode")
        print("=" * 50)
        print(f"Node ID: {self.node_id}")
        print(f"Mesh ID: {self.mesh_network.mesh_id}")
        print(f"Port: {self.mesh_network.actual_port}")
        print(f"IPFS: {'✅ Enabled' if self.ipfs_enabled else '❌ Disabled'}")
        print(f"Agents: {'✅ Active' if self.agent_swarm else '❌ Disabled'}")
        print("\nCommands:")
        print("  /peers - List discovered peers")
        print("  /status - Show node status")
        print("  /broadcast <message> - Broadcast to mesh")
        print("  /ipfs <data> - Store data in IPFS")
        print("  @<agent> <command> - Send command to agent")
        print("  /quit - Exit")
        print()
        
        while True:
            try:
                command = input("mesh> ").strip()
                
                if command == "/quit":
                    break
                elif command == "/peers":
                    await self._show_peers()
                elif command == "/status":
                    await self._show_status()
                elif command.startswith("/broadcast "):
                    message = command[11:]
                    await self._broadcast_message(message)
                elif command.startswith("/ipfs "):
                    data = command[6:]
                    await self._store_ipfs(data)
                elif command.startswith("@"):
                    await self._process_agent_command(command)
                elif command:
                    print("Unknown command. Type /quit to exit.")
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
        
        await self.stop()
    
    async def _show_peers(self):
        """Display discovered peers"""
        peers = self.mesh_network.peer_nodes
        if not peers:
            print("No peers discovered yet")
            return
            
        print(f"\nDiscovered Peers ({len(peers)}):")
        for node_id, peer in peers.items():
            print(f"  {node_id}: {peer.ip_address}:{peer.port}")
            print(f"    Capabilities: {', '.join(peer.capabilities)}")
            print(f"    Trust Score: {peer.trust_score}")
            print(f"    Last Seen: {peer.last_seen}")
    
    async def _show_status(self):
        """Display node status"""
        print(f"\nNode Status:")
        print(f"  ID: {self.node_id}")
        print(f"  Mesh: {self.mesh_network.mesh_id}")
        print(f"  Port: {self.mesh_network.actual_port}")
        print(f"  Peers: {len(self.mesh_network.peer_nodes)}")
        print(f"  IPFS: {'Active' if self.ipfs_enabled else 'Inactive'}")
        
        if self.agent_swarm:
            status = self.agent_swarm.get_status()
            print(f"  Agents: {status.get('total_agents', 0)} active")
            print(f"  Commands Processed: {status.get('command_history_size', 0)}")
    
    async def _broadcast_message(self, message):
        """Broadcast message to mesh network"""
        try:
            await self.mesh_network.broadcast_message("chat", {"text": message})
            print(f"✅ Broadcasted: {message}")
        except Exception as e:
            print(f"❌ Broadcast failed: {e}")
    
    async def _store_ipfs(self, data):
        """Store data in IPFS"""
        if not self.ipfs_enabled:
            print("❌ IPFS not enabled")
            return
            
        try:
            ipfs_hash = await ipfs_utils.store_data(data)
            print(f"✅ Stored in IPFS: {ipfs_hash}")
            print(f"   Access via: ipfs://{ipfs_hash}")
        except Exception as e:
            print(f"❌ IPFS storage failed: {e}")
    
    async def _process_agent_command(self, command):
        """Process agent command"""
        if not self.agent_swarm:
            print("❌ Agent swarm not active")
            return
            
        try:
            result = await self.agent_swarm.process_command(command, "mesh_interactive")
            print(f"🤖 {result.get('agent', 'Unknown')}: {result.get('response', 'No response')}")
        except Exception as e:
            print(f"❌ Agent command failed: {e}")
    
    async def stop(self):
        """Stop the mesh node"""
        logger.info("Stopping mesh node...")
        
        if self.agent_swarm:
            await self.agent_swarm.stop()
            
        if self.mesh_network:
            await self.mesh_network.stop_networking()
            
        logger.info("Mesh node stopped")

async def main():
    """Main mesh launcher"""
    parser = argparse.ArgumentParser(description="MØIRAI P2P Mesh Network")
    parser.add_argument("--node-id", default=None, help="Node identifier")
    parser.add_argument("--port", type=int, default=0, help="Listen port (0 for auto)")
    parser.add_argument("--no-agents", action="store_true", help="Disable agent swarm")
    parser.add_argument("--no-ipfs", action="store_true", help="Disable IPFS integration")
    parser.add_argument("--daemon", action="store_true", help="Run as daemon (no interactive mode)")
    
    args = parser.parse_args()
    
    # Generate node ID if not provided
    if not args.node_id:
        import uuid
        args.node_id = f"mesh_node_{uuid.uuid4().hex[:8]}"
    
    # Create and start mesh node
    node = MeshNode(args.node_id, args.port)
    
    try:
        success = await node.start(
            enable_agents=not args.no_agents,
            enable_ipfs=not args.no_ipfs
        )
        
        if not success:
            logger.error("Failed to start mesh node")
            return 1
        
        if args.daemon:
            # Run as daemon
            logger.info("Running in daemon mode (Ctrl+C to stop)")
            try:
                while True:
                    await asyncio.sleep(1)
            except KeyboardInterrupt:
                pass
        else:
            # Run interactive mode
            await node.run_interactive()
            
    except Exception as e:
        logger.error(f"Mesh node error: {e}")
        return 1
    finally:
        await node.stop()
    
    return 0

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))