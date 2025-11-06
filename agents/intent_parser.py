"""
Intent Parser Agent

Extracts action, priority, and due date from natural language input using LLM.
"""

import os
import json
from typing import Optional
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env file
load_dotenv()


class IntentParserAgent:
    """Parses user input to extract task information using Gemini LLM."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Intent Parser Agent with Gemini API.
        
        Args:
            api_key: Gemini API key. If not provided, will try to get from .env file or GEMINI_API_KEY env var.
        """
        # Get API key from parameter, .env file, or environment variable
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        
        if not self.api_key:
            raise ValueError(
                "Gemini API key is required. "
                "Please set GEMINI_API_KEY in .env file, environment variable, or pass api_key parameter."
            )
        
        # Configure Gemini API
        genai.configure(api_key=self.api_key)
        
        # Try to find an available model
        self.model = None
        self.model_name = None
        
        # Preferred model patterns (in order of preference)
        preferred_patterns = [
            'gemini-2.5-flash',  # Latest stable flash
            'gemini-2.5-pro',    # Latest stable pro
            'gemini-2.0-flash',  # Stable 2.0 flash
            'gemini-flash-latest',  # Latest flash alias
            'gemini-pro-latest',    # Latest pro alias
        ]
        
        # Try to list available models first
        try:
            available_models = [m.name for m in genai.list_models() 
                               if 'generateContent' in m.supported_generation_methods]
            print(f"Available models: {available_models}")
            
            # Try to find a matching model from preferred patterns
            for pattern in preferred_patterns:
                # Look for models that match the pattern
                for available in available_models:
                    # Check if the pattern matches the model name
                    if pattern in available:
                        try:
                            # Use the full model name from available models
                            self.model = genai.GenerativeModel(available)
                            self.model_name = available
                            print(f"Using model: {available}")
                            break
                        except Exception as e:
                            print(f"Failed to initialize {available}: {e}")
                            continue
                if self.model:
                    break
        except Exception as e:
            print(f"Warning: Could not list models: {e}")
        
        # If no model found from listing, try direct candidates
        if not self.model:
            direct_candidates = [
                'models/gemini-2.5-flash',
                'models/gemini-2.5-pro',
                'models/gemini-2.0-flash',
                'models/gemini-flash-latest',
                'models/gemini-pro-latest',
            ]
            for candidate in direct_candidates:
                try:
                    self.model = genai.GenerativeModel(candidate)
                    self.model_name = candidate
                    print(f"Using model: {candidate}")
                    break
                except Exception as e:
                    continue
        
        if not self.model:
            raise ValueError(
                "Could not find an available Gemini model. "
                "Please check your API key and ensure you have access to Gemini models."
            )
        
        # System prompt for structured extraction
        self.system_prompt = """You are a task parsing assistant. Extract task information from user input.

Extract the following information:
1. **action**: The actual task/action to be performed (remove introductory phrases like "remind me to", "please", "can you", etc.)
2. **priority**: One of: "low", "medium", or "high" (default to "medium" if not specified)
3. **due**: The due date/time mentioned (keep in original format like "Friday", "tomorrow", "next week", "in 3 days", "by 12/25/2024", etc. Return empty string if no date mentioned)

Return ONLY a valid JSON object with these exact keys: action, priority, due, confidence
- action: string (the task description, cleaned of intro phrases)
- priority: string ("low", "medium", or "high")
- due: string (raw date string or empty string)
- confidence: float (0.0-1.0, based on how clear the task is)

Examples:
Input: "Remind me to buy groceries tomorrow"
Output: {"action": "buy groceries", "priority": "medium", "due": "tomorrow", "confidence": 0.9}

Input: "I need to finish the report urgently by Friday"
Output: {"action": "finish the report", "priority": "high", "due": "Friday", "confidence": 0.95}

Input: "Call mom"
Output: {"action": "call mom", "priority": "medium", "due": "", "confidence": 0.7}

Input: "This is not urgent, but I should review the document next week"
Output: {"action": "review the document", "priority": "low", "due": "next week", "confidence": 0.85}

Important:
- Extract the actual task action, removing phrases like "remind me to", "please", "can you", "I need to", "I want to", etc.
- If the input is just a greeting or not a task, set action to empty string and confidence to 0.0
- Keep the due date in its original natural language format
- Confidence should reflect how clear and complete the task description is
"""
    
    def parse(self, user_input: str) -> dict:
        """
        Parse user input and extract task components using LLM.
        
        Args:
            user_input: Natural language task request
            
        Returns:
            dict: {
                'action': str,
                'priority': str (low/medium/high),
                'due': str (raw date string),
                'confidence': float (0.0-1.0)
            }
        """
        if not user_input or not user_input.strip():
            return {
                'action': '',
                'priority': 'medium',
                'due': '',
                'confidence': 0.0
            }
        
        try:
            # Create the prompt
            prompt = f"{self.system_prompt}\n\nUser input: {user_input}\n\nExtract the task information and return ONLY valid JSON:"
            
            # Call Gemini API
            response = self.model.generate_content(prompt)
            
            # Extract text from response
            response_text = response.text.strip()
            
            # Try to parse JSON from response
            # Sometimes the response might have markdown code blocks
            if '```json' in response_text:
                # Extract JSON from code block
                json_start = response_text.find('```json') + 7
                json_end = response_text.find('```', json_start)
                response_text = response_text[json_start:json_end].strip()
            elif '```' in response_text:
                # Extract from generic code block
                json_start = response_text.find('```') + 3
                json_end = response_text.find('```', json_start)
                response_text = response_text[json_start:json_end].strip()
            
            # Parse JSON
            try:
                parsed_result = json.loads(response_text)
            except json.JSONDecodeError:
                # Try to extract JSON object from text if it's embedded
                import re
                # Find JSON object (handles nested braces)
                brace_count = 0
                start_idx = response_text.find('{')
                if start_idx != -1:
                    for i in range(start_idx, len(response_text)):
                        if response_text[i] == '{':
                            brace_count += 1
                        elif response_text[i] == '}':
                            brace_count -= 1
                            if brace_count == 0:
                                json_str = response_text[start_idx:i+1]
                                try:
                                    parsed_result = json.loads(json_str)
                                    break
                                except json.JSONDecodeError:
                                    pass
                    else:
                        raise ValueError(f"Could not parse JSON from response: {response_text}")
                else:
                    raise ValueError(f"Could not find JSON object in response: {response_text}")
            
            # Validate and normalize the result
            result = {
                'action': parsed_result.get('action', '').strip(),
                'priority': parsed_result.get('priority', 'medium').lower(),
                'due': parsed_result.get('due', '').strip(),
                'confidence': float(parsed_result.get('confidence', 0.0))
            }
            
            # Validate priority
            if result['priority'] not in ['low', 'medium', 'high']:
                result['priority'] = 'medium'
            
            # Clamp confidence to 0.0-1.0
            result['confidence'] = max(0.0, min(1.0, result['confidence']))
            
            # If action is empty, set confidence to 0
            if not result['action']:
                result['confidence'] = 0.0
            
            return result
            
        except Exception as e:
            # Fallback: return low confidence result
            print(f"Warning: LLM parsing failed: {str(e)}")
            return {
                'action': '',
                'priority': 'medium',
                'due': '',
                'confidence': 0.0
            }
