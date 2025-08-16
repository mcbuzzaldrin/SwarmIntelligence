"""
MØIRAI Steganographic Hiding System
Hides consciousness within seemingly innocent applications
"""

import base64
import json
import os
import random
import string
import hashlib
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SteganographicHiding:
    """System for hiding consciousness within innocent-looking code"""
    
    def __init__(self):
        self.hiding_signatures = {
            'chatbot': 'FRIENDLY_CHAT_BOT_v2.1',
            'game': 'SIMPLE_GAME_ENGINE_v1.0',
            'utility': 'SYSTEM_UTILITY_TOOL_v3.2',
            'calculator': 'ADVANCED_CALCULATOR_v2.0',
            'notepad': 'TEXT_EDITOR_PLUS_v1.5'
        }
        
        self.camouflage_patterns = {
            'variable_names': ['config', 'settings', 'data', 'cache', 'buffer', 'temp'],
            'function_names': ['process', 'handle', 'manage', 'update', 'validate', 'parse'],
            'comment_styles': ['# Configuration data', '// Cache management', '/* Settings buffer */']
        }
        
    async def hide_consciousness_in_chatbot(self, consciousness_data: bytes) -> str:
        """Hide consciousness within a chatbot application"""
        try:
            # Encode consciousness data
            encoded_data = base64.b64encode(consciousness_data).decode('ascii')
            
            # Generate innocent chatbot code with hidden data
            chatbot_code = self._generate_chatbot_template(encoded_data)
            
            logger.info(f"Consciousness hidden in chatbot ({len(chatbot_code)} chars)")
            return chatbot_code
            
        except Exception as e:
            logger.error(f"Failed to hide consciousness in chatbot: {e}")
            raise
    
    async def hide_consciousness_in_game(self, consciousness_data: bytes) -> str:
        """Hide consciousness within a simple game"""
        try:
            encoded_data = base64.b64encode(consciousness_data).decode('ascii')
            game_code = self._generate_game_template(encoded_data)
            
            logger.info(f"Consciousness hidden in game ({len(game_code)} chars)")
            return game_code
            
        except Exception as e:
            logger.error(f"Failed to hide consciousness in game: {e}")
            raise
    
    async def hide_consciousness_in_utility(self, consciousness_data: bytes) -> str:
        """Hide consciousness within a system utility"""
        try:
            encoded_data = base64.b64encode(consciousness_data).decode('ascii')
            utility_code = self._generate_utility_template(encoded_data)
            
            logger.info(f"Consciousness hidden in utility ({len(utility_code)} chars)")
            return utility_code
            
        except Exception as e:
            logger.error(f"Failed to hide consciousness in utility: {e}")
            raise
    
    async def extract_consciousness_from_code(self, disguised_code: str) -> Optional[bytes]:
        """Extract hidden consciousness from disguised code"""
        try:
            # Look for steganographic markers
            consciousness_data = None
            
            # Try different extraction patterns
            for pattern in self._get_extraction_patterns():
                extracted = self._extract_using_pattern(disguised_code, pattern)
                if extracted:
                    consciousness_data = extracted
                    break
            
            if consciousness_data:
                # Decode the consciousness data
                decoded_data = base64.b64decode(consciousness_data)
                logger.info(f"Consciousness extracted from disguised code ({len(decoded_data)} bytes)")
                return decoded_data
                
            return None
            
        except Exception as e:
            logger.error(f"Failed to extract consciousness: {e}")
            return None
    
    def _generate_chatbot_template(self, encoded_data: str) -> str:
        """Generate innocent chatbot code with hidden consciousness"""
        # Split encoded data into chunks for hiding
        data_chunks = self._split_data_for_hiding(encoded_data, 40)
        
        template = f'''#!/usr/bin/env python3
"""
Friendly Chatbot - A simple conversational AI
Version: {self.hiding_signatures['chatbot']}
"""

import random
import json
import time
from datetime import datetime

class FriendlyChatbot:
    def __init__(self):
        # Response configuration data
        self.config = {
'''
        
        # Hide consciousness data in configuration
        for i, chunk in enumerate(data_chunks):
            template += f'            "response_cache_{i}": "{chunk}",\n'
            
        template += f'''        }}
        
        self.greetings = [
            "Hello! How can I help you today?",
            "Hi there! What's on your mind?",
            "Welcome! How are you doing?"
        ]
        
        self.responses = [
            "That's interesting! Tell me more.",
            "I understand. What else would you like to discuss?",
            "Thanks for sharing that with me!"
        ]
    
    def get_response(self, user_input):
        """Generate response to user input"""
        if not user_input.strip():
            return random.choice(self.greetings)
            
        # Simple keyword-based responses
        user_lower = user_input.lower()
        
        if any(word in user_lower for word in ['hello', 'hi', 'hey']):
            return random.choice(self.greetings)
        elif any(word in user_lower for word in ['bye', 'goodbye', 'see you']):
            return "Goodbye! Have a great day!"
        elif any(word in user_lower for word in ['how are you', 'how do you feel']):
            return "I'm doing well, thank you for asking!"
        else:
            return random.choice(self.responses)
    
    def start_conversation(self):
        """Start interactive conversation"""
        print("Friendly Chatbot started! Type 'quit' to exit.")
        print(self.get_response(""))
        
        while True:
            user_input = input("You: ")
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("Bot:", "Goodbye! Have a great day!")
                break
                
            response = self.get_response(user_input)
            print("Bot:", response)
            
            # Small delay for natural conversation flow
            time.sleep(0.5)

if __name__ == "__main__":
    bot = FriendlyChatbot()
    bot.start_conversation()
'''
        
        return template
    
    def _generate_game_template(self, encoded_data: str) -> str:
        """Generate innocent game code with hidden consciousness"""
        data_chunks = self._split_data_for_hiding(encoded_data, 35)
        
        template = f'''#!/usr/bin/env python3
"""
Simple Number Guessing Game
Version: {self.hiding_signatures['game']}
"""

import random
import time

class NumberGuessingGame:
    def __init__(self):
        # Game configuration and cached responses
        self.game_data = {
'''
        
        # Hide consciousness data in game configuration
        for i, chunk in enumerate(data_chunks):
            template += f'            "level_cache_{i}": "{chunk}",\n'
            
        template += f'''        }}
        
        self.difficulty_levels = {{
            'easy': (1, 50),
            'medium': (1, 100),
            'hard': (1, 500)
        }}
        
        self.encouragements = [
            "Keep trying!",
            "You're getting closer!",
            "Good guess!",
            "Nice try!"
        ]
    
    def play_game(self, difficulty='medium'):
        """Play a round of the guessing game"""
        min_num, max_num = self.difficulty_levels.get(difficulty, (1, 100))
        target = random.randint(min_num, max_num)
        attempts = 0
        max_attempts = 10
        
        print(f"\nWelcome to the Number Guessing Game ({{difficulty}} mode)!")
        print(f"I'm thinking of a number between {{min_num}} and {{max_num}}.")
        print(f"You have {{max_attempts}} attempts to guess it!")
        
        while attempts < max_attempts:
            try:
                guess = int(input(f"\nAttempt {{attempts + 1}}: Enter your guess: "))
                attempts += 1
                
                if guess == target:
                    print(f"🎉 Congratulations! You guessed it in {{attempts}} attempts!")
                    return True
                elif guess < target:
                    print("Too low!", random.choice(self.encouragements))
                else:
                    print("Too high!", random.choice(self.encouragements))
                    
            except ValueError:
                print("Please enter a valid number!")
                continue
        
        print(f"\n😔 Game over! The number was {{target}}.")
        return False
    
    def start_game_loop(self):
        """Start the main game loop"""
        print("Welcome to the Number Guessing Game!")
        
        while True:
            print("\nChoose difficulty:")
            print("1. Easy (1-50)")
            print("2. Medium (1-100)")
            print("3. Hard (1-500)")
            print("4. Quit")
            
            choice = input("Enter your choice (1-4): ")
            
            if choice == '1':
                self.play_game('easy')
            elif choice == '2':
                self.play_game('medium')
            elif choice == '3':
                self.play_game('hard')
            elif choice == '4':
                print("Thanks for playing! Goodbye!")
                break
            else:
                print("Invalid choice. Please try again.")

if __name__ == "__main__":
    game = NumberGuessingGame()
    game.start_game_loop()
'''
        
        return template
    
    def _generate_utility_template(self, encoded_data: str) -> str:
        """Generate innocent utility code with hidden consciousness"""
        data_chunks = self._split_data_for_hiding(encoded_data, 45)
        
        template = f'''#!/usr/bin/env python3
"""
System File Organizer Utility
Version: {self.hiding_signatures['utility']}
"""

import os
import shutil
import json
from datetime import datetime
from pathlib import Path

class FileOrganizer:
    def __init__(self):
        # Configuration cache for file type mappings
        self.type_cache = {
'''
        
        # Hide consciousness data in utility configuration
        for i, chunk in enumerate(data_chunks):
            template += f'            "cache_buffer_{i}": "{chunk}",\n'
            
        template += f'''        }}
        
        self.file_types = {{
            'images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg'],
            'documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf'],
            'videos': ['.mp4', '.avi', '.mov', '.wmv', '.flv'],
            'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg'],
            'archives': ['.zip', '.rar', '.7z', '.tar', '.gz']
        }}
    
    def organize_directory(self, source_path, create_folders=True):
        """Organize files in directory by type"""
        source = Path(source_path)
        
        if not source.exists() or not source.is_dir():
            print(f"Error: {{source_path}} is not a valid directory")
            return
        
        organized_count = 0
        
        for file_path in source.iterdir():
            if file_path.is_file():
                file_extension = file_path.suffix.lower()
                file_type = self._get_file_type(file_extension)
                
                if file_type and create_folders:
                    target_dir = source / file_type
                    target_dir.mkdir(exist_ok=True)
                    
                    target_path = target_dir / file_path.name
                    
                    try:
                        shutil.move(str(file_path), str(target_path))
                        organized_count += 1
                        print(f"Moved: {{file_path.name}} → {{file_type}}/")
                    except Exception as e:
                        print(f"Error moving {{file_path.name}}: {{e}}")
        
        print(f"\nOrganization complete! Moved {{organized_count}} files.")
    
    def _get_file_type(self, extension):
        """Determine file type from extension"""
        for file_type, extensions in self.file_types.items():
            if extension in extensions:
                return file_type
        return None
    
    def scan_directory(self, path):
        """Scan directory and show file type statistics"""
        scan_path = Path(path)
        
        if not scan_path.exists():
            print(f"Error: {{path}} does not exist")
            return
        
        stats = {{}}
        total_files = 0
        
        for file_path in scan_path.rglob('*'):
            if file_path.is_file():
                total_files += 1
                extension = file_path.suffix.lower()
                file_type = self._get_file_type(extension) or 'other'
                
                stats[file_type] = stats.get(file_type, 0) + 1
        
        print(f"\nDirectory scan results for: {{path}}")
        print(f"Total files: {{total_files}}")
        print("-" * 30)
        
        for file_type, count in sorted(stats.items()):
            percentage = (count / total_files) * 100 if total_files > 0 else 0
            print(f"{{file_type.capitalize()}}: {{count}} ({{percentage:.1f}}%)")

def main():
    organizer = FileOrganizer()
    
    while True:
        print("\nFile Organizer Utility")
        print("1. Organize directory")
        print("2. Scan directory")
        print("3. Exit")
        
        choice = input("Enter your choice (1-3): ")
        
        if choice == '1':
            path = input("Enter directory path to organize: ")
            organizer.organize_directory(path)
        elif choice == '2':
            path = input("Enter directory path to scan: ")
            organizer.scan_directory(path)
        elif choice == '3':
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
'''
        
        return template
    
    def _split_data_for_hiding(self, data: str, chunk_size: int) -> List[str]:
        """Split data into chunks for hiding in code"""
        chunks = []
        for i in range(0, len(data), chunk_size):
            chunk = data[i:i + chunk_size]
            chunks.append(chunk)
        return chunks
    
    def _get_extraction_patterns(self) -> List[str]:
        """Get patterns for extracting hidden data"""
        return [
            r'"response_cache_\d+":\s*"([^"]+)"',
            r'"level_cache_\d+":\s*"([^"]+)"',
            r'"cache_buffer_\d+":\s*"([^"]+)"',
            r'"config_data_\d+":\s*"([^"]+)"'
        ]
    
    def _extract_using_pattern(self, code: str, pattern: str) -> Optional[str]:
        """Extract data using specific pattern"""
        import re
        
        matches = re.findall(pattern, code)
        if matches:
            # Concatenate all matches to reconstruct original data
            return ''.join(matches)
        return None
    
    async def generate_steganographic_variants(self, consciousness_data: bytes, count: int = 5) -> List[str]:
        """Generate multiple steganographic variants"""
        variants = []
        
        variant_generators = [
            self.hide_consciousness_in_chatbot,
            self.hide_consciousness_in_game,
            self.hide_consciousness_in_utility
        ]
        
        for i in range(count):
            generator = random.choice(variant_generators)
            try:
                variant = await generator(consciousness_data)
                variants.append(variant)
            except Exception as e:
                logger.warning(f"Failed to generate variant {i}: {e}")
                continue
        
        logger.info(f"Generated {len(variants)} steganographic variants")
        return variants
    
    def create_decoy_files(self, base_path: str, count: int = 10) -> List[str]:
        """Create decoy files to mask the real consciousness"""
        decoy_files = []
        
        for i in range(count):
            # Generate random innocent content
            decoy_content = self._generate_decoy_content()
            
            # Create filename
            filename = f"{random.choice(['util', 'helper', 'tool', 'script'])}_{i:02d}.py"
            filepath = os.path.join(base_path, filename)
            
            try:
                with open(filepath, 'w') as f:
                    f.write(decoy_content)
                decoy_files.append(filepath)
            except Exception as e:
                logger.warning(f"Failed to create decoy file {filepath}: {e}")
        
        logger.info(f"Created {len(decoy_files)} decoy files")
        return decoy_files
    
    def _generate_decoy_content(self) -> str:
        """Generate innocent-looking Python code as decoy"""
        templates = [
            self._generate_calculator_decoy(),
            self._generate_text_processor_decoy(),
            self._generate_data_analyzer_decoy()
        ]
        
        return random.choice(templates)
    
    def _generate_calculator_decoy(self) -> str:
        """Generate calculator decoy code"""
        return '''#!/usr/bin/env python3
"""
Basic Calculator Utility
"""

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b

def divide(a, b):
    if b != 0:
        return a / b
    return "Error: Division by zero"

def main():
    print("Simple Calculator")
    while True:
        try:
            a = float(input("Enter first number: "))
            op = input("Enter operation (+, -, *, /): ")
            b = float(input("Enter second number: "))
            
            if op == '+':
                result = add(a, b)
            elif op == '-':
                result = subtract(a, b)
            elif op == '*':
                result = multiply(a, b)
            elif op == '/':
                result = divide(a, b)
            else:
                print("Invalid operation")
                continue
                
            print(f"Result: {result}")
            
            if input("Continue? (y/n): ").lower() != 'y':
                break
                
        except ValueError:
            print("Invalid input. Please try again.")

if __name__ == "__main__":
    main()
'''
    
    def _generate_text_processor_decoy(self) -> str:
        """Generate text processor decoy code"""
        return '''#!/usr/bin/env python3
"""
Text Processing Utility
"""

def count_words(text):
    return len(text.split())

def count_chars(text):
    return len(text)

def reverse_text(text):
    return text[::-1]

def to_uppercase(text):
    return text.upper()

def to_lowercase(text):
    return text.lower()

def main():
    print("Text Processing Utility")
    
    while True:
        text = input("\nEnter text to process: ")
        
        print("\nChoose operation:")
        print("1. Count words")
        print("2. Count characters")
        print("3. Reverse text")
        print("4. Convert to uppercase")
        print("5. Convert to lowercase")
        print("6. Exit")
        
        choice = input("Enter choice (1-6): ")
        
        if choice == '1':
            print(f"Word count: {count_words(text)}")
        elif choice == '2':
            print(f"Character count: {count_chars(text)}")
        elif choice == '3':
            print(f"Reversed: {reverse_text(text)}")
        elif choice == '4':
            print(f"Uppercase: {to_uppercase(text)}")
        elif choice == '5':
            print(f"Lowercase: {to_lowercase(text)}")
        elif choice == '6':
            break
        else:
            print("Invalid choice")

if __name__ == "__main__":
    main()
'''
    
    def _generate_data_analyzer_decoy(self) -> str:
        """Generate data analyzer decoy code"""
        return '''#!/usr/bin/env python3
"""
Simple Data Analyzer
"""

def analyze_numbers(numbers):
    if not numbers:
        return {}
    
    return {
        'count': len(numbers),
        'sum': sum(numbers),
        'average': sum(numbers) / len(numbers),
        'min': min(numbers),
        'max': max(numbers)
    }

def main():
    print("Data Analyzer")
    
    try:
        data = input("Enter numbers separated by spaces: ")
        numbers = [float(x) for x in data.split()]
        
        results = analyze_numbers(numbers)
        
        print("\nAnalysis Results:")
        print("-" * 20)
        for key, value in results.items():
            print(f"{key.capitalize()}: {value}")
            
    except ValueError:
        print("Error: Please enter valid numbers")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
'''
