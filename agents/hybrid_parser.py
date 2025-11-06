"""
Hybrid Intent Parser

Automatically chooses between regex (for simple queries) and LLM (for complex queries).
Also supports manual selection of parser type.
"""

import os
from typing import Dict, Optional, Literal
from dotenv import load_dotenv
from agents.regex_parser import RegexIntentParser
from agents.intent_parser import IntentParserAgent

load_dotenv()


class HybridIntentParser:
    """Hybrid parser that uses regex for simple queries and LLM for complex ones."""
    
    # Threshold for using LLM (characters)
    SIMPLE_THRESHOLD = 100  # If input is longer than this, recommend LLM
    
    def __init__(self, gemini_api_key: Optional[str] = None, openai_api_key: Optional[str] = None):
        """
        Initialize Hybrid Parser.
        
        Args:
            gemini_api_key: Gemini API key (optional, uses env var if not provided)
            openai_api_key: OpenAI API key (optional, uses env var if not provided)
        """
        self.regex_parser = RegexIntentParser()
        self.llm_parser = None
        self.parser_type = 'auto'  # 'auto', 'regex', 'gemini', 'openai'
        
        # Initialize LLM parsers if API keys are available
        self.gemini_available = False
        self.openai_available = False
        
        try:
            gemini_key = gemini_api_key or os.getenv('GEMINI_API_KEY')
            if gemini_key:
                self.llm_parser = IntentParserAgent(api_key=gemini_key)
                self.gemini_available = True
        except Exception as e:
            print(f"Warning: Gemini not available: {e}")
        
        # OpenAI support (if needed in future)
        openai_key = openai_api_key or os.getenv('OPENAI_API_KEY')
        if openai_key:
            self.openai_available = True
            # TODO: Add OpenAI parser implementation if needed
    
    def parse(self, user_input: str, parser_type: Optional[Literal['auto', 'regex', 'gemini', 'openai']] = None) -> Dict:
        """
        Parse user input using the selected parser.
        
        Args:
            user_input: Natural language task request
            parser_type: 'auto' (default), 'regex', 'gemini', or 'openai'
                       If 'auto', chooses based on input complexity
        
        Returns:
            dict: {
                'action': str,
                'priority': str (low/medium/high),
                'due': str (raw date string),
                'confidence': float (0.0-1.0),
                'parser_used': str (which parser was used)
            }
        """
        parser_type = parser_type or 'auto'
        
        # Determine which parser to use
        if parser_type == 'regex':
            result = self.regex_parser.parse(user_input)
            result['parser_used'] = 'regex'
            return result
        
        elif parser_type == 'gemini':
            if not self.gemini_available or not self.llm_parser:
                # Fallback to regex if Gemini not available
                result = self.regex_parser.parse(user_input)
                result['parser_used'] = 'regex (fallback)'
                return result
            result = self.llm_parser.parse(user_input)
            result['parser_used'] = 'gemini'
            return result
        
        elif parser_type == 'openai':
            if not self.openai_available:
                # Fallback to regex if OpenAI not available
                result = self.regex_parser.parse(user_input)
                result['parser_used'] = 'regex (fallback)'
                return result
            # TODO: Implement OpenAI parser
            result = self.regex_parser.parse(user_input)
            result['parser_used'] = 'regex (openai not implemented)'
            return result
        
        else:  # auto
            # Choose parser based on input complexity
            input_length = len(user_input.strip())
            has_complex_structure = self._is_complex_input(user_input)
            
            # Use LLM for complex inputs
            if has_complex_structure or input_length > self.SIMPLE_THRESHOLD:
                if self.gemini_available and self.llm_parser:
                    try:
                        result = self.llm_parser.parse(user_input)
                        result['parser_used'] = 'gemini (auto)'
                        return result
                    except Exception as e:
                        # Fallback to regex if LLM fails
                        print(f"LLM parsing failed, falling back to regex: {e}")
                        result = self.regex_parser.parse(user_input)
                        result['parser_used'] = 'regex (llm fallback)'
                        return result
                else:
                    # No LLM available, use regex
                    result = self.regex_parser.parse(user_input)
                    result['parser_used'] = 'regex (no llm)'
                    return result
            else:
                # Simple input, use regex
                result = self.regex_parser.parse(user_input)
                result['parser_used'] = 'regex (auto)'
                return result
    
    def _is_complex_input(self, user_input: str) -> bool:
        """
        Determine if input is complex enough to warrant LLM parsing.
        
        Args:
            user_input: User input string
            
        Returns:
            bool: True if input is complex
        """
        user_input_lower = user_input.lower()
        
        # Indicators of complexity
        complexity_indicators = [
            'but', 'however', 'although', 'while',  # Complex conjunctions
            'before that', 'after that', 'then',  # Temporal relationships
            'also', 'additionally', 'furthermore',  # Multiple items
            'because', 'since', 'due to',  # Reasoning
            ',', ';',  # Multiple clauses
        ]
        
        # Count complexity indicators
        indicator_count = sum(1 for indicator in complexity_indicators if indicator in user_input_lower)
        
        # Multiple sentences or clauses
        sentence_count = user_input.count('.') + user_input.count('!') + user_input.count('?')
        
        # Consider complex if:
        # - Has multiple complexity indicators
        # - Has multiple sentences
        # - Contains temporal relationships
        return (indicator_count >= 2 or 
                sentence_count >= 2 or
                any(phrase in user_input_lower for phrase in ['before that', 'after that', 'and also', 'but also']))
    
    def recommend_parser(self, user_input: str) -> str:
        """
        Recommend which parser to use for the given input.
        
        Args:
            user_input: User input string
            
        Returns:
            str: 'regex' or 'gemini' recommendation
        """
        input_length = len(user_input.strip())
        is_complex = self._is_complex_input(user_input)
        
        if is_complex or input_length > self.SIMPLE_THRESHOLD:
            if self.gemini_available:
                return 'gemini'
            else:
                return 'regex'
        else:
            return 'regex'

