
import os
import mysql.connector

from dotenv import load_dotenv

load_dotenv()


def get_db_connection():
    """
    Establish and return a MySQL database connection.
    """

    connection = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT", 3306)),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE")
    )

    return connection


def add_task(title, description=None, due_date=None, priority="MEDIUM"):
    """Creates a task in DB"""
    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO tasks
        (title, description, due_date, priority)
        VALUES (%s, %s, %s, %s)
    """

    values = (title, description, due_date, priority)

    try:
        cursor.execute(query, values)
        connection.commit()

        return {
            "success": True,
            "task_id": cursor.lastrowid,
            "message": "Task created successfully"
        }

    except mysql.connector.Error as error:
        connection.rollback()
        return {
            "success": False,
            "message": str(error)
        }

    finally:
        cursor.close()
        connection.close()



def get_all_tasks():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM tasks ORDER BY created_at DESC"

    try:
        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()



def update_task(task_id, title, description, due_date, priority):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        UPDATE tasks
        SET title = %s,
            description = %s,
            due_date = %s,
            priority = %s
        WHERE id = %s
    """

    values = (title, description, due_date, priority, task_id)

    try:
        cursor.execute(query, values)
        connection.commit()

        return cursor.rowcount > 0

    except mysql.connector.Error:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

def delete_task(task_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = "DELETE FROM tasks WHERE id = %s"

    try:
        cursor.execute(query, (task_id,))
        connection.commit()

        return cursor.rowcount > 0

    except mysql.connector.Error:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def complete_task(task_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        UPDATE tasks
        SET status = 'COMPLETED'
        WHERE id = %s
    """

    try:
        cursor.execute(query, (task_id,))
        connection.commit()

        return cursor.rowcount > 0

    except mysql.connector.Error:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()



def get_pending_tasks():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM tasks
        WHERE status = 'PENDING'
        ORDER BY
            CASE priority
                WHEN 'HIGH' THEN 1
                WHEN 'MEDIUM' THEN 2
                WHEN 'LOW' THEN 3
                ELSE 4
            END,
            due_date ASC
    """

    try:
        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def search_tasks(keyword: str):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT id, title, description, due_date, priority, status
            FROM tasks
            WHERE title LIKE %s
            ORDER BY id DESC
        """

        cursor.execute(query, (f"%{keyword}%",))

        return cursor.fetchall()

    except Exception:
        raise

    finally:
        cursor.close()
        connection.close()