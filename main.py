#!/usr/bin/env python3
"""
Moirai AI Agent Swarm System
Entry point for Replit deployment
"""

import asyncio
import sys
import os
from app import create_app
from utils.logger import setup_logger

logger = setup_logger(__name__)

async def start_mesh_mode():
    """Start MØIRAI in mesh-only mode for P2P networking"""
    try:
        from core.p2p_networking import P2PNetworking
        
        print("🌐 Launching MØIRAI in Mesh Mode (with consent-based networking)...")
        logger.info("Starting mesh-only mode")
        
        # Create P2P networking instance
        node_id = "mesh_standalone"
        mesh_network = P2PNetworking(node_id, listen_port=1337)
        
        success = await mesh_network.start_networking()
        if success:
            print(f"✅ Mesh node active on port {mesh_network.actual_port}")
            print("🔒 All connections require explicit consent")
            print("🛡️ Guardian security checks enabled")
            print("📡 Broadcasting discovery packets...")
            print("📌 Press Ctrl+C to stop mesh node")
            
            # Keep running
            try:
                while mesh_network.is_running:
                    await asyncio.sleep(1)
            except KeyboardInterrupt:
                print("\n🔌 Mesh mode shutting down...")
                await mesh_network.stop_networking()
        else:
            print("❌ Failed to start mesh networking")
            sys.exit(1)
        
    except Exception as e:
        logger.error(f"Mesh mode error: {e}")
        sys.exit(1)

async def main():
    """Main entry point for the application"""
    try:
        # Check for mesh mode flag
        if "--mesh" in sys.argv:
            await start_mesh_mode()
            return
        
        logger.info("Starting Moirai AI Agent Swarm System...")
        
        # Create and configure the Flask app
        app = create_app()
        
        # Run the application
        logger.info("Application starting on http://0.0.0.0:5000")
        app.run(host='0.0.0.0', port=5000, debug=False)
        
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
