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

async def main():
    """Main entry point for the application"""
    try:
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
    # Ensure event loop compatibility
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    asyncio.run(main())
