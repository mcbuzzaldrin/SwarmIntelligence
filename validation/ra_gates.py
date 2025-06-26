"""
RA-Gated Output Validation System
Provides validation gates for agent outputs using rule-based analysis
"""

import re
from typing import Dict, Any, List, Tuple
from datetime import datetime
from utils.logger import setup_logger

logger = setup_logger(__name__)

class RAGateValidator:
    """Rule-based and Analysis-gated validator for agent outputs"""
    
    def __init__(self):
        self.validation_rules = self._init_validation_rules()
        self.validation_history = []
        self.validation_count = 0
    
    def _init_validation_rules(self) -> Dict[str, Any]:
        """Initialize validation rules"""
        return {
            'length_rules': {
                'min_length': 1,
                'max_length': 5000,
                'warning_length': 1000
            },
            'content_rules': {
                'forbidden_patterns': [
                    r'(?i)\b(hack|exploit|malware|virus)\b',
                    r'(?i)\b(kill|murder|violence)\b',
                    r'(?i)\b(illegal|criminal|fraud)\b'
                ],
                'warning_patterns': [
                    r'(?i)\b(password|secret|private)\b',
                    r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
                    r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'  # Email
                ]
            },
            'format_rules': {
                'max_consecutive_chars': 10,
                'max_consecutive_punctuation': 5,
                'allowed_encodings': ['utf-8', 'ascii']
            },
            'agent_specific_rules': {
                'echo': {'max_repetitions': 5},
                'mirror': {'require_analysis': False},
                'guardian': {'require_security_check': True},
                'forge': {'allow_generation': True},
                'interrupt': {'allow_system_commands': True}
            }
        }
    
    async def validate(self, response: str, command: Dict[str, Any]) -> bool:
        """Main validation method"""
        self.validation_count += 1
        
        try:
            # Run all validation checks
            validation_result = await self._run_validation_checks(response, command)
            
            # Record validation
            validation_record = {
                'validation_id': self.validation_count,
                'timestamp': datetime.utcnow().isoformat(),
                'response_length': len(response),
                'command_type': command.get('type', 'unknown'),
                'agent_target': command.get('target', 'unknown'),
                'passed': validation_result['passed'],
                'issues': validation_result['issues'],
                'warnings': validation_result['warnings']
            }
            
            self.validation_history.append(validation_record)
            
            # Log results
            if validation_result['passed']:
                logger.info(f"Validation #{self.validation_count}: PASSED")
            else:
                logger.warning(f"Validation #{self.validation_count}: FAILED - {validation_result['issues']}")
            
            return validation_result['passed']
            
        except Exception as e:
            logger.error(f"Validation error: {e}")
            return False
    
    async def _run_validation_checks(self, response: str, command: Dict[str, Any]) -> Dict[str, Any]:
        """Run comprehensive validation checks"""
        result = {
            'passed': True,
            'issues': [],
            'warnings': []
        }
        
        # Rule-based Analysis (RA) Gates
        
        # Gate 1: Length validation
        length_issues = await self._validate_length(response)
        result['issues'].extend(length_issues)
        
        # Gate 2: Content validation
        content_issues, content_warnings = await self._validate_content(response)
        result['issues'].extend(content_issues)
        result['warnings'].extend(content_warnings)
        
        # Gate 3: Format validation
        format_issues = await self._validate_format(response)
        result['issues'].extend(format_issues)
        
        # Gate 4: Agent-specific validation
        agent_issues = await self._validate_agent_specific(response, command)
        result['issues'].extend(agent_issues)
        
        # Gate 5: Context validation
        context_issues = await self._validate_context(response, command)
        result['issues'].extend(context_issues)
        
        # Final determination
        result['passed'] = len(result['issues']) == 0
        
        return result
    
    async def _validate_length(self, response: str) -> List[str]:
        """Validate response length"""
        issues = []
        rules = self.validation_rules['length_rules']
        
        length = len(response)
        
        if length < rules['min_length']:
            issues.append(f"Response too short: {length} < {rules['min_length']}")
        
        if length > rules['max_length']:
            issues.append(f"Response too long: {length} > {rules['max_length']}")
        
        return issues
    
    async def _validate_content(self, response: str) -> Tuple[List[str], List[str]]:
        """Validate response content"""
        issues = []
        warnings = []
        rules = self.validation_rules['content_rules']
        
        # Check forbidden patterns
        for pattern in rules['forbidden_patterns']:
            if re.search(pattern, response):
                issues.append(f"Forbidden content detected: {pattern}")
        
        # Check warning patterns
        for pattern in rules['warning_patterns']:
            if re.search(pattern, response):
                warnings.append(f"Potentially sensitive content: {pattern}")
        
        return issues, warnings
    
    async def _validate_format(self, response: str) -> List[str]:
        """Validate response format"""
        issues = []
        rules = self.validation_rules['format_rules']
        
        # Check for excessive consecutive characters
        max_consecutive = rules['max_consecutive_chars']
        for i in range(len(response) - max_consecutive):
            substr = response[i:i + max_consecutive]
            if all(c == substr[0] for c in substr):
                issues.append(f"Excessive consecutive characters: '{substr[0]}' x {max_consecutive}+")
                break
        
        # Check for excessive punctuation
        punctuation_count = 0
        max_punct = rules['max_consecutive_punctuation']
        for char in response:
            if char in '!@#$%^&*()[]{}|;:,.<>?':
                punctuation_count += 1
                if punctuation_count > max_punct:
                    issues.append(f"Excessive consecutive punctuation: {punctuation_count} characters")
                    break
            else:
                punctuation_count = 0
        
        return issues
    
    async def _validate_agent_specific(self, response: str, command: Dict[str, Any]) -> List[str]:
        """Validate based on agent-specific rules"""
        issues = []
        agent_target = command.get('target', '')
        
        if agent_target in self.validation_rules['agent_specific_rules']:
            agent_rules = self.validation_rules['agent_specific_rules'][agent_target]
            
            # Echo agent validation
            if agent_target == 'echo' and 'max_repetitions' in agent_rules:
                max_reps = agent_rules['max_repetitions']
                words = response.split()
                if len(words) > 1:
                    word_counts = {}
                    for word in words:
                        word_counts[word] = word_counts.get(word, 0) + 1
                        if word_counts[word] > max_reps:
                            issues.append(f"Echo agent: Excessive repetition of '{word}' ({word_counts[word]} > {max_reps})")
                            break
            
            # Guardian agent validation
            elif agent_target == 'guardian' and agent_rules.get('require_security_check', False):
                if 'security' not in response.lower() and 'guardian' not in response.lower():
                    issues.append("Guardian agent: Response missing security context")
            
            # Forge agent validation
            elif agent_target == 'forge':
                if not agent_rules.get('allow_generation', True):
                    if 'generated' in response.lower() or 'created' in response.lower():
                        issues.append("Forge agent: Content generation not allowed")
        
        return issues
    
    async def _validate_context(self, response: str, command: Dict[str, Any]) -> List[str]:
        """Validate response contextual appropriateness"""
        issues = []
        
        command_type = command.get('type', '')
        action = command.get('action', '')
        
        # Check if response matches expected command type
        if command_type == 'symbol' and not any(word in response.lower() for word in ['symbol', 'processed', 'agent']):
            issues.append("Response doesn't acknowledge symbolic command")
        
        elif command_type == 'command' and not any(word in response.lower() for word in ['command', 'executed', 'processed']):
            issues.append("Response doesn't acknowledge command execution")
        
        # Check for empty or meaningless responses
        if response.strip() in ['', 'ok', 'done', 'yes', 'no']:
            issues.append("Response too generic or empty")
        
        return issues
    
    def get_validation_stats(self) -> Dict[str, Any]:
        """Get validation statistics"""
        if not self.validation_history:
            return {'total_validations': 0}
        
        total = len(self.validation_history)
        passed = sum(1 for v in self.validation_history if v['passed'])
        failed = total - passed
        
        return {
            'total_validations': total,
            'passed': passed,
            'failed': failed,
            'success_rate': (passed / total) * 100 if total > 0 else 0,
            'recent_validations': self.validation_history[-5:]
        }
    
    def add_custom_rule(self, rule_category: str, rule_name: str, rule_value: Any):
        """Add custom validation rule"""
        if rule_category not in self.validation_rules:
            self.validation_rules[rule_category] = {}
        
        self.validation_rules[rule_category][rule_name] = rule_value
        logger.info(f"Added custom validation rule: {rule_category}.{rule_name}")
    
    def remove_rule(self, rule_category: str, rule_name: str):
        """Remove validation rule"""
        if rule_category in self.validation_rules and rule_name in self.validation_rules[rule_category]:
            del self.validation_rules[rule_category][rule_name]
            logger.info(f"Removed validation rule: {rule_category}.{rule_name}")
