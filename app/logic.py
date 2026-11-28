"""Business logic and validation helpers for TaskFlow."""

VALID_PRIORITIES = ("Low", "Medium", "High", "Critical")
VALID_STATUSES = ("Todo", "In Progress", "Review", "Done")
VALID_ROLES = ("Member", "Manager")


def evaluate_task_policy(role, priority, estimated_hours):
    """Apply Decision Table rules for task approval and capacity flagging.

    Rules:
      - Critical priority by a Member requires review ('Pending Review');
        Managers and non-Critical tasks are 'Auto-Approved'.
      - Estimated hours > 20 triggers 'High Load'; otherwise 'Normal'.
    """
    if priority == "Critical" and role != "Manager":
        approval_status = "Pending Review"
    else:
        approval_status = "Auto-Approved"

    if estimated_hours > 20:
        capacity_flag = "High Load"
    else:
        capacity_flag = "Normal"

    return approval_status, capacity_flag


def compute_sprint_workload(tasks, capacity_limit):
    """Calculate total active workload and sprint health status.

    Selected for Task 2 (White-Box Testing): contains sequential statements,
    a for-loop, and single-predicate conditional branches.
    """
    total_hours = 0
    high_risk_count = 0

    for task in tasks:
        if task.get("status") != "Done":
            hours = task.get("estimated_hours", 0)
            total_hours += hours
            if task.get("priority") == "Critical":
                high_risk_count += 1
            elif hours > 20:
                high_risk_count += 1

    if total_hours == 0:
        sprint_status = "Empty"
    elif total_hours <= capacity_limit:
        if high_risk_count <= 2:
            sprint_status = "Balanced"
        else:
            sprint_status = "Risky"
    else:
        sprint_status = "Overloaded"

    return {
        "total_hours": total_hours,
        "high_risk_count": high_risk_count,
        "sprint_status": sprint_status,
    }


def validate_task_payload(data):
    """Validate task fields from form or JSON payload.

    Returns (cleaned_dict, error_message).
    """
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    priority = data.get("priority") or "Medium"
    status = data.get("status") or "Todo"
    due_date = (data.get("due_date") or "").strip()

    if len(title) < 3:
        return None, "Task title must be at least 3 characters long."

    if priority not in VALID_PRIORITIES:
        return None, f"Invalid priority. Must be one of: {', '.join(VALID_PRIORITIES)}."

    if status not in VALID_STATUSES:
        return None, f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}."

    try:
        estimated_hours = int(data.get("estimated_hours", 0))
    except (TypeError, ValueError):
        return None, "Estimated hours must be an integer."

    if estimated_hours < 1 or estimated_hours > 40:
        return None, "Estimated hours must be between 1 and 40."

    return {
        "title": title,
        "description": description,
        "priority": priority,
        "status": status,
        "estimated_hours": estimated_hours,
        "due_date": due_date,
    }, None
