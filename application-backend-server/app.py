from flask import Flask, jsonify, render_template_string, request
import time, requests, os
import json
import mysql.connector
from jose import jwt

ISSUER   = os.getenv("OIDC_ISSUER", "http://localhost:8081/realms/master")
AUDIENCE = os.getenv("OIDC_AUDIENCE", "flask-app")
JWKS_URL = f"{ISSUER}/protocol/openid-connect/certs"

_JWKS = None; _TS = 0

html_template_JSON = """
<!DOCTYPE html>
<html>
<head>
    <title>Student List</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        h2 { color: #4B0082; } /* Màu tím đậm */
        table { width: 100%; border-collapse: collapse; margin-top: 20px; border-radius: 8px; overflow: hidden; }
        th { background-color: #6A5ACD; color: white; padding: 12px; text-align: left; }
        td { padding: 12px; border-bottom: 1px solid #ddd; }
        tr:nth-child(even) { background-color: #f9f9f9; }
        tr:hover { background-color: #f1f1f1; }
    </style>
</head>
<body>
    <h2>Danh sách sinh viên</h2>
    <table>
        <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Major</th>
            <th>GPA</th>
        </tr>
        {% for s in students %}
        <tr>
            <td>{{ s.id }}</td>
            <td>{{ s.name }}</td>
            <td>{{ s.major }}</td>
            <td>{{ s.gpa }}</td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""


html_template_DB = """
<!DOCTYPE html>
<html>
<head>
    <title>Student List</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        h2 { color: #017c02; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; border-radius: 8px; overflow: hidden; }
        th { background-color: #017c02; color: white; padding: 12px; text-align: left; }
        td { padding: 12px; border-bottom: 1px solid #ddd; }
        tr:nth-child(even) { background-color: #f9f9f9; }
        tr:hover { background-color: #f1f1f1; }
    </style>
</head>
<body>
    <h2>Danh sách sinh viên (Database)</h2>
    <table>
        <tr>
            <th>#</th>
            <th>Student ID</th>
            <th>Full Name</th>
            <th>DOB</th>
            <th>Major</th>
        </tr>
        {% for s in students %}
        <tr>
            <td>{{ loop.index }}</td>
            <td>{{ s.student_id }}</td>
            <td>{{ s.fullname }}</td>
            <td>{{ s.dob }}</td>
            <td>{{ s.major }}</td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""


def get_jwks():
    global _JWKS, _TS
    now = time.time()
    if not _JWKS or now - _TS > 600:
        _JWKS = requests.get(JWKS_URL, timeout=5).json()
        _TS = now
    return _JWKS

app = Flask(__name__)

@app.get("/hello")
def hello(): return jsonify({"message": "Hello from App Server!"})

@app.get("/secure")
def secure():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return jsonify({"error": "Missing Bearer Token"}), 401
    token = auth.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, get_jwks(), algorithms=["RS256"], audience=AUDIENCE, issuer=ISSUER)
        return jsonify({
            "message": "Secure resource OK",
            "preferred_username": payload.get("preferred_username"),})
    except Exception as e:
        return jsonify({
            "error": str(e),
            "auth": auth, 
            "token": token}), 401

@app.get("/student")
def student():
    with open("student.json") as f:
        students = json.load(f)
    return jsonify(students)

@app.get("/student/table")
def student_table():
    with open("student.json") as f:
        students = json.load(f)
    return render_template_string(html_template_JSON, students=students)

@app.get("/student-db")
def student_db():
    try:
        conn = mysql.connector.connect (
            host="relational-database-server",
            user="root",
            password=os.getenv("SQL_PASSWORD"),
            database="studentdb"
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT student_id, fullname, dob, major FROM students")
        students = cursor.fetchall()
        cursor.close()
        conn.close()
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals():
            conn.close()

    return jsonify(students)

@app.get("/student-db/table")
def student_db_table():
    try:
        conn = mysql.connector.connect (
            host="relational-database-server",
            user="root",
            password=os.getenv("SQL_PASSWORD", "root"), # Nhập password từ file .env
            database="studentdb"
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT student_id, fullname, dob, major FROM students")
        students = cursor.fetchall()
        cursor.close()
        conn.close()
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if 'conn' in locals():
            conn.close()
    return render_template_string(html_template_DB, students=students)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8081)