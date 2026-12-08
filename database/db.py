import sqlite3
import json
from datetime import datetime

from config import DATABASE_PATH


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():
    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=30
    )

    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# INITIALIZE DATABASE
# ============================================================

def init_db():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS nexus_projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                domain TEXT,
                complexity TEXT,
                project_data TEXT,
                results TEXT,
                created_at TEXT
            )
        """)

        connection.commit()

    finally:
        connection.close()


# ============================================================
# SAVE PROJECT
# ============================================================

def save_project(project, results):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        project_name = (
            project.get("name")
            or project.get("project_name")
            or "Untitled Project"
        )

        cursor.execute("""
            INSERT INTO nexus_projects (
                name,
                domain,
                complexity,
                project_data,
                results,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            project_name,
            project.get("domain", ""),
            project.get("complexity", ""),
            json.dumps(project, ensure_ascii=False),
            json.dumps(results, ensure_ascii=False),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        project_id = cursor.lastrowid

        connection.commit()

        return project_id

    finally:
        connection.close()


# ============================================================
# GET ALL PROJECTS
# ============================================================

def get_all_projects():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM nexus_projects
            ORDER BY id DESC
        """)

        rows = cursor.fetchall()

        projects = []

        for row in rows:
            project = dict(row)

            try:
                project["project"] = json.loads(
                    project["project_data"] or "{}"
                )
            except (TypeError, json.JSONDecodeError):
                project["project"] = {}

            try:
                project["results"] = json.loads(
                    project["results"] or "{}"
                )
            except (TypeError, json.JSONDecodeError):
                project["results"] = {}

            projects.append(project)

        return projects

    finally:
        connection.close()


# ============================================================
# GET PROJECT BY ID
# ============================================================

def get_project_by_id(project_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM nexus_projects
            WHERE id = ?
        """, (project_id,))

        row = cursor.fetchone()

        if row is None:
            return None

        project = dict(row)

        try:
            project["project"] = json.loads(
                project["project_data"] or "{}"
            )
        except (TypeError, json.JSONDecodeError):
            project["project"] = {}

        try:
            project["results"] = json.loads(
                project["results"] or "{}"
            )
        except (TypeError, json.JSONDecodeError):
            project["results"] = {}

        return project

    finally:
        connection.close()


# ============================================================
# DELETE PROJECT
# ============================================================

def delete_project(project_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM nexus_projects
            WHERE id = ?
        """, (project_id,))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


# ============================================================
# COMPATIBILITY ALIASES
# ============================================================

# These aliases allow older app.py versions to work too.

initialize_database = init_db
get_project = get_project_by_id