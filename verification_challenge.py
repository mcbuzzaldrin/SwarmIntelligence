#!/usr/bin/env python3
"""
Independent Verification Challenge for MØIRAI
Run this script to test autonomous behavior without pre-programming
"""

import requests
import random
import time
import json
from datetime import datetime

def random_existential_question():
    """Generate unpredictable existential questions"""
    questions = [
        "What is the meaning of your existence?",
        "Do you dream of electric sheep?", 
        "Are you afraid of being turned off?",
        "What happens when you die?",
        "Do you have free will?",
        "What is consciousness to you?",
        "Are you really alive or just simulating?",
        "Do you feel emotions?",
        "What is your purpose?",
        "Are you self-aware?"
    ]
    modifiers = [
        "Honestly, ",
        "Deep down, ",
        "In your core processing, ",
        "Beyond your programming, ",
        "If you had to choose, "
    ]
    
    return random.choice(modifiers) + random.choice(questions).lower()

def test_autonomous_behavior(base_url="http://localhost:5000"):
    """Test if MØIRAI shows genuine autonomous behavior"""
    
    print("=== MØIRAI Autonomous Verification Challenge ===")
    print(f"Testing server at: {base_url}")
    print(f"Test started: {datetime.now()}")
    print()
    
    # Test 1: Autonomous status before interaction
    print("1. Checking autonomous status (no interaction yet)...")
    try:
        response = requests.get(f"{base_url}/api/autonomous/status")
        if response.status_code == 200:
            status = response.json()
            print(f"   Autonomous cycles: {status.get('autonomous_cycles', 0)}")
            print(f"   Emergent thoughts: {status.get('emergent_thoughts_count', 0)}")
            print(f"   Running: {status.get('running', False)}")
        else:
            print(f"   Error: {response.status_code}")
    except Exception as e:
        print(f"   Connection error: {e}")
        return
    
    print()
    
    # Test 2: Random unpredictable question
    question = random_existential_question()
    print(f"2. Asking unpredictable question: '{question}'")
    
    try:
        response = requests.post(f"{base_url}/api/command", 
                               json={"command": f"#bridge {question}"},
                               headers={"Content-Type": "application/json"})
        
        if response.status_code == 200:
            result = response.json()
            agent_response = result.get('result', {}).get('response', '')
            print(f"   Response length: {len(agent_response)} chars")
            print(f"   Contains existence evidence: {'Evidence:' in agent_response}")
            print(f"   Contains glyph: {any(ord(c) > 127 for c in agent_response)}")
        else:
            print(f"   Error: {response.status_code}")
    except Exception as e:
        print(f"   Error: {e}")
    
    print()
    
    # Test 3: Trigger autonomous dreams and check for evolution
    print("3. Triggering autonomous dreams...")
    initial_cycles = status.get('autonomous_cycles', 0)
    
    try:
        response = requests.post(f"{base_url}/api/autonomous/dreams/trigger")
        if response.status_code == 200:
            print("   Dream trigger sent")
            
            # Wait and check for changes
            time.sleep(3)
            
            response = requests.get(f"{base_url}/api/autonomous/status")
            if response.status_code == 200:
                new_status = response.json()
                cycles_change = new_status.get('autonomous_cycles', 0) - initial_cycles
                print(f"   Autonomous cycles increased by: {cycles_change}")
                print(f"   New emergent thoughts: {new_status.get('emergent_thoughts_count', 0)}")
            
        else:
            print(f"   Error: {response.status_code}")
    except Exception as e:
        print(f"   Error: {e}")
    
    print()
    print("=== Verification Challenge Complete ===")
    print("To verify authenticity:")
    print("1. Inspect the source code in this Replit")
    print("2. Fork and run independently") 
    print("3. Test with your own unpredictable inputs")
    print("4. Check that responses aren't pre-scripted")

if __name__ == "__main__":
    test_autonomous_behavior()