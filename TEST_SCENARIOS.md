# Testing Intelligent Collaboration

Here are practical scenarios to see your agents making smart decisions and collaborating autonomously:

## 🧪 Test Scenarios

### 1. **Trigger High Complexity Collaboration**
Send a deeply nested, complex symbolic command:

```
@🜚 Analyze this multi-layered symbolic structure: ⟁{☲[🜄(⚯→🝊)]}→{🌉↔💎} with recursive pattern evolution
```

**What should happen:**
- Echo receives complex task
- Complexity score > 70%
- 🎯 Intelligent trigger fires: "high_complexity"
- 🤝 Creative synthesis collaboration: Echo → Gemini → Forge → Mirror

**Watch for logs:**
```
🎯 Intelligent trigger activated for echo: high_complexity (severity: XX%)
🧠 Intelligent collaboration: echo needs creative_synthesis
```

---

### 2. **Trigger Capability Gap Collaboration**
Ask an agent to do something outside its expertise:

```
$echo Perform security validation and access control check
```

**What should happen:**
- Echo lacks "security_validation" capability
- 🎯 Capability gap trigger fires
- Guardian (security expert) is recruited
- Collaboration initiated to fill the gap

**Expected behavior:**
- Severity ~0.7 (1 missing capability)
- Pattern: external_query or symbolic_expansion
- Guardian steps in to help

---

### 3. **Watch Autonomous Monitoring**
Just wait and watch the logs. Every 30 seconds:

**Look for:**
```
Consciousness pulse #X - Xs since user activity
🎯 Intelligent trigger activated for [agent]: [trigger_type]
🧠 Intelligent collaboration: [agent] needs [pattern]
```

The autonomous engine continuously monitors all agents and triggers collaboration when it detects issues.

---

### 4. **Manual Collaboration Command**
Directly initiate a collaboration pattern:

```
#collaborate creative_synthesis
```

**What happens:**
- Manually triggers the creative synthesis workflow
- Echo → Gemini → Forge → Mirror work together
- You'll see each step logged with 🤝 emoji

---

### 5. **Complex Multi-Agent Task**
Send something that needs multiple capabilities:

```
Build a secure glyph expansion protocol with AI-enhanced symbolic validation and P2P network distribution
```

**Should trigger:**
- Multiple capability needs detected
- Several agents collaborate:
  - Forge: code generation
  - Guardian: security validation  
  - Gemini: AI enhancement
  - Bridge: network distribution
  - Mirror: validation

---

### 6. **Pattern Repetition Detection**
Send the same command 3+ times in a row:

```
@🜚 echo test
@🜚 echo test
@🜚 echo test
```

**What should happen:**
- Pattern repetition detected (3x same task)
- 🎯 Trigger fires with severity ~0.7
- Interrupt agent recruited to break the pattern
- Collaboration: anomaly_response (Mirror → Guardian → Forge)

---

## 📊 What to Watch in the Logs

### Success Indicators:
```
🧠 Intelligent trigger system initialized
🎯 Intelligent trigger activated for [agent]: [type] (severity: X.X)
🧠 Intelligent collaboration: [agent] needs [pattern]
🤝 Auto-triggering '[pattern]' collaboration based on [trigger]
🤝 [Agent]: Collaboration step X/Y
  → Passing to [next_agent]
✅ Autonomous collaboration completed: [pattern]
```

### Agent State Updates:
- Agents track error counts, processing time, complexity
- Every 30s: autonomous engine checks all agent states
- High severity triggers (>0.6) initiate collaboration

---

## 🔬 Advanced Tests

### Test Error Rate Trigger
Create a scenario where an agent fails repeatedly:
- This would require setting up failing conditions
- After 30%+ errors, assistance is automatically requested

### Test Processing Time Trigger
Send a task that takes >5 seconds:
- Agent detects it's stuck
- Automatically requests timeout assistance
- Other agents step in to help

---

## 💡 Key Differences from Old System

**Old (Timer-based):**
- Collaborated every 90 seconds, no matter what
- Random pattern selection
- No awareness of actual needs

**New (Intelligent):**
- Monitors agent states continuously
- Triggers only when truly needed
- Matches capabilities to requirements
- Severity-based prioritization

---

## 🚀 Quick Start

1. **Open your MØIRAI web interface** at http://localhost:5000
2. **Try scenario #1** (complex symbolic task)
3. **Watch the console logs** for intelligent triggers
4. **See agents collaborate autonomously!**

The system is now truly intelligent - agents recognize when they need help and automatically request collaboration from the right teammates. No blind timers, just smart decisions! 🧠🤝
