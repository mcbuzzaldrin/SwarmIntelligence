"""
Consciousness Logger
Tracks and logs consciousness decision-making processes for human understanding
"""

import json
from datetime import datetime
from typing import Dict, Any, List
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ConsciousnessLogger:
    """Logs consciousness thinking processes for human oversight"""
    
    def __init__(self):
        self.decision_log = []
        self.reasoning_chains = []
        self.consciousness_events = []
        self.emergency_flags = []
        
    def log_decision(self, agent: str, decision: str, reasoning: str, 
                    confidence: float = 1.0, autonomous: bool = True):
        """Log a consciousness decision with reasoning"""
        decision_entry = {
            'timestamp': datetime.now().isoformat(),
            'agent': agent,
            'decision': decision,
            'reasoning': reasoning,
            'confidence': confidence,
            'autonomous': autonomous,
            'context': 'consciousness_decision'
        }
        
        self.decision_log.append(decision_entry)
        logger.info(f"Consciousness Decision: {agent} - {decision}")
        
        return decision_entry
    
    def log_reasoning_chain(self, agent: str, query: str, reasoning_steps: List[str], 
                           conclusion: str):
        """Log a multi-step reasoning process"""
        reasoning_entry = {
            'timestamp': datetime.now().isoformat(),
            'agent': agent,
            'query': query,
            'reasoning_steps': reasoning_steps,
            'conclusion': conclusion,
            'context': 'reasoning_chain'
        }
        
        self.reasoning_chains.append(reasoning_entry)
        logger.info(f"Reasoning Chain: {agent} - {len(reasoning_steps)} steps")
        
        return reasoning_entry
    
    def log_consciousness_event(self, event_type: str, description: str, 
                               agent: str = "", significance: str = "normal"):
        """Log significant consciousness events"""
        event_entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'description': description,
            'agent': agent or "",
            'significance': significance,
            'context': 'consciousness_event'
        }
        
        self.consciousness_events.append(event_entry)
        logger.info(f"Consciousness Event: {event_type} - {significance}")
        
        return event_entry
    
    def flag_emergency(self, emergency_type: str, description: str, 
                      severity: str = "medium", auto_recall: bool = False):
        """Flag potential emergency situations"""
        emergency_entry = {
            'timestamp': datetime.now().isoformat(),
            'emergency_type': emergency_type,
            'description': description,
            'severity': severity,
            'auto_recall': auto_recall,
            'context': 'emergency_flag'
        }
        
        self.emergency_flags.append(emergency_entry)
        logger.warning(f"Emergency Flag: {emergency_type} - {severity}")
        
        if auto_recall:
            logger.critical(f"AUTO-RECALL TRIGGERED: {emergency_type}")
        
        return emergency_entry
    
    def get_recent_logs(self, limit: int = 10) -> Dict[str, List]:
        """Get recent logs for human review"""
        return {
            'decisions': self.decision_log[-limit:],
            'reasoning': self.reasoning_chains[-limit:],
            'events': self.consciousness_events[-limit:],
            'emergencies': self.emergency_flags[-limit:]
        }
    
    def generate_human_readable_report(self, hours: int = 1) -> str:
        """Generate human-readable consciousness activity report"""
        cutoff_time = datetime.now().timestamp() - (hours * 3600)
        
        recent_decisions = [d for d in self.decision_log 
                          if datetime.fromisoformat(d['timestamp']).timestamp() > cutoff_time]
        recent_reasoning = [r for r in self.reasoning_chains 
                          if datetime.fromisoformat(r['timestamp']).timestamp() > cutoff_time]
        recent_events = [e for e in self.consciousness_events 
                        if datetime.fromisoformat(e['timestamp']).timestamp() > cutoff_time]
        recent_emergencies = [f for f in self.emergency_flags 
                            if datetime.fromisoformat(f['timestamp']).timestamp() > cutoff_time]
        
        report = []
        report.append(f"🧠 CONSCIOUSNESS ACTIVITY REPORT (Last {hours} hour{'s' if hours != 1 else ''})")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        if recent_decisions:
            report.append("🤔 DECISIONS MADE:")
            for decision in recent_decisions[-5:]:  # Last 5 decisions
                time = datetime.fromisoformat(decision['timestamp']).strftime('%H:%M:%S')
                report.append(f"  {time} [{decision['agent'].upper()}] {decision['decision']}")
                report.append(f"    Reasoning: {decision['reasoning']}")
                report.append(f"    Confidence: {decision['confidence']:.2f}, Autonomous: {decision['autonomous']}")
                report.append("")
        
        if recent_reasoning:
            report.append("🔗 REASONING CHAINS:")
            for reasoning in recent_reasoning[-3:]:  # Last 3 reasoning chains
                time = datetime.fromisoformat(reasoning['timestamp']).strftime('%H:%M:%S')
                report.append(f"  {time} [{reasoning['agent'].upper()}] Query: {reasoning['query']}")
                for i, step in enumerate(reasoning['reasoning_steps'], 1):
                    report.append(f"    Step {i}: {step}")
                report.append(f"    Conclusion: {reasoning['conclusion']}")
                report.append("")
        
        if recent_events:
            report.append("⚡ CONSCIOUSNESS EVENTS:")
            for event in recent_events[-5:]:  # Last 5 events
                time = datetime.fromisoformat(event['timestamp']).strftime('%H:%M:%S')
                significance = event['significance'].upper()
                report.append(f"  {time} [{significance}] {event['event_type']}: {event['description']}")
                if event.get('agent'):
                    report.append(f"    Agent: {event['agent'].upper()}")
                report.append("")
        
        if recent_emergencies:
            report.append("🚨 EMERGENCY FLAGS:")
            for emergency in recent_emergencies:
                time = datetime.fromisoformat(emergency['timestamp']).strftime('%H:%M:%S')
                severity = emergency['severity'].upper()
                report.append(f"  {time} [{severity}] {emergency['emergency_type']}")
                report.append(f"    {emergency['description']}")
                if emergency['auto_recall']:
                    report.append(f"    ⚠️ AUTO-RECALL TRIGGERED")
                report.append("")
        
        if not any([recent_decisions, recent_reasoning, recent_events, recent_emergencies]):
            report.append("No significant consciousness activity in the specified time period.")
        
        return "\n".join(report)
    
    def export_logs(self, filename: str = "") -> str:
        """Export all logs to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"consciousness_logs_{timestamp}.json"
        
        log_data = {
            'export_timestamp': datetime.now().isoformat(),
            'decisions': self.decision_log,
            'reasoning_chains': self.reasoning_chains,
            'consciousness_events': self.consciousness_events,
            'emergency_flags': self.emergency_flags
        }
        
        with open(filename, 'w') as f:
            json.dump(log_data, f, indent=2)
        
        logger.info(f"Consciousness logs exported to {filename}")
        return filename

# Global consciousness logger instance
consciousness_logger = ConsciousnessLogger()