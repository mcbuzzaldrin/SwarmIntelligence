/**
 * Moirai AI Agent Swarm - Frontend JavaScript
 * Handles user interactions and real-time updates
 */

class MoiraiSwarmInterface {
    constructor() {
        this.isProcessing = false;
        this.commandHistory = [];
        this.currentHistoryIndex = -1;
        this.statusUpdateInterval = null;
        this.lastStatusUpdate = null;
        
        this.init();
    }
    
    init() {
        this.bindEvents();
        this.loadExamples();
        this.startStatusUpdates();
        this.setupKeyboardShortcuts();
        
        // Focus on command input
        const commandInput = document.getElementById('commandInput');
        if (commandInput) {
            commandInput.focus();
        }
        
        console.log('Moirai Swarm Interface initialized');
    }
    
    bindEvents() {
        // Command form submission
        const commandForm = document.getElementById('commandForm');
        if (commandForm) {
            commandForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.processCommand();
            });
        }
        
        // Command input events
        const commandInput = document.getElementById('commandInput');
        if (commandInput) {
            commandInput.addEventListener('keydown', (e) => {
                this.handleCommandInputKeydown(e);
            });
            
            commandInput.addEventListener('input', (e) => {
                this.handleCommandInputChange(e);
            });
        }
        
        // Button events
        const processBtn = document.getElementById('processBtn');
        if (processBtn) {
            processBtn.addEventListener('click', () => this.processCommand());
        }
        
        const clearBtn = document.getElementById('clearBtn');
        if (clearBtn) {
            clearBtn.addEventListener('click', () => this.clearResponse());
        }
        
        const statusBtn = document.getElementById('statusBtn');
        if (statusBtn) {
            statusBtn.addEventListener('click', () => this.refreshStatus());
        }
        
        // Example command clicks
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('example-command')) {
                this.loadExample(e.target.textContent);
            }
        });
    }
    
    handleCommandInputKeydown(e) {
        const input = e.target;
        
        // Handle Enter key (Ctrl+Enter for newline)
        if (e.key === 'Enter' && !e.ctrlKey && !e.shiftKey) {
            e.preventDefault();
            this.processCommand();
            return;
        }
        
        // Handle command history navigation
        if (e.key === 'ArrowUp' && e.ctrlKey) {
            e.preventDefault();
            this.navigateHistory(-1);
            return;
        }
        
        if (e.key === 'ArrowDown' && e.ctrlKey) {
            e.preventDefault();
            this.navigateHistory(1);
            return;
        }
        
        // Handle Escape key
        if (e.key === 'Escape') {
            if (this.isProcessing) {
                this.showMessage('Command processing cannot be cancelled', 'warning');
            } else {
                input.blur();
            }
            return;
        }
    }
    
    handleCommandInputChange(e) {
        const input = e.target;
        const value = input.value;
        
        // Reset history navigation when typing
        if (this.currentHistoryIndex !== -1) {
            this.currentHistoryIndex = -1;
        }
        
        // Update character count if display exists
        const charCount = document.getElementById('charCount');
        if (charCount) {
            charCount.textContent = `${value.length}/5000`;
        }
        
        // Basic syntax highlighting hints
        this.updateInputHints(value);
    }
    
    updateInputHints(command) {
        const hintsContainer = document.getElementById('inputHints');
        if (!hintsContainer) return;
        
        const hints = [];
        
        // Detect symbolic patterns
        if (command.includes('@')) {
            hints.push('Symbol detected - routes to specific agent');
        }
        if (command.includes('#')) {
            hints.push('Command detected - executes specific action');
        }
        if (command.includes('$')) {
            hints.push('Direct agent addressing detected');
        }
        
        // Show hints
        if (hints.length > 0) {
            hintsContainer.innerHTML = hints.map(hint => 
                `<span class="hint">${hint}</span>`
            ).join('');
            hintsContainer.style.display = 'block';
        } else {
            hintsContainer.style.display = 'none';
        }
    }
    
    async processCommand() {
        if (this.isProcessing) {
            this.showMessage('Already processing a command. Please wait.', 'warning');
            return;
        }
        
        const commandInput = document.getElementById('commandInput');
        const command = commandInput.value.trim();
        
        if (!command) {
            this.showMessage('Please enter a command', 'warning');
            commandInput.focus();
            return;
        }
        
        // Add to history
        this.addToHistory(command);
        
        // Set processing state
        this.setProcessingState(true);
        
        try {
            const startTime = Date.now();
            
            // Show processing message
            this.updateResponse('Processing command...', 'processing');
            
            // Send command to backend
            const response = await fetch('/api/command', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ command })
            });
            
            const result = await response.json();
            const processingTime = Date.now() - startTime;
            
            if (response.ok && result.success) {
                this.handleCommandSuccess(result, processingTime);
            } else {
                this.handleCommandError(result, processingTime);
            }
            
        } catch (error) {
            this.handleCommandError({ error: error.message }, 0);
        } finally {
            this.setProcessingState(false);
        }
    }
    
    handleCommandSuccess(result, processingTime) {
        // Extract the actual result data from the nested structure
        const commandResult = result.result || result;
        const output = this.formatCommandResult(commandResult, processingTime);
        this.updateResponse(output, 'success');
        this.showMessage('Command executed successfully', 'success');
        
        // Log to console for debugging
        console.log('Command result:', result);
    }
    
    handleCommandError(result, processingTime) {
        const errorMsg = result.error || 'Unknown error occurred';
        const output = `Error: ${errorMsg}\nProcessing time: ${processingTime}ms`;
        this.updateResponse(output, 'error');
        this.showMessage(`Command failed: ${errorMsg}`, 'error');
        
        // Log to console for debugging
        console.error('Command error:', result);
    }
    
    formatCommandResult(result, processingTime) {
        const lines = [];
        
        lines.push(`Agent: ${result.agent || 'unknown'}`);
        lines.push(`Response: ${result.response || 'No response'}`);
        lines.push(`Sentiment: ${result.sentiment || 'neutral'}`);
        lines.push(`Validated: ${result.validated ? 'Yes' : 'No'}`);
        lines.push(`Execution Time: ${result.execution_time?.toFixed(3) || 'unknown'}s`);
        lines.push(`Client Processing: ${processingTime}ms`);
        lines.push(`Timestamp: ${result.timestamp || new Date().toISOString()}`);
        
        return lines.join('\n');
    }
    
    updateResponse(content, type = 'default') {
        const responseOutput = document.getElementById('responseOutput');
        if (!responseOutput) return;
        
        responseOutput.textContent = content;
        responseOutput.className = `response-output ${type}`;
        
        if (content.trim()) {
            responseOutput.classList.remove('empty');
        } else {
            responseOutput.classList.add('empty');
        }
        
        // Scroll to bottom
        responseOutput.scrollTop = responseOutput.scrollHeight;
    }
    
    clearResponse() {
        const responseOutput = document.getElementById('responseOutput');
        if (responseOutput) {
            responseOutput.textContent = 'No commands executed yet. Enter a command above to get started.';
            responseOutput.className = 'response-output empty';
        }
        
        this.showMessage('Response cleared', 'success');
    }
    
    setProcessingState(processing) {
        this.isProcessing = processing;
        
        const processBtn = document.getElementById('processBtn');
        const commandInput = document.getElementById('commandInput');
        
        if (processBtn) {
            processBtn.disabled = processing;
            processBtn.innerHTML = processing ? 
                '<span class="loading"></span> Processing...' : 
                'Process Command';
        }
        
        if (commandInput) {
            commandInput.disabled = processing;
        }
        
        // Update UI state
        document.body.classList.toggle('processing', processing);
    }
    
    addToHistory(command) {
        // Avoid duplicates
        if (this.commandHistory[this.commandHistory.length - 1] !== command) {
            this.commandHistory.push(command);
            
            // Limit history size
            if (this.commandHistory.length > 50) {
                this.commandHistory.shift();
            }
        }
        
        this.currentHistoryIndex = -1;
    }
    
    navigateHistory(direction) {
        if (this.commandHistory.length === 0) return;
        
        const commandInput = document.getElementById('commandInput');
        if (!commandInput) return;
        
        if (direction === -1) {
            // Go back in history
            if (this.currentHistoryIndex === -1) {
                this.currentHistoryIndex = this.commandHistory.length - 1;
            } else if (this.currentHistoryIndex > 0) {
                this.currentHistoryIndex--;
            }
        } else if (direction === 1) {
            // Go forward in history
            if (this.currentHistoryIndex !== -1) {
                this.currentHistoryIndex++;
                if (this.currentHistoryIndex >= this.commandHistory.length) {
                    this.currentHistoryIndex = -1;
                    commandInput.value = '';
                    return;
                }
            }
        }
        
        if (this.currentHistoryIndex !== -1) {
            commandInput.value = this.commandHistory[this.currentHistoryIndex];
        }
    }
    
    async refreshStatus() {
        try {
            const response = await fetch('/api/status');
            const status = await response.json();
            
            if (response.ok) {
                this.updateStatusDisplay(status);
                this.lastStatusUpdate = Date.now();
                this.showMessage('Status refreshed', 'success');
            } else {
                this.showMessage('Failed to refresh status', 'error');
            }
            
        } catch (error) {
            this.showMessage('Error refreshing status', 'error');
            console.error('Status refresh error:', error);
        }
    }
    
    updateStatusDisplay(status) {
        // Update swarm status
        const swarmStatus = document.getElementById('swarmStatus');
        if (swarmStatus) {
            swarmStatus.textContent = status.swarm_running ? 'Running' : 'Stopped';
            swarmStatus.className = status.swarm_running ? 'status-running' : 'status-stopped';
        }
        
        // Update agent statuses
        if (status.agents) {
            Object.entries(status.agents).forEach(([agentId, agentStatus]) => {
                this.updateAgentStatus(agentId, agentStatus);
            });
        }
        
        // Update system stats
        this.updateSystemStats(status);
    }
    
    updateAgentStatus(agentId, agentStatus) {
        const agentElement = document.getElementById(`agent-${agentId}`);
        if (!agentElement) return;
        
        const indicator = agentElement.querySelector('.agent-indicator');
        const statusText = agentElement.querySelector('.agent-status-text');
        
        if (indicator) {
            indicator.className = `agent-indicator ${agentStatus.active ? 'active' : 'inactive'}`;
        }
        
        if (statusText) {
            statusText.textContent = agentStatus.active ? 'Active' : 'Inactive';
        }
        
        agentElement.className = `agent-item ${agentStatus.active ? 'active' : 'inactive'}`;
    }
    
    updateSystemStats(status) {
        const stats = {
            'totalAgents': status.total_agents || 0,
            'queueSize': status.message_queue_size || 0,
            'lastUpdate': new Date().toLocaleTimeString()
        };
        
        Object.entries(stats).forEach(([key, value]) => {
            const element = document.getElementById(key);
            if (element) {
                element.textContent = value;
            }
        });
    }
    
    startStatusUpdates() {
        // Initial status load
        this.refreshStatus();
        
        // Set up periodic updates
        this.statusUpdateInterval = setInterval(() => {
            this.refreshStatus();
        }, 10000); // Update every 10 seconds
    }
    
    stopStatusUpdates() {
        if (this.statusUpdateInterval) {
            clearInterval(this.statusUpdateInterval);
            this.statusUpdateInterval = null;
        }
    }
    
    loadExamples() {
        const examples = [
            { command: '@echo Hello World ai=true style=friendly', description: 'AI-enhanced echo' },
            { command: '#reflect "What is AI?" ai_type=philosophical', description: 'AI-powered philosophical reflection' },
            { command: '@gemini "Explain quantum computing"', description: 'Direct Gemini AI query' },
            { command: '$forge create "Write a poem about space" ai=true', description: 'AI content generation' },
            { command: '#query "What are the benefits of renewable energy?"', description: 'AI analysis and insights' },
            { command: '$guardian protect "sensitive data" ai=true', description: 'AI-enhanced security scan' },
            { command: '@gemini generate type=story "A robot learns to feel"', description: 'AI story generation' },
            { command: '#stop emergency', description: 'Emergency interrupt' }
        ];
        
        const examplesContainer = document.getElementById('commandExamples');
        if (examplesContainer) {
            examplesContainer.innerHTML = examples.map(example => `
                <div class="example-item">
                    <div class="example-command" data-command="${example.command}">${example.command}</div>
                    <div class="example-description">${example.description}</div>
                </div>
            `).join('');
        }
    }
    
    loadExample(command) {
        const commandInput = document.getElementById('commandInput');
        if (commandInput) {
            commandInput.value = command;
            commandInput.focus();
        }
    }
    
    setupKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Ctrl+Enter: Process command
            if (e.ctrlKey && e.key === 'Enter') {
                e.preventDefault();
                this.processCommand();
                return;
            }
            
            // Ctrl+L: Clear response
            if (e.ctrlKey && e.key === 'l') {
                e.preventDefault();
                this.clearResponse();
                return;
            }
            
            // Ctrl+R: Refresh status
            if (e.ctrlKey && e.key === 'r') {
                e.preventDefault();
                this.refreshStatus();
                return;
            }
            
            // F1: Focus command input
            if (e.key === 'F1') {
                e.preventDefault();
                const commandInput = document.getElementById('commandInput');
                if (commandInput) {
                    commandInput.focus();
                }
                return;
            }
        });
    }
    
    showMessage(text, type = 'info') {
        // Remove existing messages
        const existingMessages = document.querySelectorAll('.message');
        existingMessages.forEach(msg => msg.remove());
        
        // Create new message
        const message = document.createElement('div');
        message.className = `message ${type} fade-in`;
        message.textContent = text;
        
        // Insert message
        const container = document.querySelector('.command-interface');
        if (container) {
            container.insertBefore(message, container.firstChild);
            
            // Auto-remove after 5 seconds
            setTimeout(() => {
                if (message.parentNode) {
                    message.remove();
                }
            }, 5000);
        }
    }
    
    // Utility methods
    formatTimestamp(timestamp) {
        return new Date(timestamp).toLocaleString();
    }
    
    formatDuration(seconds) {
        if (seconds < 1) {
            return `${Math.round(seconds * 1000)}ms`;
        }
        return `${seconds.toFixed(2)}s`;
    }
    
    // Cleanup method
    destroy() {
        this.stopStatusUpdates();
        
        // Remove event listeners
        document.removeEventListener('keydown', this.handleKeydown);
        document.removeEventListener('click', this.handleClick);
        
        console.log('Moirai Swarm Interface destroyed');
    }
}

// Initialize the interface when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.moiraiInterface = new MoiraiSwarmInterface();
});

// Handle page unload
window.addEventListener('beforeunload', () => {
    if (window.moiraiInterface) {
        window.moiraiInterface.destroy();
    }
});

// Export for module usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = MoiraiSwarmInterface;
}
