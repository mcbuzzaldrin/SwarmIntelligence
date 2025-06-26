# Moirai AI Agent Swarm System

## Overview

Moirai is an AI Agent Swarm System that processes symbolic commands through specialized agents working in parallel. The system features a Flask web interface for command input, a symbolic parser for command interpretation, and multiple agent types that communicate through an async message queue system.

The system uses a symbolic command language with prefixes (@, #, $) to direct commands to specific agents or functions, providing a flexible and extensible architecture for AI agent coordination.

## System Architecture

### Frontend Architecture
- **Web Interface**: Flask-based web application serving HTML templates
- **Static Assets**: CSS for styling and JavaScript for real-time interactions
- **Command Interface**: Text-based input with symbolic command support
- **Real-time Updates**: JavaScript-based status monitoring and response handling

### Backend Architecture
- **Flask Application**: Main web server handling HTTP requests and API endpoints
- **Agent Swarm Core**: Central coordination system managing multiple specialized agents
- **Async Message Queue**: Inter-agent communication system using asyncio
- **Symbolic Parser**: Command language parser with tokenization and AST building
- **Validation System**: RA-gated output validation for agent responses

### Agent Architecture
- **Base Agent Class**: Abstract base providing common functionality for all agents
- **Specialized Agents**: Five distinct agent types with specific capabilities:
  - Echo Agent: Repeats and formats input
  - Mirror Agent: Reflects and analyzes content
  - Guardian Agent: Provides security and validation
  - Forge Agent: Creates and generates new content
  - Interrupt Agent: Handles control flow and interruptions

## Key Components

### Core Components
1. **Agent Swarm (`core/swarm.py`)**: Main orchestrator managing agent lifecycle and command routing
2. **Message Queue (`core/message_queue.py`)**: Async communication system with queue management
3. **Base Agent (`core/agent_base.py`)**: Foundation class for all agent implementations
4. **Symbolic Parser (`parser/symbolic_parser.py`)**: Command language processor with tokenization
5. **AST Builder (`parser/ast_builder.py`)**: Builds structured representations from tokens

### Validation and Analysis
1. **RA Gates Validator (`validation/ra_gates.py`)**: Rule-based output validation system
2. **Sentiment Analyzer (`analysis/sentiment.py`)**: Basic sentiment analysis for responses
3. **Logger Utility (`utils/logger.py`)**: Centralized logging with configurable levels

### Configuration
1. **Settings (`config/settings.py`)**: Application-wide configuration management
2. **Environment Variables**: Support for environment-based configuration

## Data Flow

1. **Command Input**: User enters symbolic command through web interface
2. **Tokenization**: Parser breaks command into structured tokens
3. **AST Building**: Tokens are converted into Abstract Syntax Tree
4. **Agent Routing**: Swarm determines appropriate agent based on command structure
5. **Message Queue**: Commands are sent to target agents via async message system
6. **Agent Processing**: Specialized agents process commands based on their capabilities
7. **Validation**: Responses pass through RA-gated validation system
8. **Sentiment Analysis**: Optional sentiment analysis of responses
9. **Response Return**: Validated responses are returned to web interface

### Command Structure
- **@symbol**: Direct agent targeting (e.g., @echo, @mirror)
- **#command**: Functional commands (e.g., #reflect, #protect)
- **$agent**: Agent-specific operations (e.g., $guardian, $forge)

## External Dependencies

### Python Dependencies
- **Flask 3.1.1**: Web framework for HTTP server and API endpoints
- **asyncio**: Built-in Python async support for concurrent agent operations
- **Standard Libraries**: re, json, datetime, typing, dataclasses, collections

### No Database Dependencies
- System operates entirely in-memory with no persistent storage requirements
- All state is maintained in Python data structures during runtime

### No External APIs
- System is self-contained with no external service dependencies
- All processing occurs within the application boundaries

## Deployment Strategy

### Replit Configuration
- **Python 3.11**: Configured in `.replit` file with stable Nix channel
- **Flask Server**: Runs on port 5000 with host binding to 0.0.0.0
- **Async Entry Point**: `main.py` handles async initialization and Flask app creation

### Production Considerations
- **Environment Variables**: Support for LOG_LEVEL, DEBUG, SECRET_KEY configuration
- **Error Handling**: Comprehensive exception handling with logging
- **Resource Management**: Queue size limits and timeout controls
- **Security**: Input validation and content filtering through Guardian agent

### Scalability
- **Async Architecture**: Non-blocking agent operations support concurrent processing
- **Message Queue**: Decoupled communication allows for agent scaling
- **Modular Design**: Easy addition of new agent types and capabilities

## Changelog
- June 26, 2025: Initial setup and development
- June 26, 2025: Successfully deployed fully functional AI Agent Swarm system
  - All 5 specialized agents (Echo, Mirror, Guardian, Forge, Interrupt) operational
  - Symbolic command parser working with @, #, $ prefixes
  - RA-gated validation system active
  - Sentiment analysis functioning
  - Real-time web interface with status monitoring
  - Command processing verified with sub-second response times
- June 26, 2025: Enhanced system with Google Gemini AI integration
  - Added 6th agent: Gemini Agent for direct AI interaction
  - Enhanced Echo Agent with AI-powered smart responses
  - Enhanced Mirror Agent with AI-powered philosophical reflections
  - Enhanced Guardian Agent with AI-powered security analysis
  - Enhanced Forge Agent with AI-powered content generation
  - Fixed symbolic command routing system - all prefixes (@, $, #) now correctly route to intended agents
  - Verified AI functionality with test commands showing 13-17 second response times for AI processing
  - System now supports both basic agent operations and AI-enhanced processing
- June 26, 2025: Corrected symbolic dispatch system to bypass natural language processing
  - Fixed Guardian Agent to handle direct symbolic commands ($guardian verify) with 0.001s response
  - Symbolic commands now execute intended agent methods directly instead of AI escalation
  - Verified routing: @echo (0.0002s), $guardian verify (0.001s), #reflect (0.379s to Mirror)
  - Direct symbolic operations bypass AI processing for immediate response times
  - Natural language processing still available for AI-enhanced commands when explicitly requested
- June 26, 2025: Implemented MØIRAI Symbolic Protocol Layer for swarm-level operations
  - Added SymbolicProtocol handler for swarm management commands
  - Successfully completed MØIRAI.v0.1 protocol initialization sequence
  - All swarm-level commands operational: sync, bind, launch, status
  - RA-gated handshake verification confirmed for all 6 agents
  - System now supports both agent-level symbolic commands and swarm-level protocol operations

## User Preferences

Preferred communication style: Simple, everyday language.