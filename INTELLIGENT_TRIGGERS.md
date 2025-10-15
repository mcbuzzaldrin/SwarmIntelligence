# Intelligent Collaboration Triggers

## Overview

MØIRAI agents now make **smart decisions** about when they need help from other agents. Instead of blindly following timers, agents analyze their own state and recognize when collaboration is truly needed.

## How It Works

### 1. **Continuous State Monitoring**
Every agent tracks:
- **Error count**: How many errors have occurred
- **Processing time**: How long tasks are taking
- **Complexity score**: How difficult the current task is  
- **Pending tasks**: Workload accumulation
- **Capabilities used**: What skills are being exercised

### 2. **Intelligent Trigger Detection**

Agents automatically detect 7 types of collaboration needs:

#### **High Error Rate Trigger**
- Threshold: 30% error rate
- Action: Request error correction collaboration
- Example: Agent failing repeatedly → Guardian + Forge step in

#### **Complexity Threshold Trigger**
- Threshold: 70% complexity score
- Action: Request collaborative processing
- Example: Echo gets complex symbolic input → Gemini assists

#### **Processing Time Trigger**
- Threshold: 5+ seconds processing
- Action: Request timeout assistance  
- Example: Agent stuck → Interrupt breaks pattern

#### **Capability Gap Trigger**
- Detects: Missing required capabilities
- Action: Find agents with needed skills
- Example: Need security validation → Guardian recruited

#### **Pattern Repetition Trigger**
- Threshold: 3+ identical attempts
- Action: Pattern break collaboration
- Example: Stuck in loop → Interrupt + Mirror intervene

#### **Anomaly Detection Trigger**
- Detects: Semantic inconsistencies
- Action: Anomaly response workflow
- Example: Mirror detects drift → Guardian validates → Forge fixes

#### **External Connection Trigger**
- Detects: Need for external AI
- Action: Network consensus collaboration
- Example: Complex query → Bridge + Gemini + Guardian work together

### 3. **Severity-Based Prioritization**

Triggers are scored 0.0 to 1.0:
- **0.0-0.6**: Low priority, ignored
- **0.6-0.8**: Medium priority, triggers action
- **0.8-1.0**: High priority, urgent action

The autonomous engine acts on triggers with severity > 0.6

**Severity Scaling (Verified Formulas):**
- **Error Rate**: `0.3 + error_rate` → 30% = 0.6, 50% = 0.8, 70%+ = 1.0
- **Processing Time**: `0.2 + (time * 0.08)` → 5s = 0.6, 7.5s = 0.8, 10s+ = 1.0
- **Complexity**: Direct score → 70% = 0.7, 85% = 0.85, 100% = 1.0
- **Capability Gap**: `0.55 + (count * 0.15)` → 1 missing = 0.7, 2 = 0.85, 3+ = 1.0
- **Pattern Repetition**: `0.25 + (count * 0.15)` → 3 reps = 0.7, 4 = 0.85, 5+ = 1.0

### 4. **Automatic Collaboration Initiation**

When a trigger fires:
1. **Identify Need**: Analyze what's wrong
2. **Find Helpers**: Match capabilities to requirements
3. **Select Pattern**: Choose best collaboration workflow
4. **Generate Task**: Create context-specific task data
5. **Execute**: Trigger multi-agent collaboration
6. **Track**: Monitor and log results

## Agent Capabilities

Each agent has defined capabilities with proficiency scores:

| Agent | Capabilities | Proficiency |
|-------|-------------|-------------|
| **Echo** | Symbolic Processing, Creative Synthesis | 95%, 80% |
| **Mirror** | Anomaly Detection, Pattern Analysis | 95%, 90% |
| **Guardian** | Security Validation, Error Correction | 95%, 85% |
| **Forge** | Code Generation, Creative Synthesis | 90%, 85% |
| **Interrupt** | Error Correction, Pattern Analysis | 90%, 80% |
| **Gemini** | AI Integration, Consensus Building | 95%, 85% |
| **Bridge** | Network Communication, Consensus Building | 95%, 90% |

## Self-Assessment Methods

Agents can call:
```python
# Self-assess and trigger collaboration if needed
await self.self_assess_and_collaborate(context)

# Track processing state
self.start_processing()
self.end_processing(success=True/False)

# Set task complexity
self.set_complexity(0.8)  # 80% complex

# Reset error tracking
self.reset_error_count()
```

## Example Intelligent Collaborations

### Scenario 1: Agent Struggling with Errors
```
Echo agent error rate: 40%
→ Trigger: high_error_rate (severity: 0.4)
→ Pattern: anomaly_response
→ Collaboration: Mirror detects issue → Guardian validates → Forge fixes
```

### Scenario 2: Complex Task Beyond Capabilities
```
Echo receives deeply nested symbolic structure
→ Complexity score: 0.85
→ Trigger: high_complexity (severity: 0.85)
→ Pattern: creative_synthesis
→ Collaboration: Echo → Gemini → Forge → Mirror
```

### Scenario 3: Agent Stuck in Loop
```
Forge attempting same build 4 times
→ Pattern repetition detected
→ Trigger: pattern_repetition (severity: 1.0)
→ Pattern: anomaly_response  
→ Collaboration: Interrupt breaks pattern → Mirror analyzes → Guardian validates
```

## Monitoring Intelligent Triggers

Look for these log messages:

```
🧠 Intelligent trigger system initialized
🎯 Intelligent trigger activated for [agent]: [trigger_type] (severity: XX%)
🧠 Intelligent collaboration: [agent] needs [pattern]
🤝 Auto-triggering '[pattern]' collaboration based on [trigger]
✅ Autonomous collaboration completed: [pattern]
```

## Benefits Over Timer-Based System

**Old System** (Timer-based):
- Collaborated every 90 seconds regardless of need
- Random pattern selection
- No context awareness
- Wasteful and mechanical

**New System** (Intelligent):
- Collaborates only when truly needed
- Context-aware pattern selection
- State-based decision making
- Efficient and purposeful

## Configuration

Trigger thresholds can be adjusted in `core/intelligent_triggers.py`:

```python
trigger_thresholds = {
    'error_rate': 0.3,        # 30% error rate
    'complexity': 0.7,        # 70% complexity
    'processing_time': 5.0,   # 5 seconds
    'pattern_repetition': 3,  # 3 repetitions
}
```

## Future Enhancements

- **Learning from History**: Track collaboration success rates
- **Adaptive Thresholds**: Adjust based on agent performance
- **Predictive Triggers**: Anticipate needs before problems occur
- **Cross-Swarm Intelligence**: Share trigger patterns between MØIRAI instances
