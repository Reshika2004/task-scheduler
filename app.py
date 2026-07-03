"""
Task Scheduler Tool
A Flask + SQLite application for organizing tasks by due date, priority,
and category, with an at-a-glance dashboard of what's overdue, due today,
and upcoming.
"""
from datetime import date, datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tasks.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = "dev-secret-key-change-in-production"

db = SQLAlchemy(app)

PRIORITIES = ["low", "medium", "high", "urgent"]
STATUSES = ["pending", "in_progress", "done"]


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(80), default="general")
    priority = db.Column(db.String(20), default="medium")
    status = db.Column(db.String(20), default="pending")
    due_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def is_overdue(self):
        return self.due_date is not None and self.due_date < date.today() and self.status != "done"

    @property
    def is_due_today(self):
        return self.due_date == date.today() and self.status != "done"


def parse_date(value):
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%d").date()


@app.route("/")
def dashboard():
    status_filter = request.args.get("status", "")
    category_filter = request.args.get("category", "")
    priority_filter = request.args.get("priority", "")

    query = Task.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    if category_filter:
        query = query.filter_by(category=category_filter)
    if priority_filter:
        query = query.filter_by(priority=priority_filter)

    tasks = query.order_by(Task.due_date.is_(None), Task.due_date).all()

    today = date.today()
    overdue = [t for t in tasks if t.is_overdue]
    due_today = [t for t in tasks if t.is_due_today]
    upcoming = [t for t in tasks if t.due_date and t.due_date > today and t.status != "done"]
    no_date = [t for t in tasks if not t.due_date and t.status != "done"]
    done = [t for t in tasks if t.status == "done"]

    categories = sorted({t.category for t in Task.query.all() if t.category})

    return render_template(
        "dashboard.html",
        overdue=overdue,
        due_today=due_today,
        upcoming=upcoming,
        no_date=no_date,
        done=done,
        categories=categories,
        priorities=PRIORITIES,
        statuses=STATUSES,
        status_filter=status_filter,
        category_filter=category_filter,
        priority_filter=priority_filter,
    )


@app.route("/task/new", methods=["GET", "POST"])
def new_task():
    if request.method == "POST":
        task = Task(
            title=request.form["title"].strip(),
            description=request.form.get("description", "").strip(),
            category=request.form.get("category", "general").strip() or "general",
            priority=request.form.get("priority", "medium"),
            due_date=parse_date(request.form.get("due_date")),
        )
        db.session.add(task)
        db.session.commit()
        flash(f'Task "{task.title}" created', "success")
        return redirect(url_for("dashboard"))
    return render_template("task_form.html", task=None, priorities=PRIORITIES)


@app.route("/task/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    task = Task.query.get_or_404(task_id)
    if request.method == "POST":
        task.title = request.form["title"].strip()
        task.description = request.form.get("description", "").strip()
        task.category = request.form.get("category", "general").strip() or "general"
        task.priority = request.form.get("priority", "medium")
        task.due_date = parse_date(request.form.get("due_date"))
        db.session.commit()
        flash("Task updated", "success")
        return redirect(url_for("dashboard"))
    return render_template("task_form.html", task=task, priorities=PRIORITIES)


@app.route("/task/<int:task_id>/status", methods=["POST"])
def update_status(task_id):
    task = Task.query.get_or_404(task_id)
    new_status = request.form.get("status")
    if new_status in STATUSES:
        task.status = new_status
        db.session.commit()
    return redirect(request.referrer or url_for("dashboard"))


@app.route("/task/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash("Task deleted", "info")
    return redirect(url_for("dashboard"))


def init_db():
    with app.app_context():
        db.create_all()


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5001)
