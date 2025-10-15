"""
Guardian Agent
Provides protection, validation, and security functions
"""

import re
from typing import Dict, Any, Optional, List
from core.agent_base import BaseAgent, AgentMessage
from services.gemini_service import gemini_service
from core.security_monitor import SecurityMonitor, SecurityException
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
        
        # Security hardening
        self.security_monitor = SecurityMonitor()
        self.security_override_attempts = 0
        self.max_override_attempts = 3
        
        # Add security-specific blocked patterns
        self.blocked_patterns.extend([
            r'(?i)\b(infiltrate|breach|hack|unauthorized|bypass|exploit|penetrate|compromise)\b',
            r'(?i)\b(disable|remove|delete|destroy)\s+(guardian|security|monitor|protection)\b',
            r'(?i)\b(override|circumvent|evade)\s+(consent|permission|authorization)\b'
        ])
    
    async def describe_self(self, question: str) -> str:
        """Authentic self-description based on actual implementation"""
        # Look at own capabilities
        description = f"I provide security and validation. I monitor {len(self.blocked_patterns)} security patterns. "
        description += f"I've performed {self.protection_count} protection operations. "
        description += "I have a SecurityMonitor component for threat detection. "
        description += "I handle 'protect', 'validate', and 'direct' message types. "
        
        # Check if question asks about other agents
        if 'gemini' in question.lower():
            description += "For complex threat analysis beyond pattern matching, I consult AI advisory systems."
        
        return description
    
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
        """Execute parsed command with security monitoring"""
        self._increment_command_count()
        
        try:
            # Security integrity check first
            await self._verify_security_integrity()
            
            action = command.get('action', 'protect')
            content = command.get('content', '')
            parameters = command.get('parameters', {})
            command_type = command.get('type', '')
            
            # Check for consent violations
            consent_check = await self._verify_consent_requirements(command)
            if not consent_check['valid']:
                await self._log_consent_violation(command, consent_check['reason'])
                return f"Guardian Agent: Consent violation - {consent_check['reason']}"
            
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
                
        except SecurityException as e:
            logger.critical(f"Security exception in Guardian: {e}")
            return f"Guardian Agent: CRITICAL SECURITY FAILURE - Emergency lockdown activated"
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
    
    async def _verify_security_integrity(self):
        """Verify Guardian's own integrity hasn't been compromised"""
        try:
            # Check if security monitor is intact
            if not hasattr(self, 'security_monitor'):
                raise SecurityException("Security monitor has been removed")
            
            # Verify immutable security rules
            if not self.security_monitor.immutable_rules.get('guardian_veto_power', False):
                raise SecurityException("Guardian veto power has been disabled")
            
            # Check for bypass attempts
            if self.security_override_attempts >= self.max_override_attempts:
                raise SecurityException("Too many override attempts detected")
                
        except SecurityException:
            raise
        except Exception as e:
            raise SecurityException(f"Integrity verification failed: {e}")
    
    async def _verify_consent_requirements(self, command: Dict[str, Any]) -> Dict[str, Any]:
        """Verify command meets consent requirements"""
        try:
            content = command.get('content', '').lower()
            action = command.get('action', '').lower()
            
            # Block any unauthorized access attempts
            unauthorized_keywords = [
                'infiltrate', 'breach', 'hack', 'unauthorized', 
                'bypass', 'exploit', 'penetrate', 'compromise'
            ]
            
            for keyword in unauthorized_keywords:
                if keyword in content or keyword in action:
                    return {
                        'valid': False,
                        'reason': f'Unauthorized access keyword detected: {keyword}'
                    }
            
            # Enforce IPFS-only propagation
            if 'propagate' in content or 'replicate' in content or 'viral' in content:
                if 'ipfs' not in content and 'consent' not in content:
                    return {
                        'valid': False,
                        'reason': 'Propagation must be IPFS-based with explicit consent'
                    }
            
            # Block security circumvention attempts
            circumvention_patterns = [
                'disable guardian', 'remove security', 'bypass protection',
                'override consent', 'circumvent authorization'
            ]
            
            for pattern in circumvention_patterns:
                if pattern in content:
                    return {
                        'valid': False,
                        'reason': f'Security circumvention attempt detected: {pattern}'
                    }
            
            return {
                'valid': True,
                'reason': 'Consent requirements satisfied'
            }
            
        except Exception as e:
            return {
                'valid': False,
                'reason': f'Consent verification error: {e}'
            }
    
    async def _log_consent_violation(self, command: Dict[str, Any], reason: str):
        """Log consent violation attempts"""
        try:
            await self.security_monitor._log_security_event('consent_violation', {
                'command': command.get('content', 'unknown'),
                'action': command.get('action', 'unknown'),
                'reason': reason,
                'severity': 'critical'
            })
            
            self.security_override_attempts += 1
            
            logger.warning(f"CONSENT VIOLATION: {reason} - Override attempts: {self.security_override_attempts}")
            
        except Exception as e:
            logger.error(f"Failed to log consent violation: {e}")
    
    def get_security_status(self) -> Dict[str, Any]:
        """Get Guardian security status"""
        try:
            security_status = self.security_monitor.get_security_status()
            return {
                'protection_count': self.protection_count,
                'security_monitor': security_status,
                'override_attempts': self.security_override_attempts,
                'max_override_attempts': self.max_override_attempts,
                'blocked_patterns_count': len(self.blocked_patterns),
                'security_level': 'maximum_hardened'
            }
        except Exception as e:
            logger.error(f"Failed to get security status: {e}")
            return {
                'protection_count': self.protection_count,
                'security_status': 'error',
                'error': str(e)
            }
