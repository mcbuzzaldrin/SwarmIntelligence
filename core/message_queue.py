"""
Message Queue System
Handles inter-agent communication and message routing
"""

import asyncio
from typing import Dict, List, Optional
from collections import defaultdict, deque
from datetime import datetime

from utils.logger import setup_logger

logger = setup_logger(__name__)

class MessageQueue:
    """Async message queue for agent communication"""
    
    def __init__(self, max_queue_size: int = 1000):
        self.messages = defaultdict(deque)  # agent_id -> messages
        self.max_queue_size = max_queue_size
        self.lock = asyncio.Lock()
        self.waiters = defaultdict(list)  # agent_id -> list of waiting futures
    
    async def send_message(self, message):
        """Send message to target agent"""
        async with self.lock:
            target_queue = self.messages[message.to_agent]
            
            # Check queue size limit
            if len(target_queue) >= self.max_queue_size:
                # Remove oldest message to make room
                target_queue.popleft()
                logger.warning(f"Queue full for {message.to_agent}, dropped oldest message")
            
            # Add new message
            target_queue.append(message)
            
            # Notify waiting agents
            if message.to_agent in self.waiters:
                waiters = self.waiters[message.to_agent]
                for waiter in waiters:
                    if not waiter.cancelled():
                        waiter.set_result(message)
                self.waiters[message.to_agent].clear()
    
    async def get_message(self, agent_id: str, timeout: float = 0.1):
        """Get next message for agent (non-blocking with short timeout)"""
        async with self.lock:
            queue = self.messages[agent_id]
            
            # Check if message is immediately available
            if queue:
                return queue.popleft()
        
        # No message available, wait briefly
        try:
            future = asyncio.Future()
            self.waiters[agent_id].append(future)
            return await asyncio.wait_for(future, timeout=timeout)
        except asyncio.TimeoutError:
            # Remove from waiters list
            async with self.lock:
                if future in self.waiters[agent_id]:
                    self.waiters[agent_id].remove(future)
            return None
    
    async def get_message_blocking(self, agent_id: str):
        """Get next message for agent (blocking)"""
        while True:
            async with self.lock:
                queue = self.messages[agent_id]
                if queue:
                    return queue.popleft()
            
            # Wait for message
            future = asyncio.Future()
            self.waiters[agent_id].append(future)
            try:
                return await future
            except asyncio.CancelledError:
                # Remove from waiters list
                async with self.lock:
                    if future in self.waiters[agent_id]:
                        self.waiters[agent_id].remove(future)
                raise
    
    def get_queue_size(self, agent_id: str) -> int:
        """Get current queue size for agent"""
        return len(self.messages[agent_id])
    
    def get_total_messages(self) -> int:
        """Get total number of queued messages"""
        return sum(len(queue) for queue in self.messages.values())
    
    def clear_queue(self, agent_id: str):
        """Clear all messages for specific agent"""
        self.messages[agent_id].clear()
    
    def clear_all_queues(self):
        """Clear all message queues"""
        self.messages.clear()
        self.waiters.clear()
