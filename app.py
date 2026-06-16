from flask import Flask, jsonify, render_template, request
import sqlite3
import os
from chatterbot import ChatBot
from chatterbot.trainers import ListTrainer

app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), "database.sqlite3")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prompt TEXT NOT NULL,
            response TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

bot = ChatBot(
    "StudentBot",
    storage_adapter="chatterbot.storage.SQLStorageAdapter",
    database_uri="sqlite:///chatbot_db.sqlite3"
)


trainer = ListTrainer(bot)

trainer.train([
    "Hi","Hello!",
    "Hello","Hi there!",
    "Hey","Hello!",
    "How are you?","I am doing well. How about you?",
    "What is your name?","My name is StudentBot.",
    "Who created you?","I was created using Python Flask and ChatterBot.",
    "Are you human?","No, I am a chatbot.",
    "What can you do?","I can answer questions about programming, education and general topics.",
    "Good morning","Good morning!",
    "Good afternoon","Good afternoon!",
    "Good evening","Good evening!",
    "Bye","Goodbye! Have a nice day.",
    "Thank you","You're welcome.",
    "What is Python?","Python is a high-level programming language.",
    "What is Flask?","Flask is a lightweight Python web framework.",
    "What is HTML?","HTML is used to structure web pages.",
    "What is CSS?","CSS is used to style web pages.",
    "What is JavaScript?","JavaScript adds interactivity to websites.",
    "What is SQL?","SQL is used to manage relational databases.",
    "What is machine learning?","Machine learning enables computers to learn from data.",
    "What is AI?","Artificial Intelligence enables machines to perform tasks that normally require human intelligence.",
    "What is data science?","Data science combines statistics, programming and domain knowledge to analyze data.",
    "What is Git?","Git is a version control system.",
    "What is GitHub?","GitHub is a platform for hosting Git repositories.",
    "Tell me a joke","Why do programmers prefer dark mode? Because light attracts bugs.",
    "What is an interview?","An interview is a conversation used to evaluate a candidate for a role.",
    "What is OOP?","Object-oriented programming organizes code using classes and objects."
])


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/history", methods=["GET"])
def get_history():
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM chat_history ORDER BY id DESC LIMIT 20").fetchall()
    conn.close()
    return jsonify({"history":[dict(r) for r in rows]})

@app.route("/history", methods=["DELETE"])
def clear_history():
    conn = get_db_connection()
    conn.execute("DELETE FROM chat_history")
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = data.get("message","").strip()
    if not user_message:
        return jsonify({"response":"Please enter a message."})

    bot_response = str(bot.get_response(user_message))

    conn = get_db_connection()
    cur = conn.execute(
        "INSERT INTO chat_history (prompt,response) VALUES (?,?)",
        (user_message, bot_response)
    )
    conn.commit()
    hid = cur.lastrowid
    conn.close()

    return jsonify({"response":bot_response,"history_id":hid})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)
