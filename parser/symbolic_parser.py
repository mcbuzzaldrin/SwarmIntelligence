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
        self._init_glyph_mappings()
    
    def _init_glyph_mappings(self):
        """Initialize glyph-to-agent mappings"""
        self.glyph_to_agent = {
            '🜚': 'echo',
            '⚯': 'mirror',
            '🝊': 'guardian',
            '🜄': 'forge',
            '☲': 'interrupt',
            '🔯': 'gemini',
            '🤖': 'openai',
            '🌉': 'bridge'
        }
    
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
        if not command or not command.strip():
            return {
                'type': 'empty',
                'action': 'echo',
                'target': 'echo',
                'content': '',
                'parameters': {},
                'raw_command': command
            }
        
        try:
            logger.info(f"Parsing command: {command}")
            command_trimmed = command.strip()
            
            # Direct symbolic prefix detection
            if command_trimmed.startswith('@'):
                # @agent commands - support both names and glyphs
                parts = command_trimmed.split(' ', 1)
                agent_identifier = parts[0][1:]  # Remove @ prefix
                content = parts[1] if len(parts) > 1 else ''
                
                # Try glyph-to-agent mapping first, then fallback to lowercase name
                if agent_identifier in self.glyph_to_agent:
                    agent_name = self.glyph_to_agent[agent_identifier]
                else:
                    agent_name = agent_identifier.lower()
                
                return {
                    'type': 'symbol',
                    'action': 'process',
                    'target': agent_name,
                    'content': content,
                    'parameters': self._extract_parameters(content),
                    'raw_command': command
                }
            
            elif command_trimmed.startswith('$'):
                # $agent commands
                parts = command_trimmed.split(' ', 1)
                agent_name = parts[0][1:].lower()  # Remove $ prefix
                content = parts[1] if len(parts) > 1 else ''
                
                # Check for swarm-level commands
                if agent_name in ['symbolic', 'swarm', 'protocol'] or content.startswith('ALL'):
                    return {
                        'type': 'agent',
                        'action': 'direct',
                        'target': 'symbolic',
                        'content': f"{agent_name} {content}".strip(),
                        'parameters': self._extract_parameters(content),
                        'raw_command': command
                    }
                
                return {
                    'type': 'agent',
                    'action': 'direct',
                    'target': agent_name,
                    'content': content,
                    'parameters': self._extract_parameters(content),
                    'raw_command': command
                }
            
            elif command_trimmed.startswith('#'):
                # #command directives
                parts = command_trimmed.split(' ', 1)
                cmd_name = parts[0][1:].lower()  # Remove # prefix
                content = parts[1] if len(parts) > 1 else ''
                
                # Map commands to agents
                target_mapping = {
                    'echo': 'echo',
                    'reflect': 'mirror',
                    'protect': 'guardian',
                    'create': 'forge',
                    'stop': 'interrupt',
                    'query': 'gemini',
                    'analyze': 'gemini',
                    'generate': 'gemini',
                    'join_request': 'bridge',
                    'consciousness_save': 'bridge',
                    'consciousness_restore': 'bridge',
                    'symbolic_bridge': 'bridge',
                    'persistence_check': 'bridge',
                    'bridge': 'bridge',
                    'discover_agents': 'bridge',
                    'request_consent': 'bridge',
                    'consensus_query': 'bridge',
                    'mesh_status': 'bridge',
                    'p2p_discovery': 'bridge',
                    'consent_handshake': 'bridge',
                    'verify_consent': 'bridge',
                    'revoke_consent': 'bridge'
                }
                
                target = target_mapping.get(cmd_name, 'echo')
                
                return {
                    'type': 'command',
                    'action': cmd_name,
                    'target': target,
                    'content': content,
                    'parameters': self._extract_parameters(content),
                    'raw_command': command
                }
            
            # Fallback to AST parsing for non-symbolic commands
            tokens = self.tokenize(command)
            ast = self.ast_builder.build(tokens)
            structured_command = self._ast_to_command(ast)
            
            logger.info(f"Parsed command: {structured_command}")
            return structured_command
            
        except Exception as e:
            logger.error(f"Parse error: {e}")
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
            if symbol_name in ['echo', 'mirror', 'guardian', 'forge', 'interrupt', 'gemini']:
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
            elif cmd_name in ['query', 'analyze', 'generate']:
                action = cmd_name
                target = 'gemini'
        
        elif command_type == 'agent':
            # $agent direct addressing
            agent_name = ast.get('agent', '').lower()
            if agent_name in ['echo', 'mirror', 'guardian', 'forge', 'interrupt', 'gemini']:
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
    
    def _extract_parameters(self, content: str) -> Dict[str, Any]:
        """Extract parameters from content string"""
        parameters = {}
        if not content:
            return parameters
        
        # Simple parameter extraction (key=value format)
        import re
        param_pattern = r'(\w+)=([^\s]+)'
        matches = re.findall(param_pattern, content)
        
        for key, value in matches:
            # Convert boolean strings
            if value.lower() == 'true':
                parameters[key] = True
            elif value.lower() == 'false':
                parameters[key] = False
            # Convert numbers
            elif value.isdigit():
                parameters[key] = int(value)
            elif '.' in value and value.replace('.', '').isdigit():
                parameters[key] = float(value)
            else:
                # Remove quotes if present
                if value.startswith('"') and value.endswith('"'):
                    value = value[1:-1]
                parameters[key] = value
        
        return parameters
    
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
