"""
Regex-based Intent Parser for Simple Queries

Uses regex patterns for fast parsing of simple, straightforward task inputs.
"""

import re
from typing import Dict


class RegexIntentParser:
    """Fast regex-based parser for simple task inputs."""
    
    def __init__(self):
        # Priority keywords mapping
        self.priority_keywords = {
            'high': ['urgent', 'urgently', 'critical', 'asap', 'as soon as possible', 
                    'important', 'high priority', 'high-priority', 'emergency'],
            'low': ['low priority', 'low-priority', 'whenever', 'someday', 
                   'not urgent', 'can wait', 'optional']
        }
        
        # Date patterns (order matters - more specific first)
        self.date_patterns = [
            r'(?:by|on|before|until|till)\s+next\s+(\w+day)',  # "by next Friday"
            r'(?:by|on|before|until|till)\s+this\s+(\w+day)',  # "by this Friday"
            r'this\s+(\w+day)',  # "this Friday"
            r'next\s+(\w+day)',  # "next Friday"
            r'(?:by|on|before|until|till)\s+(?:the\s+)?(\w+day)',  # "by Friday"
            r'(?:by|on|before|until|till)\s+(?:end\s+of\s+week|eow)',  # "by end of week"
            r'(?:by|on|before|until|till)\s+(?:end\s+of\s+month|eom)',  # "by end of month"
            r'end\s+of\s+week|eow',  # "end of week"
            r'end\s+of\s+month|eom',  # "end of month"
            r'in\s+(\d+)\s+days?',  # "in 3 days"
            r'in\s+(one|two|three|four|five|six|seven|eight|nine|ten)\s+days?',  # "in three days"
            r'(\w+day)',  # Just "Friday"
            r'(?:by|on|before|until|till)\s+(\d{1,2}\/\d{1,2}\/\d{4})',  # "by 22/12/2025"
            r'(?:by|on|before|until|till)\s+(\d{1,2}\/\d{1,2}\/\d{2})',  # "by 22/12/25"
            r'(?:by|on|before|until|till)\s+(\d{1,2}\/\d{1,2})',  # "by 1/15"
            r'(?:by|on|before|until|till)\s+(?:the\s+)?(\d{1,2}(?:st|nd|rd|th)?)',  # "by the 15th"
            r'(?:by|on|before|until|till)\s+(\w+\s+\d{1,2})',  # "by January 15"
            r'(tomorrow|today|next week|next month)',  # Relative dates
        ]
    
    def parse(self, user_input: str) -> dict:
        """
        Parse user input using regex patterns.
        
        Returns:
            dict: {
                'action': str,
                'priority': str (low/medium/high),
                'due': str (raw date string),
                'confidence': float (0.0-1.0)
            }
        """
        user_input = user_input.strip().lower()
        
        # Extract action
        action = self._extract_action(user_input)
        
        # Extract priority
        priority = self._extract_priority(user_input)
        
        # Extract due date
        due_date = self._extract_due_date(user_input)
        
        # Calculate confidence
        confidence = self._calculate_confidence(action, priority, due_date)
        
        return {
            'action': action,
            'priority': priority,
            'due': due_date,
            'confidence': confidence
        }
    
    def _extract_action(self, text: str) -> str:
        """Extract the task action from user input."""
        original_text = text
        
        # Remove introductory phrases
        intro_patterns = [
            r'^(?:remind me to|please|can you|could you|i need to|i want to|add|create)\s+',
            r'\b(?:remind me to|please|can you|could you)\b',
        ]
        
        cleaned_text = text
        for pattern in intro_patterns:
            cleaned_text = re.sub(pattern, '', cleaned_text, flags=re.IGNORECASE)
        
        # Remove priority keywords
        priority_words = []
        for keywords in self.priority_keywords.values():
            priority_words.extend(keywords)
        
        for word in priority_words:
            cleaned_text = re.sub(r'\b' + word + r'\b', '', cleaned_text, flags=re.IGNORECASE)
        
        # Remove date patterns
        date_indicators = ['by', 'on', 'before', 'until', 'till', 'due']
        for indicator in date_indicators:
            cleaned_text = re.sub(
                r'\b' + indicator + r'\s+(?:\w+day|\d+\/\d+|\d+(?:st|nd|rd|th)?|tomorrow|today|next\s+\w+day)',
                '', cleaned_text, flags=re.IGNORECASE
            )
        
        # Remove "in X days" patterns
        cleaned_text = re.sub(r'\bin\s+\d+\s+days?\b', '', cleaned_text, flags=re.IGNORECASE)
        cleaned_text = re.sub(r'\bin\s+(?:one|two|three|four|five|six|seven|eight|nine|ten)\s+days?\b', '', cleaned_text, flags=re.IGNORECASE)
        
        # Remove standalone date patterns
        standalone_date_patterns = [
            r'\b\d{1,2}\/\d{1,2}\/\d{4}\b',
            r'\b\d{1,2}\/\d{1,2}\/\d{2}\b',
            r'\b\d{1,2}\/\d{1,2}\b',
        ]
        for pattern in standalone_date_patterns:
            cleaned_text = re.sub(pattern, '', cleaned_text, flags=re.IGNORECASE)
        
        # Remove day names
        days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        for day in days:
            cleaned_text = re.sub(r'\b(?:by|on|before|next|this)\s+' + day + r'\b', '', cleaned_text, flags=re.IGNORECASE)
            cleaned_text = re.sub(r'\b' + day + r'\b\s*$', '', cleaned_text, flags=re.IGNORECASE)
        
        # Clean up whitespace
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
        cleaned_text = re.sub(r'^[,\s]+|[,\s]+$', '', cleaned_text)
        
        return cleaned_text if cleaned_text and len(cleaned_text) >= 2 else ''
    
    def _extract_priority(self, text: str) -> str:
        """Extract priority level from user input."""
        text_lower = text.lower()
        
        for keyword in self.priority_keywords['high']:
            if keyword in text_lower:
                return 'high'
        
        for keyword in self.priority_keywords['low']:
            if keyword in text_lower:
                return 'low'
        
        return 'medium'
    
    def _extract_due_date(self, text: str) -> str:
        """Extract due date from user input."""
        text_lower = text.lower()
        
        for i, pattern in enumerate(self.date_patterns):
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                date_str = match.group(1) if match.lastindex else match.group(0)
                
                # Handle special cases
                if i == 0 and date_str:
                    return f"next {date_str.strip()}"
                if i == 1 or i == 2:
                    if date_str:
                        return f"this {date_str.strip()}"
                    else:
                        return "this " + match.group(0).strip()
                if i == 5 or i == 6 or i == 8:
                    return "end of week"
                if i == 6 or i == 7 or i == 9:
                    return "end of month"
                if i == 9:
                    days_num = date_str.strip()
                    return f"in {days_num} days"
                elif i == 10:
                    word_to_num = {
                        'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5',
                        'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10'
                    }
                    days_word = date_str.strip().lower()
                    if days_word in word_to_num:
                        return f"in {word_to_num[days_word]} days"
                
                return date_str.strip() if date_str else match.group(0).strip()
        
        # Check for standalone day names
        days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        for day in days:
            if day in text_lower and f'next {day}' not in text_lower and f'this {day}' not in text_lower:
                return day.capitalize()
        
        return ''
    
    def _calculate_confidence(self, action: str, priority: str, due_date: str) -> float:
        """Calculate confidence score based on extracted information."""
        score = 0.0
        
        if action and len(action) >= 3:
            score += 0.4
        
        if priority in ['high', 'low']:
            score += 0.2
        elif priority == 'medium':
            score += 0.1
        
        if due_date:
            score += 0.4
        
        if action and len(action) >= 3 and due_date:
            score += 0.1
        
        return min(score, 1.0)

