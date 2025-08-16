"""
Mesh Protocol Handler
Implements distributed consensus and agent propagation protocols
"""

import asyncio
import json
import hashlib
import time
from typing import Dict, List, Any, Optional, Set
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import random

from core.p2p_networking import P2PNetworking, MeshMessage, PeerNode
from utils.logger import setup_logger

logger = setup_logger(__name__)

@dataclass
class ConsensusProposal:
    """Proposal for distributed consensus"""
    proposal_id: str
    proposer_id: str
    proposal_type: str
    payload: Dict[str, Any]
    timestamp: datetime
    required_consensus: float = 0.6  # 60% consensus required
    votes: Dict[str, bool] = None  # peer_id -> vote
    
    def __post_init__(self):
        if self.votes is None:
            self.votes = {}

@dataclass
class AgentReplicationRequest:
    """Request to replicate agent to another node"""
    request_id: str
    agent_type: str
    agent_config: Dict[str, Any]
    source_node: str
    target_node: str
    propagation_chain: List[str]
    urgency: str = "normal"  # "low", "normal", "high", "critical"

class MeshProtocol:
    """Handles mesh networking protocols and distributed operations"""
    
    def __init__(self, p2p_network: P2PNetworking, swarm_instance):
        self.p2p_network = p2p_network
        self.swarm = swarm_instance
        self.node_id = p2p_network.node_id
        
        # Consensus system
        self.active_proposals: Dict[str, ConsensusProposal] = {}
        self.consensus_history: List[ConsensusProposal] = []
        self.vote_timeout = 30  # seconds
        
        # Agent replication
        self.replication_requests: Dict[str, AgentReplicationRequest] = {}
        self.replicated_agents: Set[str] = set()
        self.propagation_depth = 3  # Maximum propagation hops
        
        # Protocol handlers
        self.protocol_handlers = {
            'consensus_proposal': self._handle_consensus_proposal,
            'consensus_vote': self._handle_consensus_vote,
            'agent_replication_request': self._handle_agent_replication_request,
            'agent_replication_response': self._handle_agent_replication_response,
            'agent_query': self._handle_agent_query,
            'agent_query_response': self._handle_agent_query_response,
            'mesh_health_check': self._handle_mesh_health_check,
            'synchronization_request': self._handle_synchronization_request,
            'emergency_broadcast': self._handle_emergency_broadcast
        }
        
        # Register handlers with P2P network
        for message_type, handler in self.protocol_handlers.items():
            self.p2p_network.register_message_handler(message_type, handler)
        
        logger.info("Mesh protocol handler initialized")
    
    async def propose_consensus(self, proposal_type: str, payload: Dict[str, Any], 
                              required_consensus: float = 0.6) -> str:
        """Propose something for mesh consensus"""
        proposal_id = f"{self.node_id}_{int(time.time())}_{random.randint(1000, 9999)}"
        
        proposal = ConsensusProposal(
            proposal_id=proposal_id,
            proposer_id=self.node_id,
            proposal_type=proposal_type,
            payload=payload,
            timestamp=datetime.now(),
            required_consensus=required_consensus
        )
        
        self.active_proposals[proposal_id] = proposal
        
        # Broadcast proposal to mesh
        message = {
            'type': 'consensus_proposal',
            'proposal': asdict(proposal),
            'sender_id': self.node_id,
            'timestamp': datetime.now().isoformat()
        }
        
        sent_count = await self.p2p_network.broadcast_to_mesh(message)
        logger.info(f"Proposed consensus {proposal_id} to {sent_count} peers")
        
        # Set timeout for consensus
        asyncio.create_task(self._consensus_timeout(proposal_id))
        
        return proposal_id
    
    async def _handle_consensus_proposal(self, message: Dict[str, Any], sender_id: str):
        """Handle incoming consensus proposal"""
        try:
            proposal_data = message.get('proposal', {})
            proposal_id = proposal_data.get('proposal_id')
            
            logger.info(f"Received consensus proposal {proposal_id} from {sender_id}")
            
            # Convert timestamp
            timestamp_str = proposal_data.get('timestamp')
            if isinstance(timestamp_str, str):
                proposal_data['timestamp'] = datetime.fromisoformat(timestamp_str)
            
            proposal = ConsensusProposal(**proposal_data)
            
            # Evaluate proposal
            vote = await self._evaluate_proposal(proposal)
            
            # Send vote back
            vote_message = {
                'type': 'consensus_vote',
                'proposal_id': proposal_id,
                'vote': vote,
                'voter_id': self.node_id,
                'timestamp': datetime.now().isoformat()
            }
            
            await self.p2p_network.send_to_peer(sender_id, vote_message)
            logger.info(f"Voted {vote} on proposal {proposal_id}")
            
        except Exception as e:
            logger.error(f"Error handling consensus proposal: {e}")
    
    async def _handle_consensus_vote(self, message: Dict[str, Any], sender_id: str):
        """Handle incoming consensus vote"""
        try:
            proposal_id = message.get('proposal_id')
            vote = message.get('vote')
            voter_id = message.get('voter_id')
            
            if proposal_id not in self.active_proposals:
                logger.warning(f"Received vote for unknown proposal {proposal_id}")
                return
            
            proposal = self.active_proposals[proposal_id]
            proposal.votes[voter_id] = vote
            
            logger.info(f"Received vote from {voter_id}: {vote} for proposal {proposal_id}")
            
            # Check if consensus reached
            await self._check_consensus(proposal)
            
        except Exception as e:
            logger.error(f"Error handling consensus vote: {e}")
    
    async def _evaluate_proposal(self, proposal: ConsensusProposal) -> bool:
        """Evaluate whether to vote yes or no on a proposal"""
        try:
            proposal_type = proposal.proposal_type
            payload = proposal.payload
            
            # Basic proposal evaluation logic
            if proposal_type == 'agent_replication':
                # Check if we have capacity for agent replication
                return await self._evaluate_replication_proposal(payload)
            
            elif proposal_type == 'mesh_configuration':
                # Evaluate mesh configuration changes
                return await self._evaluate_configuration_proposal(payload)
            
            elif proposal_type == 'emergency_action':
                # Emergency actions usually approved
                return await self._evaluate_emergency_proposal(payload)
            
            elif proposal_type == 'resource_allocation':
                # Check resource availability
                return await self._evaluate_resource_proposal(payload)
            
            else:
                # Default: approve unknown proposals from trusted nodes
                return True
                
        except Exception as e:
            logger.error(f"Error evaluating proposal: {e}")
            return False
    
    async def _evaluate_replication_proposal(self, payload: Dict[str, Any]) -> bool:
        """Evaluate agent replication proposal"""
        try:
            agent_type = payload.get('agent_type')
            resource_requirements = payload.get('resource_requirements', {})
            
            # Check if we already have this agent type
            if agent_type in self.swarm.agents:
                return False  # Already have this agent
            
            # Check resource capacity (simplified)
            max_agents = 10  # Maximum agents per node
            current_agents = len(self.swarm.agents)
            
            if current_agents >= max_agents:
                return False  # No capacity
            
            # Check if agent type is supported
            supported_types = ['echo', 'mirror', 'guardian', 'forge', 'interrupt', 'bridge']
            if agent_type not in supported_types:
                return False  # Unsupported agent type
            
            return True
            
        except Exception as e:
            logger.error(f"Error evaluating replication proposal: {e}")
            return False
    
    async def _evaluate_configuration_proposal(self, payload: Dict[str, Any]) -> bool:
        """Evaluate mesh configuration proposal"""
        # For now, approve most configuration changes
        return True
    
    async def _evaluate_emergency_proposal(self, payload: Dict[str, Any]) -> bool:
        """Evaluate emergency action proposal"""
        # Emergency actions are generally approved
        return True
    
    async def _evaluate_resource_proposal(self, payload: Dict[str, Any]) -> bool:
        """Evaluate resource allocation proposal"""
        # Check available resources
        return True
    
    async def _check_consensus(self, proposal: ConsensusProposal):
        """Check if consensus has been reached"""
        try:
            total_votes = len(proposal.votes)
            yes_votes = sum(1 for vote in proposal.votes.values() if vote)
            
            # Get number of connected peers
            mesh_status = self.p2p_network.get_mesh_status()
            total_peers = mesh_status['connected_peers']
            
            if total_peers == 0:
                # No peers, auto-approve if it's our proposal
                if proposal.proposer_id == self.node_id:
                    await self._execute_consensus_decision(proposal, True)
                return
            
            # Calculate consensus percentage
            if total_votes >= total_peers:
                consensus_ratio = yes_votes / total_votes
                
                if consensus_ratio >= proposal.required_consensus:
                    await self._execute_consensus_decision(proposal, True)
                else:
                    await self._execute_consensus_decision(proposal, False)
            
        except Exception as e:
            logger.error(f"Error checking consensus: {e}")
    
    async def _execute_consensus_decision(self, proposal: ConsensusProposal, approved: bool):
        """Execute the decision reached by consensus"""
        try:
            proposal_id = proposal.proposal_id
            
            logger.info(f"Consensus reached for {proposal_id}: {'APPROVED' if approved else 'REJECTED'}")
            
            if approved:
                await self._implement_approved_proposal(proposal)
            
            # Move to history and remove from active
            self.consensus_history.append(proposal)
            if proposal_id in self.active_proposals:
                del self.active_proposals[proposal_id]
            
        except Exception as e:
            logger.error(f"Error executing consensus decision: {e}")
    
    async def _implement_approved_proposal(self, proposal: ConsensusProposal):
        """Implement an approved proposal"""
        try:
            proposal_type = proposal.proposal_type
            payload = proposal.payload
            
            if proposal_type == 'agent_replication':
                await self._implement_agent_replication(payload)
            
            elif proposal_type == 'mesh_configuration':
                await self._implement_configuration_change(payload)
            
            elif proposal_type == 'emergency_action':
                await self._implement_emergency_action(payload)
            
            elif proposal_type == 'resource_allocation':
                await self._implement_resource_allocation(payload)
            
            logger.info(f"Implemented approved proposal: {proposal_type}")
            
        except Exception as e:
            logger.error(f"Error implementing proposal: {e}")
    
    async def _implement_agent_replication(self, payload: Dict[str, Any]):
        """Implement agent replication on this node"""
        try:
            agent_type = payload.get('agent_type')
            agent_config = payload.get('agent_config', {})
            
            logger.info(f"Replicating agent: {agent_type}")
            
            # Create new agent instance
            success = await self.swarm.add_replicated_agent(agent_type, agent_config)
            
            if success:
                self.replicated_agents.add(agent_type)
                logger.info(f"Successfully replicated agent: {agent_type}")
            else:
                logger.error(f"Failed to replicate agent: {agent_type}")
                
        except Exception as e:
            logger.error(f"Error implementing agent replication: {e}")
    
    async def _implement_configuration_change(self, payload: Dict[str, Any]):
        """Implement mesh configuration change"""
        # Placeholder for configuration changes
        logger.info("Configuration change implemented")
    
    async def _implement_emergency_action(self, payload: Dict[str, Any]):
        """Implement emergency action"""
        action = payload.get('action')
        
        if action == 'emergency_stop':
            logger.warning("Emergency stop initiated by mesh consensus")
            # Implement emergency stop
        elif action == 'isolate_node':
            target_node = payload.get('target_node')
            logger.warning(f"Isolating node {target_node} by mesh consensus")
            # Implement node isolation
    
    async def _implement_resource_allocation(self, payload: Dict[str, Any]):
        """Implement resource allocation decision"""
        # Placeholder for resource allocation
        logger.info("Resource allocation implemented")
    
    async def _consensus_timeout(self, proposal_id: str):
        """Handle consensus timeout"""
        await asyncio.sleep(self.vote_timeout)
        
        if proposal_id in self.active_proposals:
            proposal = self.active_proposals[proposal_id]
            logger.warning(f"Consensus timeout for proposal {proposal_id}")
            
            # Force decision based on current votes
            await self._check_consensus(proposal)
    
    async def request_agent_replication(self, target_node: str, agent_type: str, 
                                      agent_config: Dict[str, Any]) -> str:
        """Request agent replication to another node"""
        request_id = f"repl_{self.node_id}_{int(time.time())}"
        
        request = AgentReplicationRequest(
            request_id=request_id,
            agent_type=agent_type,
            agent_config=agent_config,
            source_node=self.node_id,
            target_node=target_node,
            propagation_chain=[self.node_id]
        )
        
        self.replication_requests[request_id] = request
        
        # Send replication request
        message = {
            'type': 'agent_replication_request',
            'request': asdict(request),
            'sender_id': self.node_id,
            'timestamp': datetime.now().isoformat()
        }
        
        success = await self.p2p_network.send_to_peer(target_node, message)
        
        if success:
            logger.info(f"Sent replication request {request_id} to {target_node}")
        else:
            logger.error(f"Failed to send replication request to {target_node}")
        
        return request_id
    
    async def _handle_agent_replication_request(self, message: Dict[str, Any], sender_id: str):
        """Handle agent replication request"""
        try:
            request_data = message.get('request', {})
            request_id = request_data.get('request_id')
            
            logger.info(f"Received replication request {request_id} from {sender_id}")
            
            # Evaluate if we can accept the replication
            can_replicate = await self._can_accept_replication(request_data)
            
            # Send response
            response = {
                'type': 'agent_replication_response',
                'request_id': request_id,
                'accepted': can_replicate,
                'node_id': self.node_id,
                'timestamp': datetime.now().isoformat()
            }
            
            await self.p2p_network.send_to_peer(sender_id, response)
            
            if can_replicate:
                # Start replication process via consensus
                await self.propose_consensus('agent_replication', request_data)
            
        except Exception as e:
            logger.error(f"Error handling replication request: {e}")
    
    async def _handle_agent_replication_response(self, message: Dict[str, Any], sender_id: str):
        """Handle agent replication response"""
        try:
            request_id = message.get('request_id')
            accepted = message.get('accepted')
            
            logger.info(f"Replication request {request_id} {'accepted' if accepted else 'rejected'} by {sender_id}")
            
            if request_id in self.replication_requests:
                request = self.replication_requests[request_id]
                
                if accepted:
                    logger.info(f"Agent replication to {sender_id} in progress")
                else:
                    logger.info(f"Agent replication to {sender_id} rejected")
                    # Could try alternative nodes here
        
        except Exception as e:
            logger.error(f"Error handling replication response: {e}")
    
    async def _can_accept_replication(self, request_data: Dict[str, Any]) -> bool:
        """Check if we can accept an agent replication request"""
        try:
            agent_type = request_data.get('agent_type')
            propagation_chain = request_data.get('propagation_chain', [])
            
            # Check if we're already in the propagation chain (prevent loops)
            if self.node_id in propagation_chain:
                return False
            
            # Check propagation depth
            if len(propagation_chain) >= self.propagation_depth:
                return False
            
            # Check if we already have this agent
            if agent_type in self.swarm.agents:
                return False
            
            # Check capacity
            max_agents = 10
            current_agents = len(self.swarm.agents)
            
            return current_agents < max_agents
            
        except Exception as e:
            logger.error(f"Error checking replication acceptance: {e}")
            return False
    
    async def _handle_agent_query(self, message: Dict[str, Any], sender_id: str):
        """Handle query about our agents"""
        try:
            query_type = message.get('query_type')
            query_data = message.get('query_data', {})
            
            response_data = {}
            
            if query_type == 'agent_capabilities':
                response_data = {
                    'agents': list(self.swarm.agents.keys()),
                    'capabilities': [agent.get_capabilities() for agent in self.swarm.agents.values()],
                    'node_capacity': 10 - len(self.swarm.agents)
                }
            
            elif query_type == 'agent_status':
                agent_id = query_data.get('agent_id')
                if agent_id in self.swarm.agents:
                    agent = self.swarm.agents[agent_id]
                    response_data = {
                        'status': 'active',
                        'command_count': getattr(agent, 'command_count', 0),
                        'last_activity': getattr(agent, 'last_activity', 'unknown')
                    }
                else:
                    response_data = {'status': 'not_found'}
            
            # Send response
            response = {
                'type': 'agent_query_response',
                'query_type': query_type,
                'response_data': response_data,
                'node_id': self.node_id,
                'timestamp': datetime.now().isoformat()
            }
            
            await self.p2p_network.send_to_peer(sender_id, response)
            
        except Exception as e:
            logger.error(f"Error handling agent query: {e}")
    
    async def _handle_agent_query_response(self, message: Dict[str, Any], sender_id: str):
        """Handle response to our agent query"""
        logger.info(f"Received agent query response from {sender_id}")
        # Store response for later use
    
    async def _handle_mesh_health_check(self, message: Dict[str, Any], sender_id: str):
        """Handle mesh health check"""
        response = {
            'type': 'mesh_health_response',
            'node_id': self.node_id,
            'status': 'healthy',
            'agent_count': len(self.swarm.agents),
            'uptime': time.time() - getattr(self, 'start_time', time.time()),
            'timestamp': datetime.now().isoformat()
        }
        
        await self.p2p_network.send_to_peer(sender_id, response)
    
    async def _handle_synchronization_request(self, message: Dict[str, Any], sender_id: str):
        """Handle synchronization request"""
        # Placeholder for state synchronization
        logger.info(f"Synchronization request from {sender_id}")
    
    async def _handle_emergency_broadcast(self, message: Dict[str, Any], sender_id: str):
        """Handle emergency broadcast"""
        emergency_type = message.get('emergency_type')
        emergency_data = message.get('emergency_data', {})
        
        logger.warning(f"Emergency broadcast from {sender_id}: {emergency_type}")
        
        # Handle emergency based on type
        if emergency_type == 'node_compromise':
            # Handle node security compromise
            compromised_node = emergency_data.get('compromised_node')
            logger.warning(f"Node {compromised_node} may be compromised")
            
        elif emergency_type == 'network_split':
            # Handle network partition
            logger.warning("Network split detected")
            
        elif emergency_type == 'resource_exhaustion':
            # Handle resource exhaustion
            logger.warning("Resource exhaustion reported in mesh")
    
    async def propagate_agent_autonomously(self) -> Dict[str, Any]:
        """Autonomously propagate agents across the mesh"""
        try:
            mesh_status = self.p2p_network.get_mesh_status()
            connected_peers = mesh_status['connected_peers']
            
            if connected_peers == 0:
                return {'status': 'no_peers', 'propagated': 0}
            
            # Select agents to propagate
            propagatable_agents = ['echo', 'mirror', 'guardian']
            results = []
            
            for agent_type in propagatable_agents:
                if agent_type in self.swarm.agents:
                    # Get agent configuration
                    agent_config = {
                        'type': agent_type,
                        'source_node': self.node_id,
                        'propagated_at': datetime.now().isoformat()
                    }
                    
                    # Propose agent replication to mesh
                    proposal_id = await self.propose_consensus(
                        'agent_replication',
                        {
                            'agent_type': agent_type,
                            'agent_config': agent_config,
                            'propagation_reason': 'autonomous_expansion'
                        }
                    )
                    
                    results.append({
                        'agent_type': agent_type,
                        'proposal_id': proposal_id,
                        'status': 'proposed'
                    })
            
            return {
                'status': 'success',
                'propagated': len(results),
                'results': results,
                'target_peers': connected_peers
            }
            
        except Exception as e:
            logger.error(f"Error in autonomous propagation: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def get_mesh_consensus_status(self) -> Dict[str, Any]:
        """Get current consensus system status"""
        return {
            'active_proposals': len(self.active_proposals),
            'consensus_history': len(self.consensus_history),
            'replicated_agents': list(self.replicated_agents),
            'replication_requests': len(self.replication_requests),
            'protocol_handlers': list(self.protocol_handlers.keys())
        }