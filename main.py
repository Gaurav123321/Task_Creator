"""
Main entry point for the Task Management System.
"""

from agents.orchestrator import Orchestrator
from dotenv import load_dotenv
import json

# Load environment variables from .env file
load_dotenv()


def print_task_success(task: dict):
    """Print task creation success message with formatted details."""
    print("\n" + "=" * 70)
    print("✅ TASK CREATED SUCCESSFULLY!")
    print("=" * 70)
    print(f"Task ID:      {task['id']}")
    print(f"Action:       {task['action']}")
    print(f"Priority:     {task['priority'].upper()}")
    print(f"Status:       {task['status'].upper()}")
    if task.get('due_date_formatted'):
        print(f"Due Date:     {task['due_date_formatted']}")
        if task.get('due_date_raw'):
            print(f"              (from: {task['due_date_raw']})")
    else:
        print(f"Due Date:     Not specified")
    print(f"Created:      {task['created_at']}")
    print(f"Confidence:   {task.get('confidence', 0.0):.1%}")
    print("=" * 70)
    print(f"Task saved to: tasks/{task['id']}.json")
    print()


def print_error(error_msg: str):
    """Print error message."""
    print("\n" + "❌ ERROR: " + error_msg)
    print()


def get_user_input(prompt: str = "> ") -> str:
    """Get user input with prompt."""
    return input(prompt).strip()


def main():
    """Main function to run the task management system."""
    orchestrator = Orchestrator()
    
    print("=" * 70)
    print("📋 TASK MANAGEMENT SYSTEM")
    print("=" * 70)
    print("Enter your task requests in natural language.")
    print("Examples:")
    print("  • 'Remind me to submit the report by Friday, it's urgent'")
    print("  • 'Buy groceries tomorrow'")
    print("  • 'Call client next Monday'")
    print("  • 'Finish project in 3 days'")
    print("\nCommands:")
    print("  • 'quit' or 'exit' - Exit the system")
    print("  • 'help' - Show this help message")
    print("=" * 70)
    print()
    
    while True:
        try:
            # Get user input
            user_input = get_user_input("Enter task (or 'quit' to exit): ")
            
            # Handle commands
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye! Have a productive day!")
                break
            
            if user_input.lower() in ['help', 'h']:
                print("\n" + "=" * 70)
                print("HELP - How to use the Task Management System")
                print("=" * 70)
                print("Simply describe your task in natural language!")
                print("\nExamples:")
                print("  • 'Remind me to submit the report by Friday, it's urgent'")
                print("  • 'Buy groceries tomorrow'")
                print("  • 'Call the client next Monday'")
                print("  • 'Finish the project in 3 days'")
                print("  • 'Review documents - low priority'")
                print("\nThe system will extract:")
                print("  • What you need to do (action)")
                print("  • When it's due (date)")
                print("  • How urgent it is (priority)")
                print("=" * 70)
                print()
                continue
            
            # Process task request with clarification callback
            def clarification_handler(message: str) -> str:
                """Handle clarification requests interactively."""
                print(f"\n❓ {message}")
                return get_user_input("Your response: ")
            
            # Process the task request
            result = orchestrator.process_task_request(
                user_input,
                clarification_callback=clarification_handler
            )
            
            # Handle result
            if result.get('success'):
                print_task_success(result['task'])
            elif result.get('needs_clarification'):
                # This shouldn't happen if callback is provided, but handle it
                print(f"\n❓ {result.get('clarification_message', 'Need more information')}")
                print()
            else:
                error_msg = result.get('error', 'Unknown error occurred')
                print_error(error_msg)
        
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!")
            break
        except Exception as e:
            print_error(f"Unexpected error: {str(e)}")


if __name__ == "__main__":
    main()

