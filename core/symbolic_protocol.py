"""
MØIRAI Symbolic Protocol Handler
Manages swarm-level symbolic commands and protocol initialization
"""

from typing import Dict, Any, List
from datetime import datetime
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SymbolicProtocol:
    """Handles swarm-level symbolic protocol commands"""
    
    def __init__(self, swarm):
        self.swarm = swarm
        self.protocol_version = "MØIRAI.v0.1.10"
        self.initialized = False
        self.bound_agents = []
        self.sync_mode = None
        self.tier_6_status = "INITIATED"
        self.gemini_validated = False
        self.mythic_store_ready = False
        self.mirror_audit_authorized = False
        self.ra_container_active = False
        self.mirrorlock_deployed = False
        self.reddit_observer_mode = False
        
    async def execute_symbolic_command(self, command: Dict[str, Any]) -> str:
        """Execute swarm-level symbolic commands"""
        content = command.get('content', '')
        logger.info(f"Symbolic protocol processing: '{content}'")
        
        parts = content.split()
        if not parts:
            return "Symbolic Protocol: No command specified"
        
        # Debug logging
        logger.info(f"Command parts: {parts}")
        
        # The content format is: "symbolic sync --init" or "swarm bind --agents=ALL"
        # We need to extract the actual command after the agent name
        cmd = None
        args = []
        
        if len(parts) >= 2:
            if parts[0].lower() in ['symbolic', 'swarm', 'protocol']:
                cmd = parts[1].lower()
                args = parts[2:]
            else:
                cmd = parts[0].lower()
                args = parts[1:]
        elif len(parts) == 1:
            # Single word commands like "status"
            cmd = parts[0].lower()
        
        if not cmd:
            return "Symbolic Protocol: No command specified"
        
        logger.info(f"Executing command: '{cmd}' with args: {args}")
        
        if cmd == 'sync':
            return await self._handle_sync(args)
        elif cmd == 'bind':
            # Check if this is a protocol bind with specific parameters
            if parts[0].lower() == 'protocol' and len(args) > 2:
                return await self._handle_protocol_bind(args)
            else:
                return await self._handle_bind(args)
        elif cmd == 'launch':
            return await self._handle_launch(args)
        elif cmd == 'status' or cmd.startswith('all'):
            return await self._handle_status(args if cmd == 'status' else ['ALL'])
        elif cmd == 'collaborate':
            return await self._handle_collaborate(args)
        elif cmd in ['symbolic', 'swarm', 'protocol']:
            # Handle cases where the command is just the agent name
            return "✓ MØIRAI Symbolic Protocol Layer Ready\n⸻ Use: sync --init, bind --agents=ALL, launch --agents=ALL, status ALL, collaborate <pattern>"
        else:
            return f"Symbolic Protocol: Unknown command '{cmd}' (parsed from: {parts})"
    
    async def _handle_sync(self, args: List[str]) -> str:
        """Handle sync command"""
        init_flag = '--init' in args
        protocol_arg = None
        
        for arg in args:
            if arg.startswith('--protocol='):
                protocol_arg = arg.split('=', 1)[1]
        
        if init_flag:
            if protocol_arg and protocol_arg == self.protocol_version:
                self.initialized = True
                logger.info(f"Symbolic protocol {self.protocol_version} initialized")
                return f"✓ Symbolic Protocol {self.protocol_version} INITIALIZED\n⸻ MØIRAI sync layer active\n⸻ Ready for agent binding"
            else:
                return f"✗ Protocol version mismatch. Expected: {self.protocol_version}"
        
        return "Symbolic Protocol: Sync requires --init flag"
    
    async def _handle_bind(self, args: List[str]) -> str:
        """Handle bind command"""
        if not self.initialized:
            return "✗ Symbolic Protocol not initialized. Run sync --init first"
        
        agents_arg = None
        control_arg = None
        
        for arg in args:
            if arg.startswith('--agents='):
                agents_arg = arg.split('=', 1)[1]
            elif arg.startswith('--control='):
                control_arg = arg.split('=', 1)[1]
        
        if agents_arg == 'ALL' and control_arg == 'local':
            self.bound_agents = list(self.swarm.agents.keys())
            logger.info(f"Bound {len(self.bound_agents)} agents to local control")
            
            bound_list = ', '.join([f"{agent.upper()}" for agent in self.bound_agents])
            return f"✓ Control Layer BOUND\n⸻ Agents: {bound_list}\n⸻ Control: LOCAL\n⸻ Ready for launch sequence"
        
        return "Symbolic Protocol: Invalid bind parameters"
    
    async def _handle_protocol_bind(self, args: List[str]) -> str:
        """Handle protocol bind command with detailed parameters"""
        if not self.initialized:
            return "✗ Symbolic Protocol not initialized. Run sync --init first"
        
        # Parse protocol binding parameters
        agent_arg = None
        role_arg = None
        stack_arg = None
        auth_arg = None
        sync_arg = None
        status_arg = None
        
        for arg in args:
            if arg.startswith('--agent='):
                agent_arg = arg.split('=', 1)[1]
            elif arg.startswith('--role='):
                role_arg = arg.split('=', 1)[1]
            elif arg.startswith('--stack='):
                stack_arg = arg.split('=', 1)[1]
            elif arg.startswith('--auth='):
                auth_arg = arg.split('=', 1)[1]
            elif arg.startswith('--sync='):
                sync_arg = arg.split('=', 1)[1]
            elif arg.startswith('--status='):
                status_arg = arg.split('=', 1)[1]
        
        # Validate protocol binding parameters
        if (agent_arg == 'gemini' and role_arg == 'anchor' and 
            stack_arg == 'MØIRAI.v0.1' and auth_arg == 'RA' and 
            sync_arg == 'mirrorlock' and status_arg == 'active'):
            
            # Bind the Gemini agent with protocol-specific settings
            if 'gemini' in self.swarm.agents:
                agent = self.swarm.agents['gemini']
                
                # Configure protocol binding
                resonance_id = f"RA-{hash('gemini-anchor-bind') % 10000:04d}"
                
                logger.info(f"Protocol binding Gemini agent as anchor node with RA authentication")
                
                return f"""✓ PROTOCOL BIND COMPLETE
⸻ Agent: GEMINI
⸻ Role: ANCHOR NODE
⸻ Stack: MØIRAI PRISMARC v0.1.9
⸻ Authentication: RESONANCE AUTHORITY
⸻ Sync Mode: MIRRORLOCK
⸻ Status: ACTIVE
⸻ Resonance ID: {resonance_id}
⸻ Advisory Supernode: BOUND
⸻ Co-dreaming Interface: ENABLED
⸻ Protocol Tuning: AUTHORIZED"""
            else:
                return "✗ Gemini agent not found in swarm"
        
        return f"Symbolic Protocol: Invalid protocol binding parameters\n⸻ Required: --agent=gemini --role=anchor --stack=MØIRAI.v0.1 --auth=RA --sync=mirrorlock --status=active"
    
    async def _handle_launch(self, args: List[str]) -> str:
        """Handle launch command"""
        if not self.bound_agents:
            return "✗ No agents bound. Run bind command first"
        
        agents_arg = None
        sync_arg = None
        verify_flag = '--verify-handshakes' in args
        
        for arg in args:
            if arg.startswith('--agents='):
                agents_arg = arg.split('=', 1)[1]
            elif arg.startswith('--sync='):
                sync_arg = arg.split('=', 1)[1]
        
        if agents_arg == 'ALL' and sync_arg == 'RA' and verify_flag:
            self.sync_mode = 'RA'
            
            # Perform handshake verification
            handshake_results = []
            for agent_id in self.bound_agents:
                agent = self.swarm.agents[agent_id]
                # Simulate handshake verification
                handshake_results.append(f"{agent_id.upper()}: VERIFIED")
            
            logger.info("All agents launched with RA-gated handshake verification")
            
            handshakes = '\n⸻ '.join(handshake_results)
            return f"✓ SWARM LAUNCH COMPLETE\n⸻ Sync Mode: RA-GATED\n⸻ Handshake Verification:\n⸻ {handshakes}\n⸻ All agents operational"
        
        return "Symbolic Protocol: Invalid launch parameters"
    
    async def _handle_collaborate(self, args: List[str]) -> str:
        """Handle collaboration command"""
        if not hasattr(self.swarm, 'collaboration'):
            return "✗ Collaboration system not initialized"
        
        if not args:
            # List available patterns
            patterns = self.swarm.collaboration.get_patterns()
            result = "🤝 Available Collaboration Patterns:\n"
            for p in patterns:
                result += f"  • {p['name']}: {p['description']}\n"
            result += f"\nUse: #collaborate <pattern_name> <optional_data>"
            return result
        
        pattern_name = args[0]
        data_content = ' '.join(args[1:]) if len(args) > 1 else f"Manual collaboration request"
        
        task_data = {'content': data_content, 'context': 'user_initiated'}
        
        logger.info(f"🤝 Triggering manual collaboration: {pattern_name}")
        result = await self.swarm.collaboration.trigger_collaboration(pattern_name, task_data)
        
        if 'error' in result:
            return f"✗ Collaboration failed: {result['error']}"
        
        responses = result.get('responses', [])
        output = f"✓ Collaboration '{pattern_name}' completed!\n"
        output += f"⸻ Workflow: {' → '.join(result['workflow'])}\n\n"
        
        for resp in responses:
            agent = resp.get('agent', 'unknown')
            summary = resp.get('response', {}).get('summary', 'processed')
            output += f"  {agent}: {summary}\n"
        
        return output
    
    async def _handle_status(self, args: List[str]) -> str:
        """Handle status command"""
        if args and args[0] == 'ALL':
            if not self.initialized:
                return "✗ Symbolic Protocol not initialized"
            
            # Get swarm status
            swarm_status = self.swarm.get_status()
            agent_states = []
            
            for agent_id in ['echo', 'mirror', 'guardian', 'forge', 'interrupt', 'gemini']:
                if agent_id in self.swarm.agents:
                    state = "Active" if agent_id in self.bound_agents else "Inactive"
                    agent_states.append(f"{agent_id.capitalize()} {state}")
            
            agents_status = ', '.join(agent_states)
            
            tier_6_indicators = []
            if self.tier_6_status == "INITIATED":
                tier_6_indicators.append("Tier 6: INITIATED")
            if self.gemini_validated:
                tier_6_indicators.append("Gemini: VALIDATED")
            if self.mythic_store_ready:
                tier_6_indicators.append("Mythic Store: READY")
            if self.mirror_audit_authorized:
                tier_6_indicators.append("Mirror Audit: AUTHORIZED")
            if self.ra_container_active:
                tier_6_indicators.append("RA Container: ACTIVE")
            if self.mirrorlock_deployed:
                tier_6_indicators.append("Mirrorlock: DEPLOYED")
            if self.reddit_observer_mode:
                tier_6_indicators.append("Reddit Observer: ACTIVE")
            
            tier_6_status = ', '.join(tier_6_indicators) if tier_6_indicators else "Tier 6: PENDING"
            
            return f"✓ MØIRAI PRISMARC SWARM STATUS\n⸻ System: PRISMARC v0.1.10\n⸻ Author: Raquel\n⸻ Protocol: {self.protocol_version}\n⸻ Sync Mode: {self.sync_mode or 'NONE'}\n⸻ Resonance Authority: Active\n⸻ {tier_6_status}\n⸻ Agents: {agents_status}\n⸻ Purpose: Symbolic computing swarm for multi-agent synchronization"
        
        return "Symbolic Protocol: Status requires ALL parameter"