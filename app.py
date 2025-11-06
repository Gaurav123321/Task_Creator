"""
Flask Web Application for Task Management System
"""

from flask import Flask, render_template, request, jsonify
from agents.orchestrator import Orchestrator
from dotenv import load_dotenv
import json
import os
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
orchestrator = Orchestrator()


def load_all_tasks():
    """Load all tasks from the tasks directory."""
    tasks = []
    tasks_dir = "tasks"
    
    if not os.path.exists(tasks_dir):
        return tasks
    
    for filename in os.listdir(tasks_dir):
        if filename.endswith('.json'):
            filepath = os.path.join(tasks_dir, filename)
            try:
                with open(filepath, 'r') as f:
                    task = json.load(f)
                    tasks.append(task)
            except (json.JSONDecodeError, IOError):
                continue
    
    # Sort by created_at (latest first)
    tasks.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    return tasks


def get_tasks_by_priority(tasks, priority):
    """Filter tasks by priority."""
    return [task for task in tasks if task.get('priority', 'medium').lower() == priority.lower()]


@app.route('/')
def index():
    """Main page - redirects to create task page."""
    return render_template('index.html')


@app.route('/create')
def create_page():
    """Task creation page."""
    return render_template('create.html')


@app.route('/tasks')
def tasks_page():
    """Tasks display page."""
    return render_template('tasks.html')


def get_tasks_by_status(tasks, status):
    """Filter tasks by status."""
    return [task for task in tasks if task.get('status', 'pending').lower() == status.lower()]


@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """API endpoint to get all tasks."""
    tasks = load_all_tasks()
    # Filter out completed tasks for main view
    active_tasks = [t for t in tasks if t.get('status', 'pending').lower() != 'completed']
    completed_tasks = get_tasks_by_status(tasks, 'completed')
    
    return jsonify({
        'tasks': tasks,
        'low': get_tasks_by_priority(active_tasks, 'low'),
        'medium': get_tasks_by_priority(active_tasks, 'medium'),
        'high': get_tasks_by_priority(active_tasks, 'high'),
        'completed': completed_tasks
    })


@app.route('/api/tasks/recommend-parser', methods=['POST'])
def recommend_parser():
    """API endpoint to recommend which parser to use."""
    data = request.get_json()
    user_input = data.get('input', '').strip()
    
    if not user_input:
        return jsonify({'recommendation': 'regex', 'reason': 'Empty input'})
    
    recommendation = orchestrator.parser.recommend_parser(user_input)
    reason = 'Complex input detected' if recommendation == 'gemini' else 'Simple input'
    
    return jsonify({
        'recommendation': recommendation,
        'reason': reason
    })


@app.route('/api/tasks/recent', methods=['GET'])
def get_recent_tasks():
    """API endpoint to get high priority and recent tasks for create page."""
    tasks = load_all_tasks()
    # Filter out completed tasks
    active_tasks = [t for t in tasks if t.get('status', 'pending').lower() != 'completed']
    
    # Get high priority tasks (limit to 5)
    high_priority = [t for t in active_tasks if t.get('priority', 'medium').lower() == 'high'][:5]
    
    # Get recent tasks (limit to 10, sorted by created_at)
    recent_tasks = sorted(active_tasks, key=lambda x: x.get('created_at', ''), reverse=True)[:10]
    
    return jsonify({
        'high_priority': high_priority,
        'recent': recent_tasks
    })


@app.route('/api/tasks/create', methods=['POST'])
def create_task():
    """API endpoint to create a new task."""
    data = request.get_json()
    user_input = data.get('input', '').strip()
    parser_type = data.get('parser_type', 'auto')  # 'auto', 'regex', 'gemini', 'openai'
    
    if not user_input:
        return jsonify({'success': False, 'error': 'No input provided'}), 400
    
    # Process task request
    result = orchestrator.process_task_request(user_input, parser_type=parser_type)
    
    if result.get('success'):
        task = result['task']
        return jsonify({
            'success': True,
            'task': task
        })
    elif result.get('needs_clarification'):
        return jsonify({
            'success': False,
            'needs_clarification': True,
            'message': result.get('clarification_message', 'Need more information')
        }), 400
    else:
        return jsonify({
            'success': False,
            'error': result.get('error', 'Failed to create task')
        }), 400


@app.route('/api/tasks/<task_id>/complete', methods=['POST'])
def mark_task_complete(task_id):
    """API endpoint to mark a task as completed."""
    tasks_dir = "tasks"
    filepath = os.path.join(tasks_dir, f"{task_id}.json")
    
    if not os.path.exists(filepath):
        return jsonify({'success': False, 'error': 'Task not found'}), 404
    
    try:
        # Read task
        with open(filepath, 'r') as f:
            task = json.load(f)
        
        # Update status
        task['status'] = 'completed'
        task['completed_at'] = datetime.now().isoformat()
        
        # Save task
        with open(filepath, 'w') as f:
            json.dump(task, f, indent=2)
        
        return jsonify({
            'success': True,
            'task': task
        })
    except (json.JSONDecodeError, IOError) as e:
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5001)

