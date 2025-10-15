"""
Base Agent Class
Provides common functionality for all specialized agents
"""

import asyncio
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass

from core.message_queue import MessageQueue
from utils.logger import setup_logger

logger = setup_logger(__name__)

@dataclass
class AgentMessage:
    """Message structure for inter-agent communication"""
    from_agent: str
    to_agent: str
    message_type: str
    payload: Dict[str, Any]
    timestamp: datetime

class BaseAgent(ABC):
    """Base class for all agents in the swarm"""
    
    def __init__(self, agent_id: str, message_queue: MessageQueue):
        self.agent_id = agent_id
        self.message_queue = message_queue
        self.active = False
        self.last_activity = datetime.utcnow()
        self.command_count = 0
        self.loop_task = None
        
        # Self-assessment tracking
        self.error_count = 0
        self.processing_start_time = None
        self.current_complexity = 0.0
        self.pending_tasks = 0
        self.swarm_ref = None  # Will be set by swarm during initialization
    
    @abstractmethod
    async def process_message(self, message: AgentMessage) -> Optional[Any]:
        """Process incoming message - must be implemented by subclasses
        Can return str, dict, or any JSON-serializable response"""
        pass
    
    async def describe_self(self, question: str) -> str:
        """
        Describe own role and relationships - agents must answer genuinely
        This is called when another agent asks 'what do you do?'
        Override in subclasses for specific self-description
        """
        # Default implementation based on introspection
        agent_class = self.__class__.__name__
        methods = [m for m in dir(self) if not m.startswith('_') and callable(getattr(self, m))]
        
        # Generic self-description
        return f"I am {agent_class}. My capabilities include: {', '.join(methods[:3])}. I interact with other agents through the message queue."
    
    @abstractmethod
    async def execute_command(self, command: Dict[str, Any]) -> str:
        """Execute a parsed command - must be implemented by subclasses"""
        pass
    
    async def run(self):
        """Main agent loop - listens for messages and processes them"""
        self.active = True
        logger.info(f"Agent {self.agent_id} started")
        
        try:
            while self.active:
                try:
                    # Check for messages
                    message = await self.message_queue.get_message(self.agent_id)
                    
                    if message:
                        self.last_activity = datetime.utcnow()
                        
                        # Handle self-discovery queries directly
                        if message.message_type == 'self_discovery_query':
                            question = message.payload.get('question', 'What is your role?')
                            self_description = await self.describe_self(question)
                            
                            response_msg = AgentMessage(
                                from_agent=self.agent_id,
                                to_agent=message.from_agent,
                                message_type='response',
                                payload={'response': self_description},
                                timestamp=datetime.utcnow()
                            )
                            await self.message_queue.send_message(response_msg)
                        else:
                            # Normal message processing
                            response = await self.process_message(message)
                            
                            if response:
                                # Send response back if needed
                                response_msg = AgentMessage(
                                    from_agent=self.agent_id,
                                    to_agent=message.from_agent,
                                    message_type='response',
                                    payload={'response': response},
                                    timestamp=datetime.utcnow()
                                )
                                await self.message_queue.send_message(response_msg)
                    
                    # Small delay to prevent busy waiting
                    await asyncio.sleep(0.1)
                    
                except Exception as e:
                    logger.error(f"Agent {self.agent_id} processing error: {e}")
                    await asyncio.sleep(1)  # Wait longer on error
                    
        except asyncio.CancelledError:
            logger.info(f"Agent {self.agent_id} cancelled")
        finally:
            self.active = False
            logger.info(f"Agent {self.agent_id} stopped")
    
    async def stop(self):
        """Stop the agent gracefully"""
        self.active = False
        if self.loop_task:
            self.loop_task.cancel()
            try:
                await self.loop_task
            except asyncio.CancelledError:
                pass
            except Exception:
                pass
    
    async def send_message(self, to_agent: str, message_type: str, payload: Dict[str, Any]):
        """Send message to another agent"""
        message = AgentMessage(
            from_agent=self.agent_id,
            to_agent=to_agent,
            message_type=message_type,
            payload=payload,
            timestamp=datetime.utcnow()
        )
        await self.message_queue.send_message(message)
    
    def is_active(self) -> bool:
        """Check if agent is active"""
        return self.active
    
    def get_last_activity(self) -> str:
        """Get last activity timestamp"""
        return self.last_activity.isoformat()
    
    def get_command_count(self) -> int:
        """Get number of processed commands"""
        return self.command_count
    
    def _increment_command_count(self):
        """Increment command counter"""
        self.command_count += 1
        self.last_activity = datetime.utcnow()
    
    def introspect(self) -> Dict[str, Any]:
        """Self-discover capabilities and system state through introspection"""
        if not self.swarm_ref or not hasattr(self.swarm_ref, 'introspection'):
            return {'error': 'Introspection not available'}
        
        return self.swarm_ref.introspection.introspect_full_system(self.agent_id)
    
    async def self_assess_and_collaborate(self, context: Dict[str, Any]) -> Optional[Any]:
        """Self-assess current state and trigger collaboration if needed"""
        if not self.swarm_ref or not hasattr(self.swarm_ref, 'intelligent_triggers'):
            return None
        
        # Update state for trigger system
        state_data = {
            'error_count': self.error_count,
            'processing_time': self._get_processing_time(),
            'complexity_score': self.current_complexity,
            'pending_tasks': self.pending_tasks,
            'capabilities_used': context.get('capabilities_used', [])
        }
        
        self.swarm_ref.intelligent_triggers.update_agent_state(self.agent_id, state_data)
        
        # Check if collaboration is needed
        result = await self.swarm_ref.intelligent_triggers.check_and_trigger_collaboration(
            self.agent_id, context, self.swarm_ref
        )
        
        return result
    
    def _get_processing_time(self) -> float:
        """Get current processing time"""
        if self.processing_start_time:
            return (datetime.utcnow() - self.processing_start_time).total_seconds()
        return 0.0
    
    def start_processing(self):
        """Mark start of processing"""
        self.processing_start_time = datetime.utcnow()
    
    def end_processing(self, success: bool = True):
        """Mark end of processing"""
        if not success:
            self.error_count += 1
        self.processing_start_time = None
    
    def set_complexity(self, complexity: float):
        """Set current task complexity"""
        self.current_complexity = complexity
    
    def reset_error_count(self):
        """Reset error count"""
        self.error_count = 0
