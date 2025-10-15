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
    
    @abstractmethod
    async def process_message(self, message: AgentMessage) -> Optional[Any]:
        """Process incoming message - must be implemented by subclasses
        Can return str, dict, or any JSON-serializable response"""
        pass
    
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
