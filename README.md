# Task Scheduler Tool

A Flask + SQLite task management dashboard that automatically groups your
tasks into **Overdue**, **Due Today**, **Upcoming**, **No Due Date**, and
**Done** — so you always know what needs attention first.

## Features

- Create, edit, and delete tasks with title, description, category, priority, and due date
- Automatic dashboard grouping by urgency (overdue / due today / upcoming / done)
- Priority levels (`low`, `medium`, `high`, `urgent`) with color-coded left border
- Inline status updates (pending → in progress → done) without leaving the page
- Filter tasks by status, priority, or category
- Clean, responsive, dark-themed UI

## Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLite via Flask-SQLAlchemy
- **Frontend:** Jinja2 templates, vanilla CSS

## Getting Started

```bash
git clone https://github.com/Reshika2004/task-scheduler.git
cd task-scheduler

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt
python app.py
```

Visit `http://127.0.0.1:5001` in your browser. The SQLite database
(`tasks.db`) is created automatically on first run.

## Project Structure

```
task-scheduler/
├── app.py                 # Flask app, models, and routes
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   └── task_form.html
└── static/
    └── style.css
```

## Possible Extensions

- Email/push reminders via a background scheduler (e.g. APScheduler)
- Recurring tasks
- Drag-and-drop reordering / kanban view
- Multi-user support with authentication

## License

MIT
