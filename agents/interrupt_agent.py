"""
Interrupt Agent
Handles interruption, stopping, and control flow management
"""

from typing import Dict, Any, Optional
from datetime import datetime
from core.agent_base import BaseAgent, AgentMessage
from utils.logger import setup_logger

logger = setup_logger(__name__)

class InterruptAgent(BaseAgent):
    """Agent that handles interruptions and control flow"""
    
    def __init__(self, agent_id: str, message_queue):
        super().__init__(agent_id, message_queue)
        self.interrupt_count = 0
        self.interrupt_history = []
        self.emergency_mode = False
    
    async def process_message(self, message: AgentMessage) -> Optional[str]:
        """Process incoming message"""
        try:
            payload = message.payload
            message_type = message.message_type
            
            if message_type == 'stop':
                content = payload.get('content', '')
                return await self._handle_stop(content, payload.get('parameters', {}))
            
            elif message_type == 'interrupt':
                priority = payload.get('priority', 'normal')
                return await self._handle_interrupt(payload.get('content', ''), priority)
            
            elif message_type == 'emergency':
                return await self._handle_emergency(payload.get('content', ''))
            
            elif message_type == 'direct':
                content = payload.get('content', '')
                return await self._handle_control_command(content)
            
            else:
                return f"Interrupt Agent: Cannot interrupt unknown message type '{message_type}'"
                
        except Exception as e:
            logger.error(f"Interrupt agent message processing error: {e}")
            return f"Interrupt Agent error: {str(e)}"
    
    async def execute_command(self, command: Dict[str, Any]) -> str:
        """Execute parsed command"""
        self._increment_command_count()
        
        try:
            action = command.get('action', 'stop')
            content = command.get('content', '')
            parameters = command.get('parameters', {})
            
            if action == 'stop' or action == 'process':
                return await self._handle_stop(content, parameters)
            
            elif action == 'interrupt':
                priority = parameters.get('priority', 'normal')
                return await self._handle_interrupt(content, priority)
            
            elif action == 'pause':
                return await self._handle_pause(content, parameters)
            
            elif action == 'resume':
                return await self._handle_resume(content)
            
            elif action == 'emergency':
                return await self._handle_emergency(content)
            
            elif action == 'reset':
                return await self._handle_reset()
            
            elif action == 'direct':
                return await self._handle_control_command(content)
            
            else:
                return await self._handle_stop(f"{action}: {content}", parameters)
                
        except Exception as e:
            logger.error(f"Interrupt agent command execution error: {e}")
            return f"Interrupt Agent error: {str(e)}"
    
    async def _handle_stop(self, content: str, parameters: Dict[str, Any]) -> str:
        """Handle stop command"""
        self.interrupt_count += 1
        interrupt_type = parameters.get('type', 'soft')
        
        interrupt_record = {
            'type': 'stop',
            'content': content,
            'timestamp': datetime.utcnow().isoformat(),
            'interrupt_number': self.interrupt_count,
            'severity': interrupt_type
        }
        
        self.interrupt_history.append(interrupt_record)
        
        if interrupt_type == 'hard':
            return f"🛑 HARD STOP #{self.interrupt_count}: All operations halted. Reason: {content or 'No reason provided'}"
        elif interrupt_type == 'emergency':
            self.emergency_mode = True
            return f"🚨 EMERGENCY STOP #{self.interrupt_count}: SYSTEM EMERGENCY MODE ACTIVATED. Reason: {content}"
        else:  # soft stop
            return f"⏹️ Soft Stop #{self.interrupt_count}: Operations paused. Reason: {content or 'User requested'}"
    
    async def _handle_interrupt(self, content: str, priority: str) -> str:
        """Handle interrupt with priority"""
        self.interrupt_count += 1
        
        priority_levels = {
            'low': '⚪',
            'normal': '🟡', 
            'high': '🟠',
            'critical': '🔴'
        }
        
        priority_icon = priority_levels.get(priority, '🟡')
        
        interrupt_record = {
            'type': 'interrupt',
            'content': content,
            'priority': priority,
            'timestamp': datetime.utcnow().isoformat(),
            'interrupt_number': self.interrupt_count
        }
        
        self.interrupt_history.append(interrupt_record)
        
        if priority == 'critical':
            self.emergency_mode = True
            return f"{priority_icon} CRITICAL INTERRUPT #{self.interrupt_count}: {content}. Emergency mode activated."
        else:
            return f"{priority_icon} Interrupt #{self.interrupt_count} ({priority.upper()}): {content}"
    
    async def _handle_pause(self, content: str, parameters: Dict[str, Any]) -> str:
        """Handle pause command"""
        duration = parameters.get('duration', 'indefinite')
        
        pause_message = f"⏸️ System Paused"
        if content:
            pause_message += f": {content}"
        if duration != 'indefinite':
            pause_message += f" (Duration: {duration})"
        
        return pause_message
    
    async def _handle_resume(self, content: str) -> str:
        """Handle resume command"""
        self.emergency_mode = False
        resume_message = "▶️ System Resumed"
        if content:
            resume_message += f": {content}"
        return resume_message
    
    async def _handle_emergency(self, content: str) -> str:
        """Handle emergency situation"""
        self.emergency_mode = True
        self.interrupt_count += 1
        
        emergency_record = {
            'type': 'emergency',
            'content': content,
            'timestamp': datetime.utcnow().isoformat(),
            'interrupt_number': self.interrupt_count
        }
        
        self.interrupt_history.append(emergency_record)
        
        return f"🚨 EMERGENCY ALERT #{self.interrupt_count}: {content}. All non-essential operations suspended."
    
    async def _handle_reset(self) -> str:
        """Handle system reset"""
        old_count = self.interrupt_count
        old_emergency = self.emergency_mode
        
        self.interrupt_count = 0
        self.emergency_mode = False
        self.interrupt_history = []
        
        return f"🔄 System Reset Complete. Cleared {old_count} interrupt(s). Emergency mode was {'ON' if old_emergency else 'OFF'}."
    
    async def _handle_control_command(self, content: str) -> str:
        """Handle direct control command"""
        content_lower = content.lower()
        
        if 'status' in content_lower:
            return await self._get_status()
        elif 'history' in content_lower:
            return await self._get_interrupt_history()
        elif 'clear' in content_lower:
            return await self._handle_reset()
        elif 'emergency' in content_lower:
            return await self._handle_emergency(content)
        else:
            return f"Interrupt Agent: Processing control command - {content}"
    
    async def _get_status(self) -> str:
        """Get current status"""
        status_items = [
            f"Interrupt Count: {self.interrupt_count}",
            f"Emergency Mode: {'ACTIVE' if self.emergency_mode else 'INACTIVE'}",
            f"History Records: {len(self.interrupt_history)}",
            f"Last Activity: {self.get_last_activity()}"
        ]
        
        return f"Interrupt Agent Status:\n" + "\n".join([f"• {item}" for item in status_items])
    
    async def _get_interrupt_history(self) -> str:
        """Get interrupt history"""
        if not self.interrupt_history:
            return "Interrupt Agent: No interrupt history"
        
        recent_history = self.interrupt_history[-5:]  # Last 5 interrupts
        history_lines = []
        
        for record in recent_history:
            timestamp = record['timestamp'][:19]  # Remove microseconds
            history_lines.append(f"#{record['interrupt_number']} ({record['type']}) at {timestamp}: {record['content']}")
        
        return f"Recent Interrupt History:\n" + "\n".join(history_lines)
    
    def get_interrupt_count(self) -> int:
        """Get total number of interrupts performed"""
        return self.interrupt_count
    
    def is_emergency_mode(self) -> bool:
        """Check if in emergency mode"""
        return self.emergency_mode
    
    def get_interrupt_history_count(self) -> int:
        """Get number of interrupt history records"""
        return len(self.interrupt_history)
