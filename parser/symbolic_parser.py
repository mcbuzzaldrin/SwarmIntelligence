"""
Symbolic Command Parser
Converts symbolic commands into structured action objects
"""

import re
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

from parser.ast_builder import ASTBuilder
from utils.logger import setup_logger

logger = setup_logger(__name__)

@dataclass
class Token:
    """Token representation"""
    type: str
    value: str
    position: int

class SymbolicParser:
    """Parser for symbolic command language"""
    
    def __init__(self):
        self.ast_builder = ASTBuilder()
        self._init_token_patterns()
    
    def _init_token_patterns(self):
        """Initialize token pattern matching"""
        self.token_patterns = [
            ('SYMBOL', r'@[a-zA-Z_][a-zA-Z0-9_]*'),  # @symbol
            ('COMMAND', r'#[a-zA-Z_][a-zA-Z0-9_]*'), # #command
            ('AGENT', r'\$[a-zA-Z_][a-zA-Z0-9_]*'),  # $agent
            ('STRING', r'"([^"\\]|\\.)*"'),           # "string"
            ('NUMBER', r'\d+(\.\d+)?'),               # 123 or 123.45
            ('IDENTIFIER', r'[a-zA-Z_][a-zA-Z0-9_]*'), # identifier
            ('OPERATOR', r'[+\-*/=<>!&|]+'),          # operators
            ('DELIMITER', r'[,;(){}[\]]'),            # delimiters
            ('WHITESPACE', r'\s+'),                   # whitespace
            ('UNKNOWN', r'.'),                        # anything else
        ]
        
        # Compile patterns for efficiency
        self.compiled_patterns = [
            (name, re.compile(pattern)) for name, pattern in self.token_patterns
        ]
    
    def tokenize(self, command: str) -> List[Token]:
        """Tokenize symbolic command string"""
        tokens = []
        position = 0
        
        while position < len(command):
            matched = False
            
            for token_type, pattern in self.compiled_patterns:
                match = pattern.match(command, position)
                if match:
                    value = match.group(0)
                    
                    # Skip whitespace tokens
                    if token_type != 'WHITESPACE':
                        tokens.append(Token(token_type, value, position))
                    
                    position = match.end()
                    matched = True
                    break
            
            if not matched:
                # This shouldn't happen with our UNKNOWN pattern
                position += 1
        
        return tokens
    
    def parse(self, command: str) -> Dict[str, Any]:
        """Parse symbolic command into structured format"""
        try:
            logger.info(f"Parsing command: {command}")
            
            # Tokenize the command
            tokens = self.tokenize(command)
            
            # Build AST
            ast = self.ast_builder.build(tokens)
            
            # Convert AST to structured command
            structured_command = self._ast_to_command(ast)
            
            logger.info(f"Parsed command: {structured_command}")
            return structured_command
            
        except Exception as e:
            logger.error(f"Parse error: {e}")
            # Return a basic structure for unparseable commands
            return {
                'type': 'unknown',
                'action': 'echo',
                'target': 'echo',
                'content': command,
                'parameters': {},
                'raw_command': command
            }
    
    def _ast_to_command(self, ast: Dict[str, Any]) -> Dict[str, Any]:
        """Convert AST to structured command format"""
        # Extract command components from AST
        command_type = ast.get('type', 'unknown')
        action = ast.get('action', 'process')
        target = ast.get('target', 'echo')
        content = ast.get('content', '')
        parameters = ast.get('parameters', {})
        
        # Apply symbolic interpretation rules
        if command_type == 'symbol':
            # @symbol commands are routed to specific agents
            symbol_name = ast.get('symbol', '').lower()
            if symbol_name in ['echo', 'mirror', 'guard', 'forge', 'interrupt']:
                target = symbol_name
                action = 'process'
        
        elif command_type == 'command':
            # #command directives
            cmd_name = ast.get('command', '').lower()
            if cmd_name == 'echo':
                action = 'echo'
                target = 'echo'
            elif cmd_name == 'reflect':
                action = 'reflect'
                target = 'mirror'
            elif cmd_name == 'protect':
                action = 'protect'
                target = 'guardian'
            elif cmd_name == 'create':
                action = 'create'
                target = 'forge'
            elif cmd_name == 'stop':
                action = 'stop'
                target = 'interrupt'
        
        elif command_type == 'agent':
            # $agent direct addressing
            agent_name = ast.get('agent', '').lower()
            target = agent_name
            action = 'direct'
        
        return {
            'type': command_type,
            'action': action,
            'target': target,
            'content': content,
            'parameters': parameters,
            'raw_command': ast.get('raw_command', ''),
            'parsed_at': ast.get('timestamp')
        }
    
    def validate_syntax(self, command: str) -> bool:
        """Validate symbolic command syntax"""
        try:
            tokens = self.tokenize(command)
            
            # Basic syntax validation
            if not tokens:
                return False
            
            # Check for balanced delimiters
            stack = []
            pairs = {'(': ')', '[': ']', '{': '}'}
            
            for token in tokens:
                if token.value in pairs:
                    stack.append(pairs[token.value])
                elif token.value in pairs.values():
                    if not stack or stack.pop() != token.value:
                        return False
            
            return len(stack) == 0
            
        except Exception:
            return False
    
    def get_command_help(self) -> Dict[str, str]:
        """Get help information for symbolic commands"""
        return {
            'symbols': {
                '@echo': 'Route to Echo agent',
                '@mirror': 'Route to Mirror agent', 
                '@guard': 'Route to Guardian agent',
                '@forge': 'Route to Forge agent',
                '@interrupt': 'Route to Interrupt agent'
            },
            'commands': {
                '#echo': 'Echo command',
                '#reflect': 'Mirror/reflection command',
                '#protect': 'Guardian protection command',
                '#create': 'Forge creation command',
                '#stop': 'Interrupt/stop command'
            },
            'agents': {
                '$echo': 'Direct message to Echo agent',
                '$mirror': 'Direct message to Mirror agent',
                '$guardian': 'Direct message to Guardian agent',
                '$forge': 'Direct message to Forge agent',
                '$interrupt': 'Direct message to Interrupt agent'
            }
        }
