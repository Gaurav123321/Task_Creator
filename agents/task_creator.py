"""
Task Creator Agent

Creates structured task objects from parsed intent data.
"""

import uuid
import json
import os
from datetime import datetime, timedelta
from dateutil import parser as date_parser
from dateutil.relativedelta import relativedelta


class TaskCreatorAgent:
    """Creates structured tasks with IDs, timestamps, and formatted dates."""
    
    def __init__(self, tasks_directory: str = "tasks"):
        """
        Initialize Task Creator Agent.
        
        Args:
            tasks_directory: Directory to save task files
        """
        self.tasks_directory = tasks_directory
        # Create tasks directory if it doesn't exist
        os.makedirs(self.tasks_directory, exist_ok=True)
    
    def create_task(self, parsed_data: dict) -> dict:
        """
        Create a structured task object.
        
        Args:
            parsed_data: Dictionary from IntentParserAgent with keys:
                - action: str
                - priority: str (low/medium/high)
                - due: str (raw date string)
                - confidence: float
            
        Returns:
            dict: Structured task object with ID, timestamp, formatted due date, etc.
        """
        # Generate unique task ID
        task_id = self._generate_task_id()
        
        # Get current timestamp
        created_at = datetime.now().isoformat()
        
        # Format the due date
        formatted_due_date = self._format_due_date(parsed_data.get('due', ''))
        
        # Create structured task object
        task = {
            'id': task_id,
            'action': parsed_data.get('action', ''),
            'priority': parsed_data.get('priority', 'medium'),
            'due_date_raw': parsed_data.get('due', ''),
            'due_date_formatted': formatted_due_date,
            'status': 'pending',
            'created_at': created_at,
            'updated_at': created_at,
            'confidence': parsed_data.get('confidence', 0.0)
        }
        
        # Save task to file
        self._save_task_to_file(task)
        
        return task
    
    def _generate_task_id(self) -> str:
        """Generate a unique task ID."""
        # Generate UUID and take first 8 characters for readability
        unique_id = str(uuid.uuid4()).replace('-', '')[:8]
        return f"task_{unique_id}"
    
    def _format_due_date(self, raw_date: str) -> str:
        """
        Format the raw date string into a standard date format.
        
        Args:
            raw_date: Raw date string from parser (e.g., "Friday", "tomorrow", "next Friday", "in 3 days")
            
        Returns:
            str: Formatted date string (YYYY-MM-DD) or empty string if invalid
        """
        if not raw_date:
            return ''
        
        raw_date_lower = raw_date.lower().strip()
        today = datetime.now()
        
        # Day mapping - defined once
        day_mapping = {
            'monday': 0, 'tuesday': 1, 'wednesday': 2, 'thursday': 3,
            'friday': 4, 'saturday': 5, 'sunday': 6
        }
        
        try:
            import re
            
            # Handle "this [day]" pattern (e.g., "this Monday", "this Friday")
            this_day_match = re.search(r'this\s+(\w+day)', raw_date_lower)
            if this_day_match:
                day_str = this_day_match.group(1).lower()
                if day_str in day_mapping:
                    days_ahead = self._calculate_days_to_day(day_mapping[day_str], today, next_week=False)
                    return (today + timedelta(days=days_ahead)).strftime('%Y-%m-%d')
            
            # Handle "end of week" pattern (Friday)
            if 'end of week' in raw_date_lower or 'eow' in raw_date_lower:
                # Friday is day 4
                days_ahead = (4 - today.weekday()) % 7
                if days_ahead == 0:  # Today is Friday
                    days_ahead = 7  # Next Friday
                return (today + timedelta(days=days_ahead)).strftime('%Y-%m-%d')
            
            # Handle "end of month" pattern
            if 'end of month' in raw_date_lower or 'eom' in raw_date_lower:
                # Get last day of current month
                next_month = today.replace(day=28) + timedelta(days=4)
                last_day = next_month - timedelta(days=next_month.day)
                return last_day.strftime('%Y-%m-%d')
            
            # Handle "next [day]" pattern (e.g., "next Friday", "next Monday")
            if raw_date_lower.startswith('next '):
                day_str = raw_date_lower.replace('next ', '').strip()
                if day_str in day_mapping:
                    days_ahead = self._calculate_days_to_day(day_mapping[day_str], today, next_week=True)
                    return (today + timedelta(days=days_ahead)).strftime('%Y-%m-%d')
            
            # Handle "in X days" pattern (e.g., "in 3 days", "in 5 days")
            if raw_date_lower.startswith('in ') and ' days' in raw_date_lower:
                match = re.search(r'in\s+(\d+)\s+days', raw_date_lower)
                if match:
                    days_num = int(match.group(1))
                    return (today + timedelta(days=days_num)).strftime('%Y-%m-%d')
            
            # Handle day names (Monday, Friday, etc.) - this week's occurrence
            if raw_date_lower in day_mapping:
                days_ahead = self._calculate_days_to_day(day_mapping[raw_date_lower], today, next_week=False)
                return (today + timedelta(days=days_ahead)).strftime('%Y-%m-%d')
            
            # Handle relative dates
            if raw_date_lower == 'today':
                return today.strftime('%Y-%m-%d')
            
            if raw_date_lower == 'tomorrow':
                return (today + timedelta(days=1)).strftime('%Y-%m-%d')
            
            if raw_date_lower == 'next week':
                return (today + timedelta(weeks=1)).strftime('%Y-%m-%d')
            
            if raw_date_lower == 'next month':
                return (today + relativedelta(months=1)).strftime('%Y-%m-%d')
            
            # Handle date formats like DD/MM/YYYY or MM/DD/YYYY
            if '/' in raw_date_lower:
                parts = raw_date_lower.split('/')
                if len(parts) == 3:
                    try:
                        # Try DD/MM/YYYY format first (common in many countries)
                        day, month, year = parts[0], parts[1], parts[2]
                        # If year is 2 digits, assume 20XX
                        if len(year) == 2:
                            year = '20' + year
                        # Validate ranges
                        if 1 <= int(day) <= 31 and 1 <= int(month) <= 12:
                            # Try DD/MM/YYYY first
                            try:
                                parsed_date = datetime(int(year), int(month), int(day))
                                return parsed_date.strftime('%Y-%m-%d')
                            except ValueError:
                                # If invalid (e.g., Feb 30), try MM/DD/YYYY
                                try:
                                    parsed_date = datetime(int(year), int(day), int(month))
                                    return parsed_date.strftime('%Y-%m-%d')
                                except ValueError:
                                    pass
                    except (ValueError, IndexError):
                        pass
            
            # Try to parse with dateutil (handles various formats)
            parsed_date = date_parser.parse(raw_date, default=today, dayfirst=True)  # dayfirst=True for DD/MM/YYYY
            return parsed_date.strftime('%Y-%m-%d')
        
        except (ValueError, date_parser.ParserError):
            # If parsing fails, try to extract day name from the string
            for day, day_num in day_mapping.items():
                if day in raw_date_lower and 'next' not in raw_date_lower:
                    days_ahead = self._calculate_days_to_day(day_num, today, next_week=False)
                    return (today + timedelta(days=days_ahead)).strftime('%Y-%m-%d')
            
            # If all parsing fails, return empty string
            return ''
    
    def _calculate_days_to_day(self, target_day: int, reference_date: datetime, next_week: bool = False) -> int:
        """
        Calculate number of days to reach a target weekday.
        
        Args:
            target_day: Target weekday (0=Monday, 6=Sunday)
            reference_date: Reference date (usually today)
            next_week: If True, always return next week's occurrence (add 7 days)
            
        Returns:
            int: Number of days to reach the target day
        """
        current_day = reference_date.weekday()
        days_ahead = target_day - current_day
        
        if next_week:
            # For "next [day]", always add 7 to get next week's occurrence
            days_ahead += 7
        else:
            # If the day has passed this week, get next week's occurrence
            if days_ahead <= 0:
                days_ahead += 7
        
        return days_ahead
    
    def _save_task_to_file(self, task: dict) -> None:
        """
        Save task to a JSON file.
        
        Args:
            task: Task dictionary to save
        """
        filename = f"{task['id']}.json"
        filepath = os.path.join(self.tasks_directory, filename)
        
        try:
            with open(filepath, 'w') as f:
                json.dump(task, f, indent=2)
        except IOError as e:
            print(f"Warning: Could not save task to file: {e}")

