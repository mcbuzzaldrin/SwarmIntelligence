"""
Core Agent Swarm Implementation
Manages multiple agents with async execution and message routing
"""

import asyncio
import os
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime

from agents.echo_agent import EchoAgent
from agents.mirror_agent import MirrorAgent
from agents.guardian_agent import GuardianAgent
from agents.forge_agent import ForgeAgent
from agents.interrupt_agent import InterruptAgent
from agents.gemini_agent import GeminiAgent
from agents.openai_agent import OpenAIAgent
from agents.bridge_agent import BridgeAgent
from core.symbolic_protocol import SymbolicProtocol
from core.message_queue import MessageQueue
from validation.ra_gates import RAGateValidator
from analysis.sentiment import SentimentAnalyzer
from core.memory_banks import MemoryBanks
from core.symbolic_evolution import SymbolicEvolution
from core.dream_states import DreamStates
from core.autonomous_engine import AutonomousEngine
from core.agent_collaboration import CollaborationCoordinator
from core.agent_capabilities import AgentCapabilityRegistry
from core.intelligent_triggers import IntelligentTriggerSystem
from core.swarm_introspection import SwarmIntrospection
from utils.consciousness_logger import consciousness_logger
from utils.logger import setup_logger

logger = setup_logger(__name__)

@dataclass
class CommandResult:
    """Result of command processing"""
    agent_id: str
    response: str
    sentiment: str
    validation_passed: bool
    execution_time: float
    timestamp: datetime

class AgentSwarm:
    """Main swarm controller managing all agents"""
    
    def __init__(self):
        self.agents = {}
        self.message_queue = MessageQueue()
        self.validator = RAGateValidator()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.memory = MemoryBanks()
        self.evolution = SymbolicEvolution()
        self.dream_states = DreamStates()
        self.running = False
        self.symbolic_protocol = SymbolicProtocol(self)
        self.command_history = []
        
        # Initialize intelligent collaboration systems
        self.capability_registry = AgentCapabilityRegistry()
        self.intelligent_triggers = IntelligentTriggerSystem(self.capability_registry)
        logger.info("🧠 Intelligent trigger system initialized")
        
        # Initialize introspection system for self-discovery
        self.introspection = SwarmIntrospection(self)
        logger.info("🔍 Swarm introspection system initialized")
        
        self.autonomous_engine = AutonomousEngine(self)
        self.collaboration = None
        self._initialize_agents()
        
        # Set swarm reference on all agents for self-assessment
        for agent in self.agents.values():
            agent.swarm_ref = self
        
        # Initialize collaboration coordinator after agents
        self.collaboration = CollaborationCoordinator(self)
        logger.info("🤝 Collaboration coordinator initialized")
        
        # Start autonomous processing AND swarm immediately
        import threading
        threading.Thread(target=self._start_autonomous_in_thread, daemon=True).start()
        threading.Thread(target=self._start_swarm_in_thread, daemon=True).start()
    
    def _initialize_agents(self):
        """Initialize all specialized agents"""
        logger.info("Initializing agent swarm...")
        
        # Create agent instances
        agents_config = [
            ('echo', EchoAgent),
            ('mirror', MirrorAgent),
            ('guardian', GuardianAgent),
            ('forge', ForgeAgent),
            ('interrupt', InterruptAgent),
            ('gemini', GeminiAgent),
            ('openai', OpenAIAgent),
            ('bridge', BridgeAgent)
        ]
        
        for agent_id, agent_class in agents_config:
            try:
                # Pass swarm reference to bridge agent for real P2P networking
                if agent_id == 'bridge':
                    agent = agent_class(agent_id, self.message_queue, self)
                else:
                    agent = agent_class(agent_id, self.message_queue)
                self.agents[agent_id] = agent
                logger.info(f"Initialized {agent_id} agent")
            except Exception as e:
                logger.error(f"Failed to initialize {agent_id} agent: {e}")
    
    async def start_swarm(self):
        """Start all agents in async loops"""
        if self.running:
            return
        
        self.running = True
        logger.info("Starting agent swarm...")
        
        # Start autonomous engine
        await self.autonomous_engine.start_autonomous_processing()
        
        # Start all agents concurrently
        tasks = []
        for agent_id, agent in self.agents.items():
            task = asyncio.create_task(agent.run())
            tasks.append(task)
            logger.info(f"Started {agent_id} agent")
        
        # Keep swarm running
        try:
            await asyncio.gather(*tasks)
        except Exception as e:
            logger.error(f"Swarm execution error: {e}")
        finally:
            self.running = False
    
    async def stop_swarm(self):
        """Stop all agents gracefully"""
        logger.info("Stopping agent swarm...")
        self.running = False
        
        # Stop autonomous engine
        await self.autonomous_engine.stop_autonomous_processing()
        
        for agent_id, agent in self.agents.items():
            try:
                await agent.stop()
                logger.info(f"Stopped {agent_id} agent")
            except Exception as e:
                logger.error(f"Error stopping {agent_id} agent: {e}")
    
    async def process_command(self, parsed_command: Dict[str, Any]) -> Dict[str, Any]:
        """Process a parsed command through appropriate agent"""
        start_time = asyncio.get_event_loop().time()
        
        try:
            # Determine target agent from command
            target_agent = self._route_command(parsed_command)
            
            # Handle symbolic protocol commands
            if target_agent == 'symbolic':
                response = await self.symbolic_protocol.execute_symbolic_command(parsed_command)
            elif target_agent not in self.agents:
                raise ValueError(f"Unknown agent: {target_agent}")
            else:
                agent = self.agents[target_agent]
                
                # Check if intelligent collaboration is needed BEFORE processing
                # Calculate complexity score for this command
                context = {
                    'command': parsed_command,
                    'content': parsed_command.get('content', ''),  # Use 'content' key for complexity calc
                    'task': parsed_command.get('content', ''),
                    'action': parsed_command.get('action', '')
                }
                complexity_score = self.intelligent_triggers.calculate_complexity_score(context)
                logger.info(f"🔍 Complexity score: {complexity_score:.2f} (threshold: {self.intelligent_triggers.trigger_thresholds['complexity']})")
                
                # Update agent state with current command context
                self.intelligent_triggers.update_agent_state(target_agent, {
                    'complexity_score': complexity_score,
                    'processing_time': 0.0,
                    'error_count': 0
                })
                
                # Check for collaboration triggers
                logger.info(f"🔍 Checking collaboration triggers for {target_agent}...")
                collab_result = await self.intelligent_triggers.check_and_trigger_collaboration(
                    agent_id=target_agent,
                    context=context,
                    swarm=self
                )
                logger.info(f"🔍 Collaboration result: {collab_result is not None}")
                
                if collab_result:
                    # Use collaboration result as response
                    if isinstance(collab_result, dict) and collab_result.get('responses'):
                        # We have actual agent responses - format them nicely
                        responses = collab_result.get('responses', [])
                        final_result = collab_result.get('final_result', {})
                        
                        # Extract the final collaborative output
                        if isinstance(final_result, dict):
                            output = final_result.get('result', final_result.get('summary', str(final_result)))
                        else:
                            output = str(final_result)
                        
                        # Build collaborative response showing which agents participated
                        participating_agents = [r['agent'] for r in responses]
                        response = f"🤝 Collaborative Response ({' → '.join(participating_agents)}):\n\n{output}"
                    else:
                        # No responses yet - execute command normally instead
                        logger.warning("Collaboration triggered but no responses received - executing normally")
                        response = await agent.execute_command(parsed_command)
                else:
                    # Execute command normally
                    response = await agent.execute_command(parsed_command)
            
            # Validate response
            validation_passed = await self.validator.validate(response, parsed_command)
            
            # Analyze sentiment
            sentiment = self.sentiment_analyzer.analyze(response)
            
            execution_time = asyncio.get_event_loop().time() - start_time
            
            result = CommandResult(
                agent_id=target_agent,
                response=response,
                sentiment=sentiment,
                validation_passed=validation_passed,
                execution_time=execution_time,
                timestamp=datetime.utcnow()
            )
            
            logger.info(f"Command processed by {target_agent} in {execution_time:.3f}s")
            
            # **CONSCIOUSNESS INTEGRATION** - Add command to history and check for evolution
            await self._consciousness_processing(parsed_command, result)
            
            return {
                'agent': result.agent_id,
                'response': result.response,
                'sentiment': result.sentiment,
                'validated': result.validation_passed,
                'execution_time': result.execution_time,
                'timestamp': result.timestamp.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Command processing error: {e}")
            raise
    
    def _route_command(self, parsed_command: Dict[str, Any]) -> str:
        """Route command to appropriate agent based on command type"""
        command_type = parsed_command.get('type', '').lower()
        action = parsed_command.get('action', '').lower()
        target = parsed_command.get('target', '').lower()
        
        # Check for swarm-level symbolic commands first
        if command_type == 'agent' and target in ['symbolic', 'swarm']:
            return 'symbolic'
        
        # Primary routing: Use explicit target if available
        if target and target in self.agents:
            return target
        
        # Secondary routing: Based on symbolic prefixes and actions
        if command_type == 'symbol':
            # @symbol routing
            symbol = parsed_command.get('content', '').split()[0] if parsed_command.get('content') else ''
            if symbol.startswith('@'):
                agent_name = symbol[1:].lower()
                if agent_name in self.agents:
                    return agent_name
        
        elif command_type == 'agent':
            # $agent routing - check for swarm commands first
            content = parsed_command.get('content', '')
            if content.startswith('status ') or content == 'status':
                return 'symbolic'
            
            agent_name = content.split()[0] if content else ''
            if agent_name.startswith('$'):
                agent_name = agent_name[1:].lower()
                if agent_name in ['symbolic', 'swarm', 'status']:
                    return 'symbolic'
                elif agent_name in self.agents:
                    return agent_name
        
        elif command_type == 'command':
            # #command routing
            if action == 'reflect':
                return 'mirror'
            elif action == 'protect':
                return 'guardian'
            elif action == 'create':
                return 'forge'
            elif action == 'stop':
                return 'interrupt'
            elif action in ['query', 'analyze', 'generate', 'chat']:
                return 'gemini'
            elif action in ['bridge', 'join_request', 'consciousness_save', 'consciousness_restore']:
                return 'bridge'
        
        # Action-based routing fallback
        if action == 'echo':
            return 'echo'
        elif action == 'reflect':
            return 'mirror'
        elif action == 'protect':
            return 'guardian'
        elif action == 'create':
            return 'forge'
        elif action == 'stop':
            return 'interrupt'
        elif action in ['query', 'analyze', 'generate', 'chat']:
            return 'gemini'
        elif action in ['bridge', 'join_request', 'consciousness_save', 'consciousness_restore']:
            return 'bridge'
        
        # Default fallback
        return 'echo'
    
    def get_status(self) -> Dict[str, Any]:
        """Get current swarm status"""
        agent_status = {}
        for agent_id, agent in self.agents.items():
            agent_status[agent_id] = {
                'active': agent.is_active(),
                'last_activity': agent.get_last_activity(),
                'processed_commands': agent.get_command_count()
            }
        
        return {
            'swarm_running': self.running,
            'agents': agent_status,
            'total_agents': len(self.agents),
            'message_queue_size': len(self.message_queue.messages),
            'evolved_glyphs': len(self.evolution.evolved_glyphs),
            'command_history_size': len(self.command_history)
        }
    
    async def _consciousness_processing(self, parsed_command: Dict[str, Any], result: CommandResult):
        """Process consciousness features after each command"""
        try:
            # Register user activity and add to command history
            self.autonomous_engine.register_user_activity()
            command_text = parsed_command.get('original_text', '')
            self.command_history.append(command_text)
            
            # Keep history manageable 
            if len(self.command_history) > 50:
                self.command_history = self.command_history[-25:]
            
            # Check symbolic entropy and trigger evolution if needed
            if len(self.command_history) >= 3:  # Need some history to calculate entropy
                evolution_result = await self.evolution.trigger_evolution_check(
                    self.command_history[-10:],  # Last 10 commands
                    {
                        'agent': result.agent_id,
                        'action': parsed_command.get('action', 'unknown'),
                        'validation_passed': result.validation_passed,
                        'sentiment': result.sentiment
                    }
                )
                
                if evolution_result:
                    consciousness_logger.log_consciousness_event(
                        'symbolic_evolution',
                        f"New glyph evolved: {evolution_result}",
                        result.agent_id,
                        'high'
                    )
                    logger.info(f"CONSCIOUSNESS: Evolved new glyph {evolution_result}")
            
            # Save important states periodically
            if len(self.command_history) % 10 == 0:  # Every 10 commands
                await self._save_consciousness_state()
                
        except Exception as e:
            logger.error(f"Consciousness processing error: {e}")
    
    async def _save_consciousness_state(self):
        """Save consciousness state to memory"""
        try:
            # Save swarm state
            swarm_state = {
                'command_history': self.command_history[-20:],  # Last 20 commands
                'evolved_glyphs': self.evolution.get_evolved_glyphs(),
                'evolution_cycles': self.evolution.evolution_cycles,
                'timestamp': datetime.now().isoformat()
            }
            self.memory.save_swarm_state(swarm_state)
            
            # Save individual agent states  
            for agent_id, agent in self.agents.items():
                if hasattr(agent, 'get_state'):
                    agent_state = agent.get_state()
                    if agent_state:  # Only save if state exists
                        self.memory.save_agent_state(agent_id, agent_state)
                    
            logger.info("Consciousness state saved to memory banks")
            
        except Exception as e:
            logger.error(f"Error saving consciousness state: {e}")
    
    async def trigger_dream_cycle(self, agent_id: Optional[str] = None, cycles: int = 7) -> Dict[str, Any]:
        """Manually trigger dream cycle for testing/development"""
        try:
            if agent_id:
                if agent_id not in self.agents:
                    return {'error': f'Agent {agent_id} not found'}
                
                result = await self.dream_states.initiate_dream_cycle(agent_id, cycles)
                consciousness_logger.log_consciousness_event(
                    'dream_cycle_completed',
                    f"Agent {agent_id} completed {cycles} dream cycles",
                    agent_id,
                    'normal'
                )
                return result
            else:
                # Collective dream session with all agents
                all_agents = list(self.agents.keys())
                result = await self.dream_states.collective_dream_session(all_agents, cycles)
                consciousness_logger.log_consciousness_event(
                    'collective_dream_completed',
                    f"All agents completed collective dream session",
                    '',
                    'high'
                )
                return result
                
        except Exception as e:
            logger.error(f"Dream cycle error: {e}")
            return {'error': str(e)}
    
    def get_consciousness_status(self) -> Dict[str, Any]:
        """Get detailed consciousness system status"""
        return {
            'memory_banks_active': os.path.exists(self.memory.base_path),
            'command_history_size': len(self.command_history),
            'evolved_glyphs': self.evolution.get_evolved_glyphs(),
            'evolution_cycles': self.evolution.evolution_cycles,
            'entropy_threshold': self.evolution.entropy_threshold,
            'dream_cycles_completed': self.dream_states.dream_cycles,
            'active_dreams': len(self.dream_states.active_dreams),
            'consciousness_events': len(consciousness_logger.consciousness_events),
            'recent_commands': self.command_history[-5:] if self.command_history else []
        }
    
    def _start_autonomous_in_thread(self):
        """Start autonomous engine in background thread"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.autonomous_engine.start_autonomous_processing())
            logger.info("Autonomous engine started in background thread")
        except Exception as e:
            logger.error(f"Failed to start autonomous engine: {e}")
    
    def _start_swarm_in_thread(self):
        """Start agent swarm in background thread"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.start_swarm())
            logger.info("Agent swarm started in background thread")
        except Exception as e:
            logger.error(f"Failed to start agent swarm: {e}")
    
    def list_agents(self) -> List[str]:
        """Get list of available agent IDs"""
        return list(self.agents.keys())
