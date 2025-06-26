"""
Core Agent Swarm Implementation
Manages multiple agents with async execution and message routing
"""

import asyncio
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
from core.symbolic_protocol import SymbolicProtocol
from core.message_queue import MessageQueue
from validation.ra_gates import RAGateValidator
from analysis.sentiment import SentimentAnalyzer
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
        self.running = False
        self.symbolic_protocol = SymbolicProtocol(self)
        self._initialize_agents()
    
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
            ('openai', OpenAIAgent)
        ]
        
        for agent_id, agent_class in agents_config:
            try:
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
                # Execute command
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
            'message_queue_size': len(self.message_queue.messages)
        }
    
    def list_agents(self) -> List[str]:
        """Get list of available agent IDs"""
        return list(self.agents.keys())
