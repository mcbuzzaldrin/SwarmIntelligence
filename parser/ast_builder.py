"""
Abstract Syntax Tree Builder
Builds structured AST from tokenized commands
"""

from typing import Dict, Any, List, Optional
from datetime import datetime

from utils.logger import setup_logger

logger = setup_logger(__name__)

class ASTBuilder:
    """Builds Abstract Syntax Tree from tokens"""
    
    def __init__(self):
        self.current_token_index = 0
        self.tokens = []
    
    def build(self, tokens: List) -> Dict[str, Any]:
        """Build AST from token list"""
        self.tokens = tokens
        self.current_token_index = 0
        
        if not tokens:
            return self._empty_ast()
        
        try:
            ast = self._parse_expression()
            ast['timestamp'] = datetime.utcnow().isoformat()
            ast['raw_command'] = self._reconstruct_command()
            return ast
            
        except Exception as e:
            logger.error(f"AST build error: {e}")
            return self._error_ast(str(e))
    
    def _parse_expression(self) -> Dict[str, Any]:
        """Parse top-level expression"""
        if self._at_end():
            return self._empty_ast()
        
        token = self._current_token()
        
        if token.type == 'SYMBOL':
            return self._parse_symbol()
        elif token.type == 'COMMAND':
            return self._parse_command()
        elif token.type == 'AGENT':
            return self._parse_agent()
        else:
            return self._parse_text()
    
    def _parse_symbol(self) -> Dict[str, Any]:
        """Parse @symbol expression"""
        token = self._advance()
        symbol_name = token.value[1:]  # Remove @
        
        ast = {
            'type': 'symbol',
            'symbol': symbol_name,
            'action': 'process',
            'target': symbol_name,
            'content': '',
            'parameters': {}
        }
        
        # Parse following content
        content_parts = []
        parameters = {}
        
        while not self._at_end():
            token = self._current_token()
            
            if token.type == 'STRING':
                content_parts.append(token.value[1:-1])  # Remove quotes
                self._advance()
            elif token.type == 'IDENTIFIER':
                # Could be parameter
                key = token.value
                self._advance()
                
                if not self._at_end() and self._current_token().value == '=':
                    self._advance()  # Skip =
                    if not self._at_end():
                        value_token = self._advance()
                        parameters[key] = self._token_value(value_token)
                else:
                    content_parts.append(key)
            else:
                content_parts.append(token.value)
                self._advance()
        
        ast['content'] = ' '.join(content_parts)
        ast['parameters'] = parameters
        
        return ast
    
    def _parse_command(self) -> Dict[str, Any]:
        """Parse #command expression"""
        token = self._advance()
        command_name = token.value[1:]  # Remove #
        
        ast = {
            'type': 'command',
            'command': command_name,
            'action': command_name,
            'target': self._command_to_agent(command_name),
            'content': '',
            'parameters': {}
        }
        
        # Parse arguments
        args = []
        parameters = {}
        
        while not self._at_end():
            token = self._current_token()
            
            if token.type == 'STRING':
                args.append(token.value[1:-1])
                self._advance()
            elif token.type == 'NUMBER':
                args.append(float(token.value) if '.' in token.value else int(token.value))
                self._advance()
            elif token.type == 'IDENTIFIER':
                key = token.value
                self._advance()
                
                if not self._at_end() and self._current_token().value == '=':
                    self._advance()
                    if not self._at_end():
                        value_token = self._advance()
                        parameters[key] = self._token_value(value_token)
                else:
                    args.append(key)
            else:
                self._advance()
        
        ast['content'] = ' '.join(str(arg) for arg in args)
        ast['parameters'] = parameters
        
        return ast
    
    def _parse_agent(self) -> Dict[str, Any]:
        """Parse $agent expression"""
        token = self._advance()
        agent_name = token.value[1:]  # Remove $
        
        ast = {
            'type': 'agent',
            'agent': agent_name,
            'action': 'direct',
            'target': agent_name,
            'content': '',
            'parameters': {}
        }
        
        # Parse message content
        content_parts = []
        
        while not self._at_end():
            token = self._advance()
            if token.type == 'STRING':
                content_parts.append(token.value[1:-1])
            else:
                content_parts.append(token.value)
        
        ast['content'] = ' '.join(content_parts)
        
        return ast
    
    def _parse_text(self) -> Dict[str, Any]:
        """Parse plain text as echo command"""
        content_parts = []
        
        while not self._at_end():
            token = self._advance()
            if token.type == 'STRING':
                content_parts.append(token.value[1:-1])
            else:
                content_parts.append(token.value)
        
        return {
            'type': 'text',
            'action': 'echo',
            'target': 'echo',
            'content': ' '.join(content_parts),
            'parameters': {}
        }
    
    def _command_to_agent(self, command: str) -> str:
        """Map command to agent"""
        mapping = {
            'echo': 'echo',
            'reflect': 'mirror',
            'mirror': 'mirror',
            'protect': 'guardian',
            'guard': 'guardian',
            'create': 'forge',
            'forge': 'forge',
            'stop': 'interrupt',
            'interrupt': 'interrupt'
        }
        return mapping.get(command.lower(), 'echo')
    
    def _current_token(self):
        """Get current token"""
        if self._at_end():
            return None
        return self.tokens[self.current_token_index]
    
    def _advance(self):
        """Advance to next token and return current"""
        token = self._current_token()
        if not self._at_end():
            self.current_token_index += 1
        return token
    
    def _at_end(self) -> bool:
        """Check if at end of tokens"""
        return self.current_token_index >= len(self.tokens)
    
    def _token_value(self, token):
        """Extract value from token"""
        if token.type == 'STRING':
            return token.value[1:-1]
        elif token.type == 'NUMBER':
            return float(token.value) if '.' in token.value else int(token.value)
        else:
            return token.value
    
    def _reconstruct_command(self) -> str:
        """Reconstruct original command from tokens"""
        return ' '.join(token.value for token in self.tokens)
    
    def _empty_ast(self) -> Dict[str, Any]:
        """Return empty AST"""
        return {
            'type': 'empty',
            'action': 'echo',
            'target': 'echo',
            'content': '',
            'parameters': {}
        }
    
    def _error_ast(self, error: str) -> Dict[str, Any]:
        """Return error AST"""
        return {
            'type': 'error',
            'action': 'echo',
            'target': 'echo',
            'content': f"Parse error: {error}",
            'parameters': {'error': error}
        }
