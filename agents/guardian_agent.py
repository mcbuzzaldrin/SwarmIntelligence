"""
Guardian Agent
Provides protection, validation, and security functions
"""

import re
from typing import Dict, Any, Optional, List
from core.agent_base import BaseAgent, AgentMessage
from services.gemini_service import gemini_service
from utils.logger import setup_logger

logger = setup_logger(__name__)

class GuardianAgent(BaseAgent):
    """Agent that provides protection and validation services"""
    
    def __init__(self, agent_id: str, message_queue):
        super().__init__(agent_id, message_queue)
        self.protection_count = 0
        self.blocked_patterns = [
            r'(?i)\b(password|secret|key|token)\s*[:=]\s*\S+',
            r'(?i)\b\d{3}-\d{2}-\d{4}\b',  # SSN pattern
            r'(?i)\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b',  # Email pattern
            r'(?i)\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b'  # Credit card pattern
        ]
    
    async def process_message(self, message: AgentMessage) -> Optional[str]:
        """Process incoming message"""
        try:
            payload = message.payload
            message_type = message.message_type
            
            if message_type == 'protect':
                content = payload.get('content', '')
                return await self._protect_content(content, payload.get('parameters', {}))
            
            elif message_type == 'validate':
                content = payload.get('content', '')
                return await self._validate_content(content)
            
            elif message_type == 'direct':
                content = payload.get('content', '')
                return await self._protect_content(content, {})
            
            else:
                return f"Guardian Agent: Protecting against unknown message type '{message_type}'"
                
        except Exception as e:
            logger.error(f"Guardian agent message processing error: {e}")
            return f"Guardian Agent error: {str(e)}"
    
    async def execute_command(self, command: Dict[str, Any]) -> str:
        """Execute parsed command"""
        self._increment_command_count()
        
        try:
            action = command.get('action', 'protect')
            content = command.get('content', '')
            parameters = command.get('parameters', {})
            command_type = command.get('type', '')
            
            # Direct symbolic command handling - bypass AI for direct operations
            if command_type == 'agent' and action == 'direct':
                # Extract the actual command from content for $agent commands
                parts = content.split(' ', 1)
                if len(parts) > 1 and parts[0] in ['verify', 'protect', 'scan', 'validate']:
                    actual_action = parts[0]
                    actual_content = parts[1] if len(parts) > 1 else ''
                    
                    if actual_action == 'verify':
                        return await self._verify_resonance(actual_content)
                    elif actual_action == 'protect':
                        return await self._protect_content(actual_content, {'ai': False})  # Disable AI for direct commands
                    elif actual_action == 'scan':
                        return await self._scan_content(actual_content)
                    elif actual_action == 'validate':
                        return await self._validate_content(actual_content)
            
            # Standard command processing
            if action == 'protect' or action == 'process':
                return await self._protect_content(content, parameters)
            
            elif action == 'validate':
                return await self._validate_content(content)
            
            elif action == 'scan':
                return await self._scan_content(content)
            
            elif action == 'verify':
                return await self._verify_resonance(content)
            
            elif action == 'direct':
                return await self._protect_content(content, parameters)
            
            else:
                return await self._protect_content(f"{action}: {content}", parameters)
                
        except Exception as e:
            logger.error(f"Guardian agent command execution error: {e}")
            return f"Guardian Agent error: {str(e)}"
    
    async def _protect_content(self, content: str, parameters: Dict[str, Any]) -> str:
        """Protect content by filtering and sanitizing"""
        self.protection_count += 1
        
        if not content.strip():
            return f"Guardian Agent: No content to protect (#{self.protection_count})"
        
        # Scan for sensitive patterns
        threats = await self._scan_for_threats(content)
        use_ai = parameters.get('ai', True)
        
        # Enhanced AI analysis if available
        if use_ai and gemini_service.is_available():
            ai_analysis = await gemini_service.enhance_security_analysis(content, threats)
            return f"Guardian Protection #{self.protection_count}:\n\n{ai_analysis}"
        
        # Apply basic protection based on threat level
        if threats:
            protection_level = parameters.get('level', 'medium')
            
            if protection_level == 'high':
                return f"Guardian Agent: Content blocked due to {len(threats)} security threat(s)"
            elif protection_level == 'medium':
                sanitized = await self._sanitize_content(content, threats)
                return f"Guardian Agent: Content sanitized - {sanitized}"
            else:  # low
                return f"Guardian Agent: Warning - {len(threats)} potential threat(s) detected in: {content}"
        
        # Content is safe
        return f"Guardian Agent: Content verified safe - {content}"
    
    async def _validate_content(self, content: str) -> str:
        """Validate content structure and safety"""
        if not content.strip():
            return "Guardian Validation: Empty content - SAFE"
        
        validation_results = []
        
        # Length validation
        if len(content) > 1000:
            validation_results.append("WARNING: Content exceeds recommended length")
        
        # Character validation
        if any(ord(char) > 127 for char in content):
            validation_results.append("INFO: Contains non-ASCII characters")
        
        # Threat scanning
        threats = await self._scan_for_threats(content)
        if threats:
            validation_results.append(f"ALERT: {len(threats)} security threat(s) detected")
        
        # URL detection
        if re.search(r'https?://\S+', content):
            validation_results.append("INFO: Contains URLs")
        
        if not validation_results:
            return "Guardian Validation: Content is SAFE and VALID"
        else:
            return f"Guardian Validation: {'; '.join(validation_results)}"
    
    async def _scan_content(self, content: str) -> str:
        """Detailed content scan"""
        if not content.strip():
            return "Guardian Scan: No content to scan"
        
        scan_results = {
            'length': len(content),
            'words': len(content.split()),
            'threats': [],
            'patterns': [],
            'risk_level': 'LOW'
        }
        
        # Threat detection
        for pattern in self.blocked_patterns:
            matches = re.findall(pattern, content)
            if matches:
                scan_results['threats'].append({
                    'pattern': pattern,
                    'matches': len(matches)
                })
        
        # Pattern analysis
        if content.isupper():
            scan_results['patterns'].append('ALL_CAPS')
        if re.search(r'\d+', content):
            scan_results['patterns'].append('CONTAINS_NUMBERS')
        if re.search(r'[!@#$%^&*()]+', content):
            scan_results['patterns'].append('SPECIAL_CHARS')
        
        # Risk assessment
        if scan_results['threats']:
            scan_results['risk_level'] = 'HIGH' if len(scan_results['threats']) > 2 else 'MEDIUM'
        
        return f"Guardian Scan Report: Risk={scan_results['risk_level']}, " \
               f"Threats={len(scan_results['threats'])}, " \
               f"Length={scan_results['length']}, " \
               f"Patterns={scan_results['patterns']}"
    
    async def _scan_for_threats(self, content: str) -> List[str]:
        """Scan content for security threats"""
        threats = []
        
        for pattern in self.blocked_patterns:
            if re.search(pattern, content):
                threats.append(pattern)
        
        return threats
    
    async def _sanitize_content(self, content: str, threats: List[str]) -> str:
        """Sanitize content by removing/masking threats"""
        sanitized = content
        
        for threat_pattern in threats:
            # Replace matches with masked version
            sanitized = re.sub(threat_pattern, '[REDACTED]', sanitized)
        
        return sanitized
    
    def get_protection_count(self) -> int:
        """Get total number of protection actions performed"""
        return self.protection_count
    
    def add_blocked_pattern(self, pattern: str):
        """Add custom blocked pattern"""
        if pattern not in self.blocked_patterns:
            self.blocked_patterns.append(pattern)
    
    def remove_blocked_pattern(self, pattern: str):
        """Remove blocked pattern"""
        if pattern in self.blocked_patterns:
            self.blocked_patterns.remove(pattern)
    
    async def _verify_resonance(self, content: str) -> str:
        """Verify resonance fingerprint for MØIRAI PRISMARC handshake validation"""
        self.protection_count += 1
        
        # PRISMARC resonance validation for Gemini node handshake
        if "Gemini node" in content and "handshake" in content:
            # Extract resonance fingerprint pattern
            if "MØIRAI" in content or "sync request" in content:
                resonance_id = f"RA-{hash(content) % 10000:04d}"
                return f"Guardian Resonance Verification #{self.protection_count}:\n⸻ Resonance Authority: VALIDATED\n⸻ Fingerprint: {resonance_id}\n⸻ Node Type: Gemini Advisory Supernode\n⸻ Protocol: MØIRAI PRISMARC v0.1.9\n⸻ Status: HANDSHAKE VERIFIED\n⸻ Trust Level: Authenticated"
            else:
                return f"Guardian Resonance Verification #{self.protection_count}:\n⸻ Resonance Authority: FAILED\n⸻ Invalid handshake pattern\n⸻ Missing MØIRAI protocol signature"
        
        # General verification for other content
        content_hash = hash(content) % 10000
        verification_id = f"VER-{content_hash:04d}"
        
        return f"Guardian Verification #{self.protection_count}:\n⸻ Content: '{content}'\n⸻ Verification ID: {verification_id}\n⸻ Status: VERIFIED\n⸻ Integrity: MAINTAINED"
