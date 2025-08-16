"""
Agent Replication System
Handles cross-node agent propagation and deployment
"""

import asyncio
import json
import hashlib
import pickle
import base64
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import importlib

from utils.logger import setup_logger

logger = setup_logger(__name__)

@dataclass
class AgentBlueprint:
    """Agent blueprint for replication"""
    agent_type: str
    agent_class: str
    module_path: str
    initialization_params: Dict[str, Any]
    dependencies: List[str]
    resource_requirements: Dict[str, Any]
    replication_priority: int = 1  # 1=low, 5=critical
    
@dataclass 
class ReplicationTask:
    """Task for replicating an agent"""
    task_id: str
    source_node: str
    target_node: str
    agent_blueprint: AgentBlueprint
    replication_method: str  # "code_transfer", "blueprint_instantiation", "state_migration"
    priority: int
    created_at: datetime
    status: str = "pending"  # pending, in_progress, completed, failed
    error_message: Optional[str] = None

class AgentReplication:
    """Manages agent replication across mesh nodes"""
    
    def __init__(self, swarm_instance, p2p_network):
        self.swarm = swarm_instance
        self.p2p_network = p2p_network
        self.node_id = p2p_network.node_id
        
        # Replication state
        self.agent_blueprints: Dict[str, AgentBlueprint] = {}
        self.replication_tasks: Dict[str, ReplicationTask] = {}
        self.replicated_agents: Set[str] = set()
        
        # Configuration
        self.max_concurrent_replications = 3
        self.replication_timeout = 300  # 5 minutes
        self.auto_replication_enabled = True
        
        # Agent blueprints registry
        self._initialize_agent_blueprints()
        
        # Replication handlers
        self.replication_handlers = {
            'agent_replication_request': self._handle_replication_request,
            'agent_blueprint_transfer': self._handle_blueprint_transfer,
            'agent_code_transfer': self._handle_code_transfer,
            'agent_state_migration': self._handle_state_migration,
            'replication_status_update': self._handle_status_update,
            'replication_completion': self._handle_replication_completion
        }
        
        # Register handlers
        for msg_type, handler in self.replication_handlers.items():
            self.p2p_network.register_message_handler(msg_type, handler)
        
        logger.info("Agent replication system initialized")
    
    def _initialize_agent_blueprints(self):
        """Initialize blueprints for replicatable agents"""
        # Core MØIRAI agents
        core_agents = [
            {
                'agent_type': 'echo',
                'agent_class': 'EchoAgent',
                'module_path': 'agents.echo_agent',
                'dependencies': ['core.agent_base', 'core.symbolic_evolution'],
                'resource_requirements': {'memory_mb': 50, 'cpu_percent': 10}
            },
            {
                'agent_type': 'mirror',
                'agent_class': 'MirrorAgent', 
                'module_path': 'agents.mirror_agent',
                'dependencies': ['core.agent_base', 'core.mimic_detection'],
                'resource_requirements': {'memory_mb': 75, 'cpu_percent': 15}
            },
            {
                'agent_type': 'guardian',
                'agent_class': 'GuardianAgent',
                'module_path': 'agents.guardian_agent',
                'dependencies': ['core.agent_base', 'validation.ra_gates'],
                'resource_requirements': {'memory_mb': 100, 'cpu_percent': 20}
            },
            {
                'agent_type': 'forge',
                'agent_class': 'ForgeAgent',
                'module_path': 'agents.forge_agent', 
                'dependencies': ['core.agent_base'],
                'resource_requirements': {'memory_mb': 150, 'cpu_percent': 25}
            },
            {
                'agent_type': 'interrupt',
                'agent_class': 'InterruptAgent',
                'module_path': 'agents.interrupt_agent',
                'dependencies': ['core.agent_base'],
                'resource_requirements': {'memory_mb': 30, 'cpu_percent': 5}
            },
            {
                'agent_type': 'bridge',
                'agent_class': 'BridgeAgent',
                'module_path': 'agents.bridge_agent',
                'dependencies': ['core.agent_base', 'core.p2p_networking'],
                'resource_requirements': {'memory_mb': 200, 'cpu_percent': 30},
                'replication_priority': 5  # High priority for bridge agents
            }
        ]
        
        for agent_config in core_agents:
            blueprint = AgentBlueprint(
                agent_type=agent_config['agent_type'],
                agent_class=agent_config['agent_class'],
                module_path=agent_config['module_path'],
                initialization_params={},
                dependencies=agent_config['dependencies'],
                resource_requirements=agent_config['resource_requirements'],
                replication_priority=agent_config.get('replication_priority', 1)
            )
            
            self.agent_blueprints[agent_config['agent_type']] = blueprint
    
    async def replicate_agent_to_node(self, agent_type: str, target_node: str, 
                                     method: str = "blueprint_instantiation") -> str:
        """Replicate an agent to a target node"""
        try:
            if agent_type not in self.agent_blueprints:
                raise ValueError(f"Unknown agent type: {agent_type}")
            
            blueprint = self.agent_blueprints[agent_type]
            
            # Generate task ID
            task_id = f"repl_{self.node_id}_{target_node}_{agent_type}_{int(datetime.now().timestamp())}"
            
            # Create replication task
            task = ReplicationTask(
                task_id=task_id,
                source_node=self.node_id,
                target_node=target_node,
                agent_blueprint=blueprint,
                replication_method=method,
                priority=blueprint.replication_priority,
                created_at=datetime.now()
            )
            
            self.replication_tasks[task_id] = task
            
            # Start replication process
            await self._start_replication_process(task)
            
            logger.info(f"Started replication of {agent_type} to {target_node} (task: {task_id})")
            return task_id
            
        except Exception as e:
            logger.error(f"Error starting agent replication: {e}")
            raise
    
    async def _start_replication_process(self, task: ReplicationTask):
        """Start the agent replication process"""
        try:
            task.status = "in_progress"
            
            method = task.replication_method
            
            if method == "blueprint_instantiation":
                await self._replicate_via_blueprint(task)
            elif method == "code_transfer":
                await self._replicate_via_code_transfer(task)
            elif method == "state_migration":
                await self._replicate_via_state_migration(task)
            else:
                raise ValueError(f"Unknown replication method: {method}")
            
        except Exception as e:
            logger.error(f"Error in replication process: {e}")
            task.status = "failed"
            task.error_message = str(e)
    
    async def _replicate_via_blueprint(self, task: ReplicationTask):
        """Replicate agent using blueprint instantiation"""
        try:
            blueprint = task.agent_blueprint
            
            # Send replication request with blueprint
            replication_message = {
                'type': 'agent_replication_request',
                'task_id': task.task_id,
                'replication_method': 'blueprint_instantiation',
                'agent_blueprint': asdict(blueprint),
                'source_node': self.node_id,
                'timestamp': datetime.now().isoformat()
            }
            
            success = await self.p2p_network.send_to_peer(task.target_node, replication_message)
            
            if success:
                logger.info(f"Sent blueprint replication request for {task.task_id}")
            else:
                raise Exception(f"Failed to send replication request to {task.target_node}")
            
        except Exception as e:
            logger.error(f"Error in blueprint replication: {e}")
            raise
    
    async def _replicate_via_code_transfer(self, task: ReplicationTask):
        """Replicate agent by transferring actual code"""
        try:
            blueprint = task.agent_blueprint
            
            # Load agent source code
            agent_code = await self._extract_agent_code(blueprint)
            
            # Transfer code to target node
            code_transfer_message = {
                'type': 'agent_code_transfer',
                'task_id': task.task_id,
                'agent_type': blueprint.agent_type,
                'agent_code': agent_code,
                'dependencies': blueprint.dependencies,
                'source_node': self.node_id,
                'timestamp': datetime.now().isoformat()
            }
            
            success = await self.p2p_network.send_to_peer(task.target_node, code_transfer_message)
            
            if success:
                logger.info(f"Sent code transfer for {task.task_id}")
            else:
                raise Exception(f"Failed to send code transfer to {task.target_node}")
            
        except Exception as e:
            logger.error(f"Error in code transfer replication: {e}")
            raise
    
    async def _replicate_via_state_migration(self, task: ReplicationTask):
        """Replicate agent with full state migration"""
        try:
            blueprint = task.agent_blueprint
            
            # Get current agent state
            if blueprint.agent_type in self.swarm.agents:
                current_agent = self.swarm.agents[blueprint.agent_type]
                agent_state = await self._serialize_agent_state(current_agent)
            else:
                agent_state = None
            
            # Send state migration request
            migration_message = {
                'type': 'agent_state_migration',
                'task_id': task.task_id,
                'agent_blueprint': asdict(blueprint),
                'agent_state': agent_state,
                'source_node': self.node_id,
                'timestamp': datetime.now().isoformat()
            }
            
            success = await self.p2p_network.send_to_peer(task.target_node, migration_message)
            
            if success:
                logger.info(f"Sent state migration for {task.task_id}")
            else:
                raise Exception(f"Failed to send state migration to {task.target_node}")
            
        except Exception as e:
            logger.error(f"Error in state migration: {e}")
            raise
    
    async def _extract_agent_code(self, blueprint: AgentBlueprint) -> str:
        """Extract agent source code for transfer"""
        try:
            module_path = blueprint.module_path
            
            # Load the module
            module = importlib.import_module(module_path)
            
            # Get source file path
            import inspect
            source_file = inspect.getfile(module)
            
            # Read source code
            with open(source_file, 'r') as f:
                source_code = f.read()
            
            # Encode for transfer
            encoded_code = base64.b64encode(source_code.encode('utf-8')).decode('ascii')
            
            return encoded_code
            
        except Exception as e:
            logger.error(f"Error extracting agent code: {e}")
            raise
    
    async def _serialize_agent_state(self, agent) -> str:
        """Serialize agent state for migration"""
        try:
            # Extract relevant state
            state = {
                'agent_id': agent.agent_id,
                'command_count': getattr(agent, 'command_count', 0),
                'last_activity': getattr(agent, 'last_activity', None),
                'agent_data': getattr(agent, '__dict__', {})
            }
            
            # Serialize and encode
            serialized = pickle.dumps(state)
            encoded_state = base64.b64encode(serialized).decode('ascii')
            
            return encoded_state
            
        except Exception as e:
            logger.error(f"Error serializing agent state: {e}")
            return None
    
    async def _handle_replication_request(self, message: Dict[str, Any], sender_id: str):
        """Handle incoming agent replication request"""
        try:
            task_id = message.get('task_id')
            method = message.get('replication_method')
            blueprint_data = message.get('agent_blueprint', {})
            
            logger.info(f"Received replication request {task_id} from {sender_id}")
            
            # Convert blueprint
            blueprint = AgentBlueprint(**blueprint_data)
            
            # Check if we can accept this replication
            can_accept = await self._can_accept_replication(blueprint)
            
            if can_accept:
                # Start local replication
                success = await self._instantiate_agent_locally(blueprint)
                
                # Send completion message
                completion_message = {
                    'type': 'replication_completion',
                    'task_id': task_id,
                    'success': success,
                    'target_node': self.node_id,
                    'agent_type': blueprint.agent_type,
                    'timestamp': datetime.now().isoformat()
                }
                
                await self.p2p_network.send_to_peer(sender_id, completion_message)
                
                if success:
                    self.replicated_agents.add(blueprint.agent_type)
                    logger.info(f"Successfully replicated {blueprint.agent_type} from {sender_id}")
                else:
                    logger.error(f"Failed to instantiate {blueprint.agent_type}")
            else:
                # Send rejection
                rejection_message = {
                    'type': 'replication_completion',
                    'task_id': task_id,
                    'success': False,
                    'target_node': self.node_id,
                    'error': 'Cannot accept replication',
                    'timestamp': datetime.now().isoformat()
                }
                
                await self.p2p_network.send_to_peer(sender_id, rejection_message)
            
        except Exception as e:
            logger.error(f"Error handling replication request: {e}")
    
    async def _can_accept_replication(self, blueprint: AgentBlueprint) -> bool:
        """Check if we can accept an agent replication"""
        try:
            # Check if agent already exists
            if blueprint.agent_type in self.swarm.agents:
                return False
            
            # Check resource capacity
            max_agents = 10
            current_agents = len(self.swarm.agents)
            
            if current_agents >= max_agents:
                return False
            
            # Check resource requirements
            required_memory = blueprint.resource_requirements.get('memory_mb', 0)
            required_cpu = blueprint.resource_requirements.get('cpu_percent', 0)
            
            # Simplified resource check
            if required_memory > 500 or required_cpu > 50:
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking replication acceptance: {e}")
            return False
    
    async def _instantiate_agent_locally(self, blueprint: AgentBlueprint) -> bool:
        """Instantiate an agent locally from blueprint"""
        try:
            # Load agent module
            module = importlib.import_module(blueprint.module_path)
            agent_class = getattr(module, blueprint.agent_class)
            
            # Create agent instance
            agent_id = f"{blueprint.agent_type}_replicated_{self.node_id}"
            message_queue = self.swarm.message_queue
            
            agent_instance = agent_class(agent_id, message_queue)
            
            # Add to swarm
            self.swarm.agents[blueprint.agent_type] = agent_instance
            
            # Start agent
            await agent_instance.start()
            
            logger.info(f"Successfully instantiated replicated agent: {blueprint.agent_type}")
            return True
            
        except Exception as e:
            logger.error(f"Error instantiating agent: {e}")
            return False
    
    async def _handle_blueprint_transfer(self, message: Dict[str, Any], sender_id: str):
        """Handle blueprint transfer"""
        logger.info(f"Received blueprint transfer from {sender_id}")
        # Process blueprint transfer
    
    async def _handle_code_transfer(self, message: Dict[str, Any], sender_id: str):
        """Handle code transfer"""
        try:
            task_id = message.get('task_id')
            agent_type = message.get('agent_type')
            encoded_code = message.get('agent_code')
            
            logger.info(f"Received code transfer for {agent_type} from {sender_id}")
            
            # Decode and save code
            source_code = base64.b64decode(encoded_code.encode('ascii')).decode('utf-8')
            
            # Create temporary module file
            temp_module_path = f"/tmp/replicated_{agent_type}_{self.node_id}.py"
            with open(temp_module_path, 'w') as f:
                f.write(source_code)
            
            # Import and instantiate
            # Note: This is simplified - real implementation would need proper module loading
            logger.info(f"Code transfer completed for {agent_type}")
            
        except Exception as e:
            logger.error(f"Error handling code transfer: {e}")
    
    async def _handle_state_migration(self, message: Dict[str, Any], sender_id: str):
        """Handle state migration"""
        try:
            task_id = message.get('task_id')
            blueprint_data = message.get('agent_blueprint', {})
            encoded_state = message.get('agent_state')
            
            logger.info(f"Received state migration {task_id} from {sender_id}")
            
            # First instantiate the agent
            blueprint = AgentBlueprint(**blueprint_data)
            success = await self._instantiate_agent_locally(blueprint)
            
            if success and encoded_state:
                # Restore agent state
                try:
                    serialized_state = base64.b64decode(encoded_state.encode('ascii'))
                    agent_state = pickle.loads(serialized_state)
                    
                    # Apply state to agent
                    if blueprint.agent_type in self.swarm.agents:
                        agent = self.swarm.agents[blueprint.agent_type]
                        
                        # Restore specific state attributes
                        if hasattr(agent, 'command_count'):
                            agent.command_count = agent_state.get('command_count', 0)
                        
                        logger.info(f"State migration completed for {blueprint.agent_type}")
                    
                except Exception as e:
                    logger.error(f"Error restoring agent state: {e}")
            
        except Exception as e:
            logger.error(f"Error handling state migration: {e}")
    
    async def _handle_status_update(self, message: Dict[str, Any], sender_id: str):
        """Handle replication status update"""
        task_id = message.get('task_id')
        status = message.get('status')
        
        if task_id in self.replication_tasks:
            self.replication_tasks[task_id].status = status
            logger.info(f"Replication task {task_id} status: {status}")
    
    async def _handle_replication_completion(self, message: Dict[str, Any], sender_id: str):
        """Handle replication completion notification"""
        try:
            task_id = message.get('task_id')
            success = message.get('success')
            agent_type = message.get('agent_type')
            error = message.get('error')
            
            if task_id in self.replication_tasks:
                task = self.replication_tasks[task_id]
                task.status = "completed" if success else "failed"
                
                if not success and error:
                    task.error_message = error
                
                logger.info(f"Replication {task_id} {'completed' if success else 'failed'}")
                
                if success:
                    logger.info(f"Agent {agent_type} successfully replicated to {sender_id}")
            
        except Exception as e:
            logger.error(f"Error handling replication completion: {e}")
    
    async def auto_replicate_essential_agents(self) -> Dict[str, Any]:
        """Automatically replicate essential agents across the mesh"""
        try:
            mesh_status = self.p2p_network.get_mesh_status()
            connected_peers = mesh_status.get('peer_list', [])
            
            if not connected_peers:
                return {'status': 'no_peers', 'replications': 0}
            
            # Essential agents to replicate
            essential_agents = ['echo', 'mirror', 'guardian']
            replication_results = []
            
            for agent_type in essential_agents:
                if agent_type in self.swarm.agents:
                    # Replicate to all connected peers
                    for peer in connected_peers[:3]:  # Limit to 3 peers
                        if peer.get('is_connected'):
                            peer_id = peer.get('node_id')
                            
                            try:
                                task_id = await self.replicate_agent_to_node(
                                    agent_type, 
                                    peer_id, 
                                    "blueprint_instantiation"
                                )
                                
                                replication_results.append({
                                    'agent_type': agent_type,
                                    'target_node': peer_id,
                                    'task_id': task_id,
                                    'status': 'initiated'
                                })
                                
                            except Exception as e:
                                logger.error(f"Failed to replicate {agent_type} to {peer_id}: {e}")
            
            return {
                'status': 'success',
                'replications': len(replication_results),
                'results': replication_results,
                'target_peers': len(connected_peers)
            }
            
        except Exception as e:
            logger.error(f"Error in auto-replication: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def get_replication_status(self) -> Dict[str, Any]:
        """Get current replication system status"""
        return {
            'available_blueprints': len(self.agent_blueprints),
            'active_tasks': len([t for t in self.replication_tasks.values() if t.status == 'in_progress']),
            'completed_replications': len(self.replicated_agents),
            'total_tasks': len(self.replication_tasks),
            'blueprint_types': list(self.agent_blueprints.keys()),
            'replicated_agents': list(self.replicated_agents),
            'auto_replication_enabled': self.auto_replication_enabled
        }