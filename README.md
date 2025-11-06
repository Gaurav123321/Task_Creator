# Task Management System

A smart multi-agent system that converts natural-language task requests into structured tasks using a hybrid approach combining fast regex parsing and advanced LLM (Gemini AI) understanding.

## 🎯 Overview

This system intelligently parses natural language task descriptions, extracting:
- **Action**: What needs to be done
- **Priority**: Low, Medium, or High
- **Due Date**: When it's due (supports various date formats)
- **Confidence**: How confident the system is in its parsing

## 🏗️ Architecture

### Core Components

1. **Hybrid Intent Parser** (`agents/hybrid_parser.py`)
   - Automatically chooses the best parsing method based on input complexity
   - **Regex Parser** (`agents/regex_parser.py`): Fast pattern-based parsing for simple queries
   - **LLM Parser** (`agents/intent_parser.py`): Gemini AI-powered parsing for complex queries

2. **Task Creator Agent** (`agents/task_creator.py`)
   - Creates structured task objects with unique IDs
   - Formats and validates due dates
   - Saves tasks to JSON files

3. **Orchestrator** (`agents/orchestrator.py`)
   - Coordinates the parsing and task creation workflow
   - Handles errors and retry logic
   - Manages clarification requests

### Parser Selection Strategy

The system uses intelligent parser selection:

**Auto Mode (Recommended):**
- **Simple queries** (< 100 chars, straightforward structure): Uses fast **Regex parser**
- **Complex queries** (> 100 chars OR multiple clauses): Uses **Gemini AI** for better understanding

**Manual Selection:**
- **Fast (Regex)**: Always use regex for maximum speed
- **Smart (Gemini AI)**: Always use LLM for advanced understanding

**Complexity Indicators:**
- Multiple clauses (commas, semicolons)
- Temporal relationships ("before that", "after that", "then")
- Complex conjunctions ("but", "however", "although")
- Multiple sentences

## 🚀 Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Dependencies:**
- `python-dateutil>=2.8.2` - Date parsing
- `google-generativeai>=0.3.0` - Gemini AI integration
- `flask>=2.0.0` - Web interface
- `python-dotenv>=1.0.0` - Environment variable management

### 2. Configure API Keys

#### Gemini API Key (Required for LLM parsing)

1. Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)

2. Create a `.env` file in the project root:
   ```bash
   touch .env
   ```

3. Add your API key to `.env`:
   ```
   GEMINI_API_KEY=your-api-key-here
   ```

   **Note:** The `.env` file is automatically loaded. Make sure not to commit it to version control.

   **Alternative:** Set as environment variable:
   ```bash
   # Linux/Mac
   export GEMINI_API_KEY="your-api-key-here"
   
   # Windows
   set GEMINI_API_KEY=your-api-key-here
   ```

#### OpenAI API Key (Optional - for future support)

If you want to use OpenAI in the future, add to `.env`:
```
OPENAI_API_KEY=your-openai-key-here
```

### 3. Run the System

#### Web Interface (Recommended)

```bash
python app.py
```

Then open your browser to: **`http://localhost:5001`**

**Available Pages:**
- **Home**: `http://localhost:5001/`
- **Create Task**: `http://localhost:5001/create` (with parser selection UI)
- **View All Tasks**: `http://localhost:5001/tasks`

#### Command Line Interface

```bash
python main.py
```

## ✨ Features

### Web Interface

#### Create Task Page (`/create`)
- **Natural Language Input**: Type tasks in plain English
- **Parser Selection**: Choose between Auto, Regex, or Gemini AI
- **Real-time Recommendations**: See which parser will be used (Auto mode)
- **Smart Suggestions**: System recommends the best parser based on input complexity
- **Task Preview**: View high priority and recent tasks
- **Auto-refresh**: Tasks update every 5 seconds

#### All Tasks Page (`/tasks`)
- **Priority-based Organization**: Tasks grouped by High, Medium, Low
- **Task Details**: View action, due date, priority, status, confidence
- **Mark as Complete**: One-click task completion
- **Real-time Updates**: Auto-refresh every 3 seconds

### Command Line Interface

- Interactive task creation
- Natural language processing
- Automatic clarification requests
- Real-time feedback

### Parser Features

#### Regex Parser
- ⚡ **Fast**: Instant parsing for simple queries
- 🎯 **Pattern-based**: Recognizes common task patterns
- 💰 **Free**: No API costs
- ✅ **Reliable**: Works offline

#### Gemini AI Parser
- 🧠 **Smart**: Understands complex, multi-part queries
- 📝 **Context-aware**: Handles temporal relationships and dependencies
- 🔄 **Flexible**: Adapts to various input formats
- 🌐 **Advanced**: Better at extracting multiple tasks from one input

## 📝 Usage Examples

### Simple Queries (Uses Regex)
```
"Buy groceries tomorrow"
"Submit report by Friday"
"Call client next Monday"
```

### Complex Queries (Uses Gemini AI)
```
"I need to prepare the quarterly financial report for the board meeting next Thursday, 
but before that I should gather all the department updates by Tuesday, 
and also remember to book the conference room for the presentation."
```

### With Priority
```
"Finish the project urgently by Friday"
"This is not urgent, but I should review the document next week"
```

## 🎨 UI Features

### Parser Selection
- **Auto Mode**: System automatically chooses the best parser
- **Fast (Regex)**: Force regex parsing for speed
- **Smart (Gemini AI)**: Force AI parsing for complex tasks

### Real-time Recommendations
The UI shows what Auto mode will do:
- `🤖 Auto mode: Will use Fast (Regex) parser (Short & simple: 25 chars, straightforward task)`
- `🤖 Auto mode: Will use Gemini AI (Long input: 150 chars + multiple clauses detected)`

### Visual Feedback
- Color-coded recommendations (blue for regex, yellow for AI)
- Parser status indicators
- Task priority badges
- Confidence scores

## 📁 Project Structure

```
dtdl_task/
├── agents/
│   ├── hybrid_parser.py      # Main hybrid parser (auto-selects)
│   ├── regex_parser.py        # Fast regex-based parser
│   ├── intent_parser.py      # Gemini AI parser
│   ├── task_creator.py        # Task creation and formatting
│   └── orchestrator.py        # Workflow coordination
├── templates/
│   ├── base.html              # Base template
│   ├── index.html             # Home page
│   ├── create.html            # Create task page (with parser UI)
│   └── tasks.html             # View all tasks page
├── static/
│   ├── css/
│   │   └── style.css          # Styling
│   └── js/
│       └── main.js            # JavaScript utilities
├── tasks/                     # Task storage (JSON files)
├── app.py                     # Flask web application
├── main.py                    # CLI interface
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (create this)
└── README.md                  # This file
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with:
```
GEMINI_API_KEY=your-gemini-api-key
OPENAI_API_KEY=your-openai-key  # Optional
```

### Parser Thresholds

Default complexity threshold: **100 characters**

You can modify in `agents/hybrid_parser.py`:
```python
SIMPLE_THRESHOLD = 100  # Adjust as needed
```

## 🧪 Testing

Run the test suite:
```bash
python test_system.py
```

## 📊 Task Data Format

Tasks are stored as JSON files in the `tasks/` directory:

```json
{
  "id": "task_abc12345",
  "action": "prepare quarterly report",
  "priority": "high",
  "due_date_raw": "next Thursday",
  "due_date_formatted": "2025-11-13",
  "status": "pending",
  "created_at": "2025-11-06T14:14:32.997109",
  "updated_at": "2025-11-06T14:14:32.997109",
  "confidence": 0.95,
  "parser_used": "gemini (auto)"
}
```

## 🐛 Troubleshooting

### Gemini API Not Working
- Check your API key in `.env` file
- Verify the key is valid at [Google AI Studio](https://makersuite.google.com/app/apikey)
- Check console for error messages

### Parser Not Switching
- Ensure input is longer than 100 chars for AI parsing
- Check for complexity indicators (commas, "but", "before that", etc.)
- Verify Gemini API key is set correctly

### Port Already in Use
- Change port in `app.py`: `app.run(debug=True, port=5001)`
- Or kill the process using port 5001

## 🔮 Future Enhancements

- [ ] OpenAI integration
- [ ] Multi-task extraction from single input
- [ ] Task dependencies and relationships
- [ ] Recurring tasks
- [ ] Task categories/tags
- [ ] Search and filtering
- [ ] Export/import functionality

## 📄 License

This project is open source and available for use.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

---

**Built with:** Python, Flask, Gemini AI, Regex Patterns
