
from database.db import (
    get_db_connection,
    add_task,
    get_all_tasks,
    update_task,
    delete_task,
    complete_task
)


# 1. Test database connection
connection = get_db_connection()

if connection.is_connected():
    print("MySQL connected successfully!")

connection.close()


# 2. Add task
result = add_task(
    title="Learn LangGraph",
    description="Understand nodes and edges",
    due_date="2026-11-22",
    priority="HIGH"
)

print("Add Task:", result)


# 3. Retrieve tasks
tasks = get_all_tasks()

print("\nAll Tasks:")
for task in tasks:
    print(task)


# 4. Complete task
if result["success"]:
    task_id = result["task_id"]
    print("\nCompleted:", complete_task(task_id))


# 5. Update task
print(
    "\nUpdated:",
    update_task(
        task_id=1,
        title="Learn LangGraph Advanced",
        description="Understand conditional edges",
        due_date="2026-11-25",
        priority="HIGH"
    )
)


# 6. Delete task (optional test)
# print("Deleted:", delete_task(1))
