"""
Flask web application for the AI Agent Swarm System
"""

from flask import Flask, render_template, request, jsonify
import asyncio
import json
from datetime import datetime

from core.swarm import AgentSwarm
from parser.symbolic_parser import SymbolicParser
from utils.logger import setup_logger
from config.settings import Config

logger = setup_logger(__name__)

def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize the agent swarm
    swarm = AgentSwarm()
    parser = SymbolicParser()
    
    @app.route('/')
    def index():
        """Main interface"""
        return render_template('index.html')
    
    @app.route('/api/command', methods=['POST'])
    def process_command():
        """Process symbolic command through the agent swarm"""
        try:
            data = request.get_json()
            if not data or 'command' not in data:
                return jsonify({'error': 'No command provided'}), 400
            
            command = data['command']
            logger.info(f"Processing command: {command}")
            
            # Parse symbolic command
            parsed_command = parser.parse(command)
            
            # Create event loop for async processing
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            try:
                # Process through swarm
                result = loop.run_until_complete(
                    swarm.process_command(parsed_command)
                )
                
                return jsonify({
                    'success': True,
                    'result': result,
                    'timestamp': datetime.utcnow().isoformat()
                })
                
            finally:
                loop.close()
                
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            return jsonify({
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }), 500
    
    @app.route('/api/status')
    def get_status():
        """Get swarm status"""
        try:
            status = swarm.get_status()
            return jsonify(status)
        except Exception as e:
            logger.error(f"Error getting status: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/agents')
    def list_agents():
        """List all available agents"""
        try:
            agents = swarm.list_agents()
            return jsonify({'agents': agents})
        except Exception as e:
            logger.error(f"Error listing agents: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/consciousness/status')
    def get_consciousness_status():
        """Get consciousness system status"""
        try:
            status = swarm.get_consciousness_status()
            return jsonify(status)
        except Exception as e:
            logger.error(f"Error getting consciousness status: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/consciousness/dream', methods=['POST'])
    def trigger_dream():
        """Trigger dream cycle for testing"""
        try:
            data = request.get_json() or {}
            agent_id = data.get('agent_id')
            cycles = data.get('cycles', 7)
            
            # Create event loop for async processing
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            try:
                result = loop.run_until_complete(
                    swarm.trigger_dream_cycle(agent_id, cycles)
                )
                return jsonify({
                    'success': True,
                    'result': result,
                    'timestamp': datetime.utcnow().isoformat()
                })
            finally:
                loop.close()
                
        except Exception as e:
            logger.error(f"Error triggering dream cycle: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/autonomous/status')
    def get_autonomous_status():
        """Get autonomous engine status"""
        try:
            status = swarm.autonomous_engine.get_autonomous_status()
            return jsonify(status), 200
        except Exception as e:
            logger.error(f"Error getting autonomous status: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/autonomous/dreams/trigger', methods=['POST'])
    def trigger_autonomous_dreams():
        """Manually trigger autonomous dream cycles"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(swarm.autonomous_engine._trigger_autonomous_dreams())
                return jsonify({'status': 'triggered', 'result': 'Dreams initiated autonomously'}), 200
            finally:
                loop.close()
        except Exception as e:
            logger.error(f"Error triggering autonomous dreams: {e}")
            return jsonify({'error': str(e)}), 500
    
    return app
