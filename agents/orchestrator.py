"""
Orchestrator

Coordinates the Intent Parser and Task Creator agents with error handling.
"""

from agents.hybrid_parser import HybridIntentParser
from agents.task_creator import TaskCreatorAgent
from typing import Optional, Callable, Literal


class Orchestrator:
    """Orchestrates the task creation workflow."""
    
    def __init__(self, gemini_api_key: Optional[str] = None, openai_api_key: Optional[str] = None):
        """
        Initialize Orchestrator.
        
        Args:
            gemini_api_key: Optional Gemini API key. If not provided, will use GEMINI_API_KEY env var.
            openai_api_key: Optional OpenAI API key. If not provided, will use OPENAI_API_KEY env var.
        """
        try:
            self.parser = HybridIntentParser(gemini_api_key=gemini_api_key, openai_api_key=openai_api_key)
        except Exception as e:
            raise ValueError(
                f"Failed to initialize HybridIntentParser: {str(e)}\n"
                "Please set GEMINI_API_KEY or OPENAI_API_KEY environment variable."
            )
        self.creator = TaskCreatorAgent()
        self.confidence_threshold = 1  # Minimum confidence to proceed without clarification
    
    def process_task_request(self, user_input: str, 
                            clarification_callback: Optional[Callable[[str], str]] = None,
                            parser_type: Optional[Literal['auto', 'regex', 'gemini', 'openai']] = None) -> dict:
        """
        Process a user task request through the agent pipeline.
        
        Args:
            user_input: Natural language task request
            clarification_callback: Optional function to ask user for clarification.
                                   Should take a message string and return user response.
                                   If None, returns error message in result.
            
        Returns:
            dict: {
                'success': bool,
                'task': dict (if successful),
                'error': str (if failed),
                'needs_clarification': bool,
                'clarification_message': str (if needs clarification)
            }
        """
        # Step 0: Validate input first
        if not user_input or len(user_input.strip()) < 3:
            return {
                'success': False,
                'error': 'Input too short. Please provide a proper task description.',
                'needs_clarification': True,
                'clarification_message': 'Please describe what task you want me to create.'
            }
        
        # Step 1: Parse user input with Intent Parser
        try:
            parsed_data = self.parser.parse(user_input, parser_type=parser_type)
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to understand your request: {str(e)}',
                'needs_clarification': True,
                'clarification_message': 'I had trouble understanding that. Could you rephrase your task?'
            }
        
        # Step 2: Validate parsed data
        is_valid, validation_error = self._validate_parsed_data(parsed_data)
        if not is_valid:
            return {
                'success': False,
                'error': validation_error,
                'needs_clarification': True,
                'clarification_message': f"I understand you said '{user_input}', but I need more details about the actual task."
            }
        
        # Step 3: Check parser confidence and required fields
        confidence = parsed_data.get('confidence', 0.0)
        action = parsed_data.get('action', '').strip()
        due_date = parsed_data.get('due', '').strip()
        
        # Check if parser failed, has low confidence, or action is invalid
        # Also check if action is too short or looks like a greeting/single word
        action_invalid = (not action or 
                         len(action) < 3 or 
                         action.lower() in ['hello', 'hi', 'hey', 'thanks', 'thank you', 'ok', 'okay'])
        
        confidence_low = confidence <= self.confidence_threshold
        
        # Require both: good action AND reasonable confidence OR due date present
        needs_clarification = action_invalid or (confidence_low and not due_date)
        
        if needs_clarification:
            clarification_msg = self._generate_clarification_message(parsed_data)
            
            # If we have a callback, ask for clarification
            if clarification_callback:
                user_response = clarification_callback(clarification_msg)
                # Recursively process the clarification response
                return self.process_task_request(user_response, clarification_callback)
            else:
                # Return clarification request
                return {
                    'success': False,
                    'needs_clarification': True,
                    'clarification_message': clarification_msg,
                    'parsed_data': parsed_data  # Include what we parsed so far
                }
        
        # Step 4: Create task with Task Creator
        try:
            task = self.creator.create_task(parsed_data)
            return {
                'success': True,
                'task': task,
                'error': None,
                'retry_attempted': False
            }
        except Exception as e:
            # Retry once if creator fails
            first_error = str(e)
            try:
                task = self.creator.create_task(parsed_data)
                return {
                    'success': True,
                    'task': task,
                    'error': None,
                    'retry_attempted': True,
                    'retry_successful': True
                }
            except Exception as retry_error:
                return {
                    'success': False,
                    'error': f'Failed to create task even after retry: {str(retry_error)}',
                    'parsed_data': parsed_data,  # Include parsed data for debugging
                    'retry_attempted': True,
                    'retry_successful': False
                }
    
    def _validate_parsed_data(self, parsed_data: dict) -> tuple[bool, str]:
        """
        Validate parsed data before task creation.
        
        Args:
            parsed_data: Parsed data from Intent Parser
            
        Returns:
            tuple: (is_valid: bool, error_message: str)
        """
        action = parsed_data.get('action', '').strip()
        
        # Check if action is meaningful
        if not action:
            return False, "No task action found"
        
        if len(action) < 3:
            return False, f"Action too short: '{action}'"
        
        # Check for common false positives
        false_positives = ['hello', 'hi', 'hey', 'thanks', 'thank you', 'ok', 'okay', 'yes', 'no']
        if action.lower() in false_positives:
            return False, f"Action appears to be a greeting: '{action}'"
        
        # Validate priority
        priority = parsed_data.get('priority', 'medium')
        if priority not in ['low', 'medium', 'high']:
            return False, f"Invalid priority: '{priority}'"
        
        return True, ""
    
    def _generate_clarification_message(self, parsed_data: dict) -> str:
        """
        Generate a clarification message based on what's missing in parsed data.
        
        Args:
            parsed_data: Parsed data from Intent Parser
            
        Returns:
            str: Clarification message for the user
        """
        action = parsed_data.get('action', '').strip()
        due_date = parsed_data.get('due', '').strip()
        confidence = parsed_data.get('confidence', 0.0)
        
        # Check if action is invalid (empty, too short, or a greeting)
        greeting_words = ['hello', 'hi', 'hey', 'thanks', 'thank you', 'ok', 'okay']
        action_invalid = (not action or 
                         len(action) < 3 or 
                         action.lower() in greeting_words)
        
        missing_parts = []
        
        if action_invalid:
            missing_parts.append("what task you want me to create")
        
        if not due_date:
            missing_parts.append("when it's due")
        
        if missing_parts:
            if len(missing_parts) == 2:
                message = f"I need more information: {missing_parts[0]} and {missing_parts[1]}. Could you please provide these details?"
            else:
                message = f"I need more information: {missing_parts[0]}. Could you please provide this detail?"
        elif confidence < self.confidence_threshold:
            message = "I'm not confident I understood your request correctly. Could you please rephrase it more clearly?"
        else:
            message = "Could you please provide more details about your task?"
        
        return message
    
    def process_with_clarification(self, initial_input: str, 
                                   get_user_input: Callable[[str], str]) -> dict:
        """
        Convenience method that processes task request with automatic clarification.
        
        Args:
            initial_input: Initial user input
            get_user_input: Function that takes a message and returns user input
            
        Returns:
            dict: Result with task data or error
        """
        return self.process_task_request(initial_input, clarification_callback=get_user_input)

