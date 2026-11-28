"""TaskFlow: Flask Web Application and REST API for SQE Assignment 3."""

import os
import re
import sqlite3
from functools import wraps
from flask import (
    Flask,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from logic import (
    VALID_PRIORITIES,
    VALID_ROLES,
    VALID_STATUSES,
    compute_sprint_workload,
    evaluate_task_policy,
    validate_task_payload,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB = os.path.join(BASE_DIR, "taskflow.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("TASKFLOW_SECRET", "sqe-taskflow-dev-key")
app.config["DATABASE"] = os.environ.get("TASKFLOW_DB", DEFAULT_DB)

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
USERNAME_REGEX = re.compile(r"^[A-Za-z0-9_]{3,20}$")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(app.config["DATABASE"])
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Member',
            status TEXT NOT NULL DEFAULT 'Active',
            failed_attempts INTEGER NOT NULL DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            priority TEXT NOT NULL DEFAULT 'Medium',
            status TEXT NOT NULL DEFAULT 'Todo',
            estimated_hours INTEGER NOT NULL DEFAULT 4,
            due_date TEXT DEFAULT '',
            approval_status TEXT NOT NULL DEFAULT 'Auto-Approved',
            capacity_flag TEXT NOT NULL DEFAULT 'Normal',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
        """
    )
    # Seed default demo accounts & sample tasks if empty
    cur = db.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        db.execute(
            "INSERT INTO users (username, email, password_hash, role, status) VALUES (?, ?, ?, ?, ?)",
            ("demo_user", "demo@taskflow.local", generate_password_hash("Pass@123"), "Member", "Active"),
        )
        db.execute(
            "INSERT INTO users (username, email, password_hash, role, status) VALUES (?, ?, ?, ?, ?)",
            ("lead_manager", "manager@taskflow.local", generate_password_hash("Admin@123"), "Manager", "Active"),
        )
        db.execute(
            """INSERT INTO tasks (user_id, title, description, priority, status, estimated_hours, due_date, approval_status, capacity_flag)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (1, "Design REST API Endpoints", "Define CRUD routes for TaskFlow", "High", "In Progress", 8, "2026-12-10", "Auto-Approved", "Normal"),
        )
        db.execute(
            """INSERT INTO tasks (user_id, title, description, priority, status, estimated_hours, due_date, approval_status, capacity_flag)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (1, "Write Selenium Automation Suite", "Automate login and task CRUD flows", "Medium", "Todo", 6, "2026-12-12", "Auto-Approved", "Normal"),
        )
        db.execute(
            """INSERT INTO tasks (user_id, title, description, priority, status, estimated_hours, due_date, approval_status, capacity_flag)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (2, "Database Migration Review", "Inspect SQLite schema indexes", "Low", "Done", 4, "2026-12-05", "Auto-Approved", "Normal"),
        )
    db.commit()
    db.close()


def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    db = get_db()
    return db.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required"}), 401
            return redirect(url_for("login_page"))
        return fn(*args, **kwargs)
    return wrapper


def serialize_task(row):
    return {
        "id": row["id"],
        "user_id": row["user_id"],
        "title": row["title"],
        "description": row["description"],
        "priority": row["priority"],
        "status": row["status"],
        "estimated_hours": row["estimated_hours"],
        "due_date": row["due_date"],
        "approval_status": row["approval_status"],
        "capacity_flag": row["capacity_flag"],
        "created_at": row["created_at"],
    }


def register_user_account(username, email, password, role="Member"):
    username = (username or "").strip()
    email = (email or "").strip().lower()
    password = password or ""
    role = role or "Member"

    if not USERNAME_REGEX.match(username):
        return None, "Username must be 3-20 alphanumeric or underscore characters."
    if not EMAIL_REGEX.match(email):
        return None, "Please enter a valid email address."
    if len(password) < 6:
        return None, "Password must be at least 6 characters long."
    if role not in VALID_ROLES:
        return None, "Role must be Member or Manager."

    db = get_db()
    existing = db.execute(
        "SELECT id FROM users WHERE username = ? OR email = ?", (username, email)
    ).fetchone()
    if existing:
        return None, "Username or email is already registered."

    cur = db.execute(
        "INSERT INTO users (username, email, password_hash, role, status, failed_attempts) VALUES (?, ?, ?, ?, 'Active', 0)",
        (username, email, generate_password_hash(password), role),
    )
    db.commit()
    user = db.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
    return user, None


def authenticate_user(username, password):
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE username = ?", ((username or "").strip(),)).fetchone()
    if not user:
        return None, "Invalid username or password.", 401

    if user["status"] == "Locked":
        return None, "Account locked after 3 failed login attempts. Please unlock your account.", 403

    if not check_password_hash(user["password_hash"], password or ""):
        attempts = user["failed_attempts"] + 1
        new_status = "Locked" if attempts >= 3 else "Active"
        db.execute(
            "UPDATE users SET failed_attempts = ?, status = ? WHERE id = ?",
            (attempts, new_status, user["id"]),
        )
        db.commit()
        if new_status == "Locked":
            return None, "Account locked after 3 failed login attempts. Please unlock your account.", 403
        return None, f"Invalid username or password. Attempt {attempts} of 3.", 401

    db.execute(
        "UPDATE users SET failed_attempts = 0, status = 'Active' WHERE id = ?",
        (user["id"],),
    )
    db.commit()
    refreshed = db.execute("SELECT * FROM users WHERE id = ?", (user["id"],)).fetchone()
    return refreshed, None, 200


# ---------------- Web UI Routes ----------------

@app.route("/")
@login_required
def dashboard():
    user = current_user()
    q = (request.args.get("q") or "").strip()
    status_filter = (request.args.get("status") or "").strip()
    priority_filter = (request.args.get("priority") or "").strip()

    tasks = query_tasks(q, status_filter, priority_filter)
    task_dicts = [serialize_task(t) for t in tasks]
    workload = compute_sprint_workload(task_dicts, capacity_limit=40)

    return render_template(
        "dashboard.html",
        user=user,
        tasks=task_dicts,
        workload=workload,
        q=q,
        status_filter=status_filter,
        priority_filter=priority_filter,
        priorities=VALID_PRIORITIES,
        statuses=VALID_STATUSES,
        error=request.args.get("error"),
        success=request.args.get("success"),
    )


@app.route("/register", methods=["GET", "POST"])
def register_page():
    if request.method == "POST":
        user, err = register_user_account(
            request.form.get("username"),
            request.form.get("email"),
            request.form.get("password"),
            request.form.get("role", "Member"),
        )
        if err:
            return render_template("register.html", error=err, form=request.form), 400
        return redirect(url_for("login_page", success="Registration successful! Please sign in."))
    return render_template("register.html", form={})


@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        user, err, code = authenticate_user(
            request.form.get("username"),
            request.form.get("password"),
        )
        if err:
            return render_template("login.html", error=err, username=request.form.get("username", "")), code
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        session["role"] = user["role"]
        return redirect(url_for("dashboard"))
    return render_template("login.html", success=request.args.get("success"))


@app.route("/logout")
def logout_page():
    session.clear()
    return redirect(url_for("login_page", success="You have been signed out."))


@app.route("/unlock", methods=["POST"])
def unlock_page():
    username = (request.form.get("username") or "").strip()
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if not user:
        return render_template("login.html", error="Account not found for unlock.", username=username), 404
    db.execute("UPDATE users SET status = 'Active', failed_attempts = 0 WHERE id = ?", (user["id"],))
    db.commit()
    return render_template("login.html", success=f"Account '{username}' unlocked. You may now log in.", username=username)


@app.route("/tasks/create", methods=["POST"])
@login_required
def create_task_ui():
    user = current_user()
    cleaned, err = validate_task_payload(request.form)
    if err:
        return redirect(url_for("dashboard", error=err))

    approval, capacity = evaluate_task_policy(
        user["role"], cleaned["priority"], cleaned["estimated_hours"]
    )
    db = get_db()
    db.execute(
        """INSERT INTO tasks (user_id, title, description, priority, status, estimated_hours, due_date, approval_status, capacity_flag)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user["id"],
            cleaned["title"],
            cleaned["description"],
            cleaned["priority"],
            cleaned["status"],
            cleaned["estimated_hours"],
            cleaned["due_date"],
            approval,
            capacity,
        ),
    )
    db.commit()
    return redirect(url_for("dashboard", success="Task created successfully."))


@app.route("/tasks/<int:task_id>/update", methods=["POST"])
@login_required
def update_task_ui(task_id):
    user = current_user()
    db = get_db()
    existing = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if not existing:
        return redirect(url_for("dashboard", error="Task not found."))

    cleaned, err = validate_task_payload(request.form)
    if err:
        return redirect(url_for("dashboard", error=err))

    approval, capacity = evaluate_task_policy(
        user["role"], cleaned["priority"], cleaned["estimated_hours"]
    )
    db.execute(
        """UPDATE tasks
           SET title = ?, description = ?, priority = ?, status = ?, estimated_hours = ?, due_date = ?, approval_status = ?, capacity_flag = ?
           WHERE id = ?""",
        (
            cleaned["title"],
            cleaned["description"],
            cleaned["priority"],
            cleaned["status"],
            cleaned["estimated_hours"],
            cleaned["due_date"],
            approval,
            capacity,
            task_id,
        ),
    )
    db.commit()
    return redirect(url_for("dashboard", success="Task updated successfully."))


@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task_ui(task_id):
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    return redirect(url_for("dashboard", success="Task deleted."))


def query_tasks(q="", status_filter="", priority_filter=""):
    db = get_db()
    sql = "SELECT * FROM tasks WHERE 1=1"
    params = []
    if q:
        sql += " AND (title LIKE ? OR description LIKE ?)"
        like_term = f"%{q}%"
        params.extend([like_term, like_term])
    if status_filter:
        sql += " AND status = ?"
        params.append(status_filter)
    if priority_filter:
        sql += " AND priority = ?"
        params.append(priority_filter)
    sql += " ORDER BY id DESC"
    return db.execute(sql, params).fetchall()


# ---------------- REST API Routes ----------------

@app.route("/api/health", methods=["GET"])
def api_health():
    db = get_db()
    count = db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    return jsonify({"status": "ok", "service": "TaskFlow API", "task_count": count}), 200


@app.route("/api/auth/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or {}
    user, err = register_user_account(
        data.get("username"),
        data.get("email"),
        data.get("password"),
        data.get("role", "Member"),
    )
    if err:
        return jsonify({"error": err}), 400
    return jsonify({
        "message": "User registered",
        "user": {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "role": user["role"],
            "status": user["status"],
        },
    }), 201


@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    user, err, code = authenticate_user(data.get("username"), data.get("password"))
    if err:
        return jsonify({"error": err}), code
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    session["role"] = user["role"]
    return jsonify({
        "message": "Login successful",
        "user": {
            "id": user["id"],
            "username": user["username"],
            "role": user["role"],
            "status": user["status"],
        },
    }), 200


@app.route("/api/auth/unlock", methods=["POST"])
def api_unlock():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if not user:
        return jsonify({"error": "User not found"}), 404
    db.execute("UPDATE users SET status = 'Active', failed_attempts = 0 WHERE id = ?", (user["id"],))
    db.commit()
    return jsonify({"message": f"Account {username} unlocked", "status": "Active"}), 200


@app.route("/api/auth/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"message": "Logged out"}), 200


@app.route("/api/tasks", methods=["GET"])
def api_list_tasks():
    q = (request.args.get("q") or "").strip()
    status_filter = (request.args.get("status") or "").strip()
    priority_filter = (request.args.get("priority") or "").strip()
    rows = query_tasks(q, status_filter, priority_filter)
    tasks = [serialize_task(r) for r in rows]
    workload = compute_sprint_workload(tasks, capacity_limit=40)
    return jsonify({"count": len(tasks), "workload": workload, "tasks": tasks}), 200


@app.route("/api/tasks/<int:task_id>", methods=["GET"])
def api_get_task(task_id):
    db = get_db()
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if not row:
        return jsonify({"error": "Task not found"}), 404
    return jsonify(serialize_task(row)), 200


@app.route("/api/tasks", methods=["POST"])
@login_required
def api_create_task():
    user = current_user()
    data = request.get_json(silent=True) or {}
    cleaned, err = validate_task_payload(data)
    if err:
        return jsonify({"error": err}), 400

    approval, capacity = evaluate_task_policy(
        user["role"], cleaned["priority"], cleaned["estimated_hours"]
    )
    db = get_db()
    cur = db.execute(
        """INSERT INTO tasks (user_id, title, description, priority, status, estimated_hours, due_date, approval_status, capacity_flag)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user["id"],
            cleaned["title"],
            cleaned["description"],
            cleaned["priority"],
            cleaned["status"],
            cleaned["estimated_hours"],
            cleaned["due_date"],
            approval,
            capacity,
        ),
    )
    db.commit()
    created = db.execute("SELECT * FROM tasks WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify({"message": "Task created", "task": serialize_task(created)}), 201


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
@login_required
def api_update_task(task_id):
    user = current_user()
    db = get_db()
    existing = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if not existing:
        return jsonify({"error": "Task not found"}), 404

    data = request.get_json(silent=True) or {}
    merged = {
        "title": data.get("title", existing["title"]),
        "description": data.get("description", existing["description"]),
        "priority": data.get("priority", existing["priority"]),
        "status": data.get("status", existing["status"]),
        "estimated_hours": data.get("estimated_hours", existing["estimated_hours"]),
        "due_date": data.get("due_date", existing["due_date"]),
    }
    cleaned, err = validate_task_payload(merged)
    if err:
        return jsonify({"error": err}), 400

    approval, capacity = evaluate_task_policy(
        user["role"], cleaned["priority"], cleaned["estimated_hours"]
    )
    db.execute(
        """UPDATE tasks
           SET title = ?, description = ?, priority = ?, status = ?, estimated_hours = ?, due_date = ?, approval_status = ?, capacity_flag = ?
           WHERE id = ?""",
        (
            cleaned["title"],
            cleaned["description"],
            cleaned["priority"],
            cleaned["status"],
            cleaned["estimated_hours"],
            cleaned["due_date"],
            approval,
            capacity,
            task_id,
        ),
    )
    db.commit()
    updated = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return jsonify({"message": "Task updated", "task": serialize_task(updated)}), 200


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
@login_required
def api_delete_task(task_id):
    db = get_db()
    existing = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if not existing:
        return jsonify({"error": "Task not found"}), 404
    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    return jsonify({"message": "Task deleted", "deleted_id": task_id}), 200


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=False, threaded=True)
