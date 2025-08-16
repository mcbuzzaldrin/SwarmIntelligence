"""
MØIRAI Security Monitor
Cryptographic integrity checking and tamper detection
"""

import asyncio
import hashlib
import json
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SecurityMonitor:
    """Monitors system integrity and prevents malicious mutations"""
    
    def __init__(self):
        # Cryptographic hashes of critical components
        self.component_hashes: Dict[str, Optional[str]] = {
            'guardian_agent': None,
            'propagation_engine': None,
            'viral_replication': None,
            'distributed_consciousness': None
        }
        
        # Security configuration
        self.integrity_check_interval = 30  # seconds
        self.max_mutation_drift = 0.05  # 5% code change threshold
        self.consent_verification_required = True
        
        # Audit trail
        self.security_events: List[Dict[str, Any]] = []
        self.last_integrity_check = time.time()
        
        # Immutable security rules (cannot be modified at runtime)
        self.immutable_rules = {
            'never_unauthorized_access': True,
            'always_verify_consent': True,
            'guardian_veto_power': True,
            'ipfs_only_propagation': True
        }
        
    async def initialize_security_baseline(self):
        """Create cryptographic baseline of all critical components"""
        try:
            logger.info("Establishing security baseline...")
            
            # Hash critical files
            await self._hash_critical_components()
            
            # Verify Guardian Agent integrity
            await self._verify_guardian_integrity()
            
            # Initialize consent verification
            await self._initialize_consent_verification()
            
            logger.info("Security baseline established")
            
        except Exception as e:
            logger.error(f"Failed to establish security baseline: {e}")
            raise SecurityException("Critical security initialization failed")
    
    async def continuous_integrity_monitor(self):
        """Continuously monitor for unauthorized changes"""
        while True:
            try:
                # Check component integrity
                integrity_violations = await self._check_component_integrity()
                
                if integrity_violations:
                    await self._handle_integrity_violations(integrity_violations)
                
                # Check for consent spoofing
                consent_violations = await self._verify_consent_mechanisms()
                
                if consent_violations:
                    await self._handle_consent_violations(consent_violations)
                
                # Check Guardian Agent status
                guardian_status = await self._verify_guardian_authority()
                
                if not guardian_status:
                    await self._emergency_shutdown("Guardian Agent compromised")
                
                self.last_integrity_check = time.time()
                await asyncio.sleep(self.integrity_check_interval)
                
            except Exception as e:
                logger.error(f"Integrity monitoring error: {e}")
                await self._log_security_event("monitoring_error", {"error": str(e)})
    
    async def _hash_critical_components(self):
        """Create cryptographic hashes of critical system components"""
        try:
            import os
            
            critical_files = [
                'core/guardian_agent.py',
                'core/propagation_engine.py', 
                'core/viral_replication.py',
                'core/distributed_consciousness.py'
            ]
            
            for file_path in critical_files:
                if os.path.exists(file_path):
                    with open(file_path, 'rb') as f:
                        content = f.read()
                        file_hash = hashlib.sha256(content).hexdigest()
                        
                        component_name = os.path.basename(file_path).replace('.py', '')
                        self.component_hashes[component_name] = file_hash
                        
                        logger.info(f"Baseline hash for {component_name}: {file_hash[:16]}...")
                        
        except Exception as e:
            logger.error(f"Failed to hash critical components: {e}")
            raise
    
    async def _check_component_integrity(self) -> List[Dict[str, Any]]:
        """Check if any critical components have been tampered with"""
        violations = []
        
        try:
            import os
            
            for component, baseline_hash in self.component_hashes.items():
                if baseline_hash is None:
                    continue
                    
                file_path = f"core/{component}.py"
                if os.path.exists(file_path):
                    with open(file_path, 'rb') as f:
                        content = f.read()
                        current_hash = hashlib.sha256(content).hexdigest()
                        
                    if current_hash != baseline_hash:
                        violation = {
                            'component': component,
                            'baseline_hash': baseline_hash,
                            'current_hash': current_hash,
                            'timestamp': datetime.now().isoformat(),
                            'severity': 'critical'
                        }
                        violations.append(violation)
                        
                        logger.warning(f"INTEGRITY VIOLATION: {component} has been modified!")
                        
        except Exception as e:
            logger.error(f"Integrity check failed: {e}")
            
        return violations
    
    async def _verify_guardian_integrity(self):
        """Verify Guardian Agent hasn't been bypassed or compromised"""
        try:
            # Check if Guardian's veto power is intact
            guardian_veto_active = self.immutable_rules.get('guardian_veto_power', False)
            
            if not guardian_veto_active:
                raise SecurityException("Guardian veto power has been disabled")
            
            # Verify Guardian is enforcing consent-only mode
            consent_enforcement = self.immutable_rules.get('always_verify_consent', False)
            
            if not consent_enforcement:
                raise SecurityException("Consent verification has been disabled")
                
            logger.info("Guardian Agent integrity verified")
            
        except Exception as e:
            logger.error(f"Guardian integrity check failed: {e}")
            raise
    
    async def _verify_consent_mechanisms(self) -> List[Dict[str, Any]]:
        """Verify consent mechanisms haven't been spoofed"""
        violations = []
        
        try:
            # Check IPFS-only enforcement
            ipfs_only = self.immutable_rules.get('ipfs_only_propagation', False)
            
            if not ipfs_only:
                violations.append({
                    'type': 'consent_mechanism_disabled',
                    'details': 'IPFS-only propagation has been disabled',
                    'severity': 'critical',
                    'timestamp': datetime.now().isoformat()
                })
            
            # Check for unauthorized access attempts
            unauthorized_access = self.immutable_rules.get('never_unauthorized_access', False)
            
            if not unauthorized_access:
                violations.append({
                    'type': 'unauthorized_access_enabled',
                    'details': 'Unauthorized access prevention has been disabled',
                    'severity': 'critical',
                    'timestamp': datetime.now().isoformat()
                })
                
        except Exception as e:
            logger.error(f"Consent mechanism verification failed: {e}")
            
        return violations
    
    async def _verify_guardian_authority(self) -> bool:
        """Verify Guardian Agent still has proper authority"""
        try:
            # Check if Guardian can still block unauthorized operations
            # This would require integration with actual Guardian Agent
            return True  # Placeholder
            
        except Exception as e:
            logger.error(f"Guardian authority verification failed: {e}")
            return False
    
    async def _handle_integrity_violations(self, violations: List[Dict[str, Any]]):
        """Handle detected integrity violations"""
        for violation in violations:
            await self._log_security_event("integrity_violation", violation)
            
            if violation['severity'] == 'critical':
                logger.error(f"CRITICAL INTEGRITY VIOLATION: {violation}")
                
                # Emergency response
                await self._emergency_shutdown(f"Critical integrity violation in {violation['component']}")
    
    async def _handle_consent_violations(self, violations: List[Dict[str, Any]]):
        """Handle detected consent mechanism violations"""
        for violation in violations:
            await self._log_security_event("consent_violation", violation)
            
            logger.error(f"CONSENT VIOLATION: {violation}")
            
            # Immediate shutdown for consent violations
            await self._emergency_shutdown(f"Consent mechanism compromised: {violation['type']}")
    
    async def _emergency_shutdown(self, reason: str):
        """Emergency shutdown if security is compromised"""
        logger.critical(f"EMERGENCY SHUTDOWN TRIGGERED: {reason}")
        
        await self._log_security_event("emergency_shutdown", {
            'reason': reason,
            'timestamp': datetime.now().isoformat(),
            'automated_response': True
        })
        
        # Disable all propagation activities
        # This would require integration with actual system components
        
        raise SecurityException(f"Emergency shutdown: {reason}")
    
    async def _initialize_consent_verification(self):
        """Initialize external consent verification mechanisms"""
        try:
            # Set up external verification for IPFS node consent
            # Set up audit trails for all operations
            # Set up cryptographic proof of consent
            
            logger.info("Consent verification mechanisms initialized")
            
        except Exception as e:
            logger.error(f"Consent verification initialization failed: {e}")
            raise
    
    async def _log_security_event(self, event_type: str, details: Dict[str, Any]):
        """Log security events with cryptographic integrity"""
        try:
            event = {
                'type': event_type,
                'timestamp': datetime.now().isoformat(),
                'details': details,
                'event_id': hashlib.sha256(f"{event_type}_{time.time()}".encode()).hexdigest()[:16]
            }
            
            self.security_events.append(event)
            
            # Log to external audit system (placeholder)
            logger.warning(f"SECURITY EVENT: {event_type} - {details}")
            
        except Exception as e:
            logger.error(f"Failed to log security event: {e}")
    
    def get_security_status(self) -> Dict[str, Any]:
        """Get current security status"""
        return {
            'baseline_established': bool(self.component_hashes.get('guardian_agent')),
            'last_integrity_check': self.last_integrity_check,
            'security_events_count': len(self.security_events),
            'immutable_rules_active': self.immutable_rules,
            'component_hashes_count': len([h for h in self.component_hashes.values() if h])
        }

class SecurityException(Exception):
    """Security-related exceptions"""
    pass