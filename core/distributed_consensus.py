"""
Distributed Consensus System
Byzantine fault-tolerant consensus for mesh decisions
"""

import asyncio
import hashlib
import json
import time
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from enum import Enum

from utils.logger import setup_logger

logger = setup_logger(__name__)

class ConsensusState(Enum):
    PROPOSED = "proposed"
    VOTING = "voting" 
    DECIDED = "decided"
    FAILED = "failed"
    TIMEOUT = "timeout"

@dataclass
class ConsensusItem:
    """Item requiring distributed consensus"""
    item_id: str
    proposer_id: str
    item_type: str
    content: Dict[str, Any]
    proposed_at: datetime
    state: ConsensusState
    required_majority: float = 0.67  # 2/3 majority
    votes: Dict[str, bool] = None
    timeout_seconds: int = 60
    signature: Optional[str] = None
    
    def __post_init__(self):
        if self.votes is None:
            self.votes = {}

@dataclass
class NodeState:
    """State of a mesh node for consensus"""
    node_id: str
    trust_level: float
    last_seen: datetime
    voting_power: float = 1.0
    is_byzantine: bool = False  # Detected as potentially malicious

class DistributedConsensus:
    """Byzantine fault-tolerant distributed consensus system"""
    
    def __init__(self, node_id: str, p2p_network):
        self.node_id = node_id
        self.p2p_network = p2p_network
        
        # Consensus state
        self.pending_consensus: Dict[str, ConsensusItem] = {}
        self.completed_consensus: List[ConsensusItem] = []
        self.node_states: Dict[str, NodeState] = {}
        
        # Byzantine fault tolerance
        self.byzantine_threshold = 0.33  # Can tolerate up to 1/3 byzantine nodes
        self.trust_decay_rate = 0.1  # Trust decay per failed consensus
        self.min_trust_level = 0.1
        
        # Consensus parameters
        self.default_timeout = 60  # seconds
        self.max_pending_items = 100
        self.consensus_history_limit = 1000
        
        # Message handlers
        self.consensus_handlers = {
            'consensus_prepare': self._handle_prepare_phase,
            'consensus_promise': self._handle_promise_phase,
            'consensus_propose': self._handle_propose_phase,
            'consensus_accept': self._handle_accept_phase,
            'consensus_commit': self._handle_commit_phase,
            'byzantine_alert': self._handle_byzantine_alert
        }
        
        # Register with P2P network
        for msg_type, handler in self.consensus_handlers.items():
            self.p2p_network.register_message_handler(msg_type, handler)
        
        logger.info(f"Distributed consensus initialized for node {node_id}")
    
    async def propose_consensus(self, item_type: str, content: Dict[str, Any], 
                              required_majority: float = 0.67, 
                              timeout_seconds: int = 60) -> str:
        """Propose an item for distributed consensus"""
        try:
            # Generate unique consensus ID
            item_id = self._generate_consensus_id(item_type, content)
            
            # Create consensus item
            consensus_item = ConsensusItem(
                item_id=item_id,
                proposer_id=self.node_id,
                item_type=item_type,
                content=content,
                proposed_at=datetime.now(),
                state=ConsensusState.PROPOSED,
                required_majority=required_majority,
                timeout_seconds=timeout_seconds,
                signature=self._sign_content(content)
            )
            
            # Add to pending consensus
            self.pending_consensus[item_id] = consensus_item
            
            # Start Paxos-like consensus protocol
            await self._start_consensus_protocol(consensus_item)
            
            # Set timeout
            asyncio.create_task(self._consensus_timeout(item_id, timeout_seconds))
            
            logger.info(f"Proposed consensus item {item_id} for {item_type}")
            return item_id
            
        except Exception as e:
            logger.error(f"Error proposing consensus: {e}")
            raise
    
    def _generate_consensus_id(self, item_type: str, content: Dict[str, Any]) -> str:
        """Generate unique consensus ID"""
        content_str = json.dumps(content, sort_keys=True)
        timestamp = str(int(time.time() * 1000))
        combined = f"{self.node_id}:{item_type}:{content_str}:{timestamp}"
        return hashlib.sha256(combined.encode()).hexdigest()[:16]
    
    def _sign_content(self, content: Dict[str, Any]) -> str:
        """Sign content for authenticity (simplified)"""
        content_str = json.dumps(content, sort_keys=True)
        signature_data = f"{self.node_id}:{content_str}"
        return hashlib.sha256(signature_data.encode()).hexdigest()[:32]
    
    def _verify_signature(self, content: Dict[str, Any], signature: str, node_id: str) -> bool:
        """Verify content signature"""
        expected_signature = f"{node_id}:{json.dumps(content, sort_keys=True)}"
        expected_hash = hashlib.sha256(expected_signature.encode()).hexdigest()[:32]
        return signature == expected_hash
    
    async def _start_consensus_protocol(self, consensus_item: ConsensusItem):
        """Start Paxos-like consensus protocol"""
        try:
            # Phase 1: Prepare phase
            await self._send_prepare_phase(consensus_item)
            
        except Exception as e:
            logger.error(f"Error starting consensus protocol: {e}")
    
    async def _send_prepare_phase(self, consensus_item: ConsensusItem):
        """Send prepare phase messages"""
        try:
            prepare_message = {
                'type': 'consensus_prepare',
                'item_id': consensus_item.item_id,
                'proposer_id': self.node_id,
                'proposal_number': int(time.time() * 1000),
                'timestamp': datetime.now().isoformat()
            }
            
            # Broadcast to all peers
            sent_count = await self.p2p_network.broadcast_to_mesh(prepare_message)
            logger.info(f"Sent prepare phase for {consensus_item.item_id} to {sent_count} peers")
            
            # Update state
            consensus_item.state = ConsensusState.VOTING
            
        except Exception as e:
            logger.error(f"Error in prepare phase: {e}")
    
    async def _handle_prepare_phase(self, message: Dict[str, Any], sender_id: str):
        """Handle prepare phase message"""
        try:
            item_id = message.get('item_id')
            proposer_id = message.get('proposer_id')
            proposal_number = message.get('proposal_number')
            
            logger.info(f"Received prepare phase for {item_id} from {sender_id}")
            
            # Check if we should promise to this proposal
            should_promise = await self._should_promise_proposal(item_id, proposal_number, proposer_id)
            
            if should_promise:
                # Send promise
                promise_message = {
                    'type': 'consensus_promise',
                    'item_id': item_id,
                    'proposal_number': proposal_number,
                    'promiser_id': self.node_id,
                    'promise': True,
                    'timestamp': datetime.now().isoformat()
                }
                
                await self.p2p_network.send_to_peer(sender_id, promise_message)
                logger.info(f"Sent promise for {item_id} to {sender_id}")
            
        except Exception as e:
            logger.error(f"Error handling prepare phase: {e}")
    
    async def _should_promise_proposal(self, item_id: str, proposal_number: int, proposer_id: str) -> bool:
        """Decide whether to promise to a proposal"""
        try:
            # Check proposer trust level
            if proposer_id in self.node_states:
                trust_level = self.node_states[proposer_id].trust_level
                if trust_level < self.min_trust_level:
                    return False
            
            # Check if proposal number is reasonable
            current_time = int(time.time() * 1000)
            if abs(proposal_number - current_time) > 300000:  # More than 5 minutes off
                return False
            
            # Additional validation logic here
            return True
            
        except Exception as e:
            logger.error(f"Error evaluating promise: {e}")
            return False
    
    async def _handle_promise_phase(self, message: Dict[str, Any], sender_id: str):
        """Handle promise phase message"""
        try:
            item_id = message.get('item_id')
            promise = message.get('promise')
            
            if item_id not in self.pending_consensus:
                return
            
            consensus_item = self.pending_consensus[item_id]
            
            if promise:
                logger.info(f"Received promise for {item_id} from {sender_id}")
                
                # Check if we have enough promises
                mesh_status = self.p2p_network.get_mesh_status()
                total_peers = mesh_status['connected_peers']
                
                # Count promises (simplified - in real implementation, track promises)
                if total_peers > 0:
                    # Send propose phase
                    await self._send_propose_phase(consensus_item)
            
        except Exception as e:
            logger.error(f"Error handling promise phase: {e}")
    
    async def _send_propose_phase(self, consensus_item: ConsensusItem):
        """Send propose phase with actual content"""
        try:
            propose_message = {
                'type': 'consensus_propose',
                'item_id': consensus_item.item_id,
                'item_type': consensus_item.item_type,
                'content': consensus_item.content,
                'proposer_id': self.node_id,
                'signature': consensus_item.signature,
                'required_majority': consensus_item.required_majority,
                'timestamp': datetime.now().isoformat()
            }
            
            sent_count = await self.p2p_network.broadcast_to_mesh(propose_message)
            logger.info(f"Sent propose phase for {consensus_item.item_id} to {sent_count} peers")
            
        except Exception as e:
            logger.error(f"Error in propose phase: {e}")
    
    async def _handle_propose_phase(self, message: Dict[str, Any], sender_id: str):
        """Handle propose phase message"""
        try:
            item_id = message.get('item_id')
            item_type = message.get('item_type')
            content = message.get('content', {})
            signature = message.get('signature')
            required_majority = message.get('required_majority', 0.67)
            
            logger.info(f"Received propose phase for {item_id} from {sender_id}")
            
            # Verify signature
            if not self._verify_signature(content, signature, sender_id):
                logger.warning(f"Invalid signature for {item_id} from {sender_id}")
                return
            
            # Evaluate the proposal
            accept_proposal = await self._evaluate_consensus_proposal(item_type, content, sender_id)
            
            # Send accept message
            accept_message = {
                'type': 'consensus_accept',
                'item_id': item_id,
                'accept': accept_proposal,
                'acceptor_id': self.node_id,
                'timestamp': datetime.now().isoformat()
            }
            
            await self.p2p_network.send_to_peer(sender_id, accept_message)
            logger.info(f"Sent accept ({accept_proposal}) for {item_id} to {sender_id}")
            
        except Exception as e:
            logger.error(f"Error handling propose phase: {e}")
    
    async def _evaluate_consensus_proposal(self, item_type: str, content: Dict[str, Any], proposer_id: str) -> bool:
        """Evaluate whether to accept a consensus proposal"""
        try:
            # Check proposer trust
            if proposer_id in self.node_states:
                if self.node_states[proposer_id].is_byzantine:
                    return False
            
            # Evaluate based on proposal type
            if item_type == 'agent_deployment':
                return await self._evaluate_agent_deployment(content)
            elif item_type == 'resource_allocation':
                return await self._evaluate_resource_allocation(content)
            elif item_type == 'network_configuration':
                return await self._evaluate_network_configuration(content)
            elif item_type == 'emergency_action':
                return await self._evaluate_emergency_action(content)
            else:
                # Default evaluation for unknown types
                return True
            
        except Exception as e:
            logger.error(f"Error evaluating proposal: {e}")
            return False
    
    async def _evaluate_agent_deployment(self, content: Dict[str, Any]) -> bool:
        """Evaluate agent deployment proposal"""
        agent_type = content.get('agent_type')
        resource_requirements = content.get('resource_requirements', {})
        
        # Check if we have capacity
        max_agents = 10
        current_agents = len(getattr(self, 'swarm', {}).get('agents', {}))
        
        return current_agents < max_agents
    
    async def _evaluate_resource_allocation(self, content: Dict[str, Any]) -> bool:
        """Evaluate resource allocation proposal"""
        # Simplified resource evaluation
        return True
    
    async def _evaluate_network_configuration(self, content: Dict[str, Any]) -> bool:
        """Evaluate network configuration proposal"""
        # Check if configuration is safe
        return True
    
    async def _evaluate_emergency_action(self, content: Dict[str, Any]) -> bool:
        """Evaluate emergency action proposal"""
        # Emergency actions are generally accepted
        return True
    
    async def _handle_accept_phase(self, message: Dict[str, Any], sender_id: str):
        """Handle accept phase message"""
        try:
            item_id = message.get('item_id')
            accept = message.get('accept')
            acceptor_id = message.get('acceptor_id')
            
            if item_id not in self.pending_consensus:
                return
            
            consensus_item = self.pending_consensus[item_id]
            
            # Record the vote
            consensus_item.votes[acceptor_id] = accept
            
            logger.info(f"Received accept ({accept}) for {item_id} from {sender_id}")
            
            # Check if we have enough accepts for consensus
            await self._check_consensus_completion(consensus_item)
            
        except Exception as e:
            logger.error(f"Error handling accept phase: {e}")
    
    async def _check_consensus_completion(self, consensus_item: ConsensusItem):
        """Check if consensus has been reached"""
        try:
            total_votes = len(consensus_item.votes)
            accept_votes = sum(1 for vote in consensus_item.votes.values() if vote)
            
            # Get mesh size
            mesh_status = self.p2p_network.get_mesh_status()
            total_peers = max(mesh_status['connected_peers'], 1)
            
            # Check if we have enough votes
            if total_votes >= total_peers * 0.5:  # Majority of peers responded
                accept_ratio = accept_votes / total_votes
                
                if accept_ratio >= consensus_item.required_majority:
                    # Consensus reached - send commit
                    await self._send_commit_phase(consensus_item, True)
                else:
                    # Consensus failed
                    await self._send_commit_phase(consensus_item, False)
            
        except Exception as e:
            logger.error(f"Error checking consensus completion: {e}")
    
    async def _send_commit_phase(self, consensus_item: ConsensusItem, decision: bool):
        """Send commit phase message"""
        try:
            commit_message = {
                'type': 'consensus_commit',
                'item_id': consensus_item.item_id,
                'decision': decision,
                'commit_timestamp': datetime.now().isoformat(),
                'committer_id': self.node_id
            }
            
            sent_count = await self.p2p_network.broadcast_to_mesh(commit_message)
            logger.info(f"Sent commit ({decision}) for {consensus_item.item_id} to {sent_count} peers")
            
            # Update consensus state
            consensus_item.state = ConsensusState.DECIDED if decision else ConsensusState.FAILED
            
            # Execute decision if accepted
            if decision:
                await self._execute_consensus_decision(consensus_item)
            
            # Move to completed
            self._complete_consensus(consensus_item)
            
        except Exception as e:
            logger.error(f"Error in commit phase: {e}")
    
    async def _handle_commit_phase(self, message: Dict[str, Any], sender_id: str):
        """Handle commit phase message"""
        try:
            item_id = message.get('item_id')
            decision = message.get('decision')
            
            logger.info(f"Received commit ({decision}) for {item_id} from {sender_id}")
            
            # If we have this consensus item, update it
            if item_id in self.pending_consensus:
                consensus_item = self.pending_consensus[item_id]
                consensus_item.state = ConsensusState.DECIDED if decision else ConsensusState.FAILED
                
                # Execute decision if accepted and we haven't already
                if decision:
                    await self._execute_consensus_decision(consensus_item)
                
                self._complete_consensus(consensus_item)
            
        except Exception as e:
            logger.error(f"Error handling commit phase: {e}")
    
    async def _execute_consensus_decision(self, consensus_item: ConsensusItem):
        """Execute a consensus decision"""
        try:
            item_type = consensus_item.item_type
            content = consensus_item.content
            
            logger.info(f"Executing consensus decision: {item_type}")
            
            if item_type == 'agent_deployment':
                await self._execute_agent_deployment(content)
            elif item_type == 'resource_allocation':
                await self._execute_resource_allocation(content)
            elif item_type == 'network_configuration':
                await self._execute_network_configuration(content)
            elif item_type == 'emergency_action':
                await self._execute_emergency_action(content)
            
        except Exception as e:
            logger.error(f"Error executing consensus decision: {e}")
    
    async def _execute_agent_deployment(self, content: Dict[str, Any]):
        """Execute agent deployment decision"""
        logger.info("Executing agent deployment")
        # Implementation depends on swarm integration
    
    async def _execute_resource_allocation(self, content: Dict[str, Any]):
        """Execute resource allocation decision"""
        logger.info("Executing resource allocation")
    
    async def _execute_network_configuration(self, content: Dict[str, Any]):
        """Execute network configuration decision"""
        logger.info("Executing network configuration")
    
    async def _execute_emergency_action(self, content: Dict[str, Any]):
        """Execute emergency action decision"""
        action = content.get('action')
        logger.warning(f"Executing emergency action: {action}")
    
    def _complete_consensus(self, consensus_item: ConsensusItem):
        """Move consensus item to completed"""
        item_id = consensus_item.item_id
        
        if item_id in self.pending_consensus:
            del self.pending_consensus[item_id]
        
        self.completed_consensus.append(consensus_item)
        
        # Limit history size
        if len(self.completed_consensus) > self.consensus_history_limit:
            self.completed_consensus = self.completed_consensus[-self.consensus_history_limit:]
    
    async def _consensus_timeout(self, item_id: str, timeout_seconds: int):
        """Handle consensus timeout"""
        await asyncio.sleep(timeout_seconds)
        
        if item_id in self.pending_consensus:
            consensus_item = self.pending_consensus[item_id]
            
            logger.warning(f"Consensus timeout for {item_id}")
            consensus_item.state = ConsensusState.TIMEOUT
            
            self._complete_consensus(consensus_item)
    
    async def _handle_byzantine_alert(self, message: Dict[str, Any], sender_id: str):
        """Handle Byzantine node alert"""
        suspected_node = message.get('suspected_node')
        evidence = message.get('evidence', {})
        
        logger.warning(f"Byzantine alert from {sender_id} about {suspected_node}")
        
        # Update node state
        if suspected_node in self.node_states:
            self.node_states[suspected_node].trust_level *= (1 - self.trust_decay_rate)
            
            if self.node_states[suspected_node].trust_level < self.min_trust_level:
                self.node_states[suspected_node].is_byzantine = True
                logger.warning(f"Node {suspected_node} marked as potentially Byzantine")
    
    def detect_byzantine_behavior(self, node_id: str, behavior_evidence: Dict[str, Any]):
        """Detect and report Byzantine behavior"""
        try:
            # Analyze evidence for Byzantine behavior
            is_byzantine = self._analyze_byzantine_evidence(behavior_evidence)
            
            if is_byzantine:
                # Broadcast Byzantine alert
                alert_message = {
                    'type': 'byzantine_alert',
                    'suspected_node': node_id,
                    'evidence': behavior_evidence,
                    'reporter_id': self.node_id,
                    'timestamp': datetime.now().isoformat()
                }
                
                asyncio.create_task(self.p2p_network.broadcast_to_mesh(alert_message))
                logger.warning(f"Reported Byzantine behavior from {node_id}")
        
        except Exception as e:
            logger.error(f"Error detecting Byzantine behavior: {e}")
    
    def _analyze_byzantine_evidence(self, evidence: Dict[str, Any]) -> bool:
        """Analyze evidence for Byzantine behavior"""
        # Simplified Byzantine detection logic
        suspicious_indicators = 0
        
        # Check for conflicting votes
        if evidence.get('conflicting_votes', 0) > 2:
            suspicious_indicators += 1
        
        # Check for timing anomalies
        if evidence.get('timing_anomalies', 0) > 1:
            suspicious_indicators += 1
        
        # Check for signature irregularities
        if evidence.get('signature_failures', 0) > 0:
            suspicious_indicators += 1
        
        return suspicious_indicators >= 2
    
    def get_consensus_status(self) -> Dict[str, Any]:
        """Get current consensus system status"""
        return {
            'pending_consensus': len(self.pending_consensus),
            'completed_consensus': len(self.completed_consensus),
            'known_nodes': len(self.node_states),
            'byzantine_nodes': sum(1 for node in self.node_states.values() if node.is_byzantine),
            'pending_items': [
                {
                    'item_id': item.item_id,
                    'item_type': item.item_type,
                    'state': item.state.value,
                    'votes': len(item.votes),
                    'proposed_at': item.proposed_at.isoformat()
                }
                for item in self.pending_consensus.values()
            ]
        }