#!/Library/Frameworks/Python.framework/Versions/3.11/bin/python3

import cgi
import html
import http.cookies
import json
import os

import mysql.connector
import ollama


# ============================================================
# CONFIG
# ============================================================

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "Ai_student"
}

OLLAMA_MODEL = "llama3.2"

INDEX_URL = "/EduMind_AI/index.py"
LOGIN_URL = "/EduMind_AI/Edumind_login.py"


# ============================================================
# FORM
# ============================================================

form = cgi.FieldStorage()


# ============================================================
# COOKIE
# ============================================================

cookie = http.cookies.SimpleCookie(
    os.environ.get("HTTP_COOKIE", "")
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_user_id():

    if "user_id" not in cookie:
        return None

    try:
        return int(cookie["user_id"].value)

    except (ValueError, TypeError):
        return None


def redirect(url):

    print("Status: 302 Found")
    print(f"Location: {url}")
    print()


def json_response(data, status=None):

    if status:
        print(f"Status: {status}")

    print(
        "Content-Type: application/json; charset=UTF-8"
    )

    print()

    print(
        json.dumps(
            data,
            ensure_ascii=False
        )
    )


def escape_text(value):

    if value is None:
        return ""

    return html.escape(
        str(value),
        quote=False
    )


def get_database():

    return mysql.connector.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"]
    )


# ============================================================
# GET LOGGED-IN USER
# ============================================================

user_id = get_user_id()


if user_id is None:

    if form.getfirst("ajax") == "1":

        json_response(
            {
                "success": False,
                "message": "Please login again."
            },
            "401 Unauthorized"
        )

    else:

        redirect(LOGIN_URL)

    raise SystemExit


# ============================================================
# DATABASE CONNECTION
# ============================================================

try:

    db = get_database()
    cursor = db.cursor()

except Exception as error:

    if form.getfirst("ajax") == "1":

        json_response(
            {
                "success": False,
                "message": "Database connection failed."
            },
            "500 Internal Server Error"
        )

    else:

        print(
            "Content-Type: text/html; charset=UTF-8"
        )

        print()

        print("""
        <h2>Database Connection Failed</h2>
        """)

        print(
            f"<p>{escape_text(error)}</p>"
        )

    raise SystemExit


# ============================================================
# GET USER DETAILS
# ============================================================

cursor.execute(
    """
    SELECT
        id,
        name,
        email
    FROM users
    WHERE id = %s
    """,
    (user_id,)
)

user = cursor.fetchone()


if not user:

    cursor.close()
    db.close()

    redirect(LOGIN_URL)

    raise SystemExit


user_id = user[0]
user_name = user[1]
user_email = user[2]


# ============================================================
# LOGOUT
# ============================================================

if form.getfirst("logout") == "1":

    cursor.close()
    db.close()

    print("Status: 302 Found")

    print(
        "Set-Cookie: user_id=; "
        "Path=/; "
        "Max-Age=0; "
        "HttpOnly"
    )

    print(
        f"Location: {LOGIN_URL}"
    )

    print()

    raise SystemExit


# ============================================================
# GET CHAT ID
# ============================================================

chat_id = form.getfirst("chat_id")


if chat_id:

    try:

        chat_id = int(chat_id)

    except (ValueError, TypeError):

        chat_id = None

else:

    chat_id = None


# ============================================================
# NEW CHAT
# ============================================================

if form.getfirst("new_chat"):

    try:

        # IMPORTANT:
        # user_id is stored in DATABASE

        cursor.execute(
            """
            INSERT INTO chat_sessions
            (
                title,
                user_id
            )
            VALUES
            (
                %s,
                %s
            )
            """,
            (
                "New Chat",
                user_id
            )
        )

        db.commit()

        new_chat_id = cursor.lastrowid

        cursor.close()
        db.close()

        redirect(
            f"{INDEX_URL}?chat_id={new_chat_id}"
        )

        raise SystemExit

    except Exception as error:

        db.rollback()

        cursor.close()
        db.close()

        print(
            "Content-Type: text/html; charset=UTF-8"
        )

        print()

        print(
            "<h2>Unable to create chat</h2>"
        )

        print(
            f"<p>{escape_text(error)}</p>"
        )

        raise SystemExit


# ============================================================
# GET USER CHAT SESSIONS
# ============================================================

cursor.execute(
    """
    SELECT
        id,
        title
    FROM chat_sessions
    WHERE user_id = %s
    ORDER BY id DESC
    """,
    (user_id,)
)

chat_sessions = cursor.fetchall()


# ============================================================
# GET CURRENT CHAT
# ============================================================

current_chat = None


if chat_id is not None:

    cursor.execute(
        """
        SELECT
            id,
            title
        FROM chat_sessions
        WHERE id = %s
        AND user_id = %s
        """,
        (
            chat_id,
            user_id
        )
    )

    current_chat = cursor.fetchone()


# ============================================================
# CREATE FIRST CHAT
# ============================================================

if current_chat is None:

    if chat_sessions:

        chat_id = chat_sessions[0][0]

        current_chat = chat_sessions[0]

    else:

        # IMPORTANT:
        # First chat also stores user_id

        cursor.execute(
            """
            INSERT INTO chat_sessions
            (
                title,
                user_id
            )
            VALUES
            (
                %s,
                %s
            )
            """,
            (
                "New Chat",
                user_id
            )
        )

        db.commit()

        chat_id = cursor.lastrowid

        current_chat = (
            chat_id,
            "New Chat"
        )


# ============================================================
# AJAX SEND QUESTION
# ============================================================

if form.getfirst("ajax") == "1":

    question = form.getfirst(
        "question",
        ""
    ).strip()


    if not question:

        cursor.close()
        db.close()

        json_response(
            {
                "success": False,
                "message": "Please enter a question."
            },
            "400 Bad Request"
        )

        raise SystemExit


    try:

        # ====================================================
        # STEP 1
        # INSERT QUESTION IMMEDIATELY
        # ====================================================

        cursor.execute(
            """
            INSERT INTO questions
            (
                question,
                answer,
                category,
                session_id
            )
            VALUES
            (
                %s,
                %s,
                %s,
                %s
            )
            """,
            (
                question,
                "",
                "general",
                chat_id
            )
        )

        db.commit()

        question_id = cursor.lastrowid


        # ====================================================
        # STEP 2
        # ASK OLLAMA
        # ====================================================

        try:

            response = ollama.chat(
                model=OLLAMA_MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": question
                    }
                ]
            )

            answer = response[
                "message"
            ][
                "content"
            ]


        except Exception as ollama_error:

            answer = (
                "Sorry, I could not generate "
                "an answer right now.\n\n"
                "Ollama Error: "
                + str(ollama_error)
            )


        # ====================================================
        # STEP 3
        # UPDATE SAME QUESTION ROW
        # ====================================================

        cursor.execute(
            """
            UPDATE questions
            SET answer = %s
            WHERE id = %s
            """,
            (
                answer,
                question_id
            )
        )

        db.commit()


        # ====================================================
        # STEP 4
        # UPDATE CHAT TITLE
        # ====================================================

        cursor.execute(
            """
            SELECT
                COUNT(*)
            FROM questions
            WHERE session_id = %s
            """,
            (chat_id,)
        )

        question_count = cursor.fetchone()[0]


        if question_count == 1:

            title = question[:40]

            if len(question) > 40:
                title += "..."


            cursor.execute(
                """
                UPDATE chat_sessions
                SET title = %s
                WHERE id = %s
                AND user_id = %s
                """,
                (
                    title,
                    chat_id,
                    user_id
                )
            )

            db.commit()


        # ====================================================
        # CLOSE DB
        # ====================================================

        cursor.close()
        db.close()


        # ====================================================
        # RETURN JSON
        # ====================================================

        json_response(
            {
                "success": True,
                "question_id": question_id,
                "chat_id": chat_id,
                "question": question,
                "answer": answer
            }
        )

        raise SystemExit


    except Exception as error:

        db.rollback()

        cursor.close()
        db.close()

        json_response(
            {
                "success": False,
                "message": str(error)
            },
            "500 Internal Server Error"
        )

        raise SystemExit


# ============================================================
# GET QUESTIONS FOR CURRENT CHAT
# ============================================================

cursor.execute(
    """
    SELECT
        id,
        question,
        answer,
        created_at
    FROM questions
    WHERE session_id = %s
    ORDER BY id ASC
    """,
    (chat_id,)
)

questions = cursor.fetchall()


# ============================================================
# CLOSE DATABASE
# ============================================================

cursor.close()
db.close()


# ============================================================
# MESSAGE HTML
# ============================================================

messages_html = ""


for item in questions:

    question_text = escape_text(
        item[1]
    )

    answer_text = escape_text(
        item[2]
    )

    created_at = escape_text(
        item[3]
    )


    messages_html += f"""

    <div class="message">

        <div class="user-message">

            <div class="question-text">
                {question_text}
            </div>

        </div>


        <div class="ai-message">

            <div class="answer-icon">
                ✦
            </div>

            <div class="answer-box">

                <div class="answer-title">

                    <span class="ai-dot"></span>

                    AI ANSWER

                </div>

                <div class="answer-content">
                    {answer_text}
                </div>

                <div class="date">
                    {created_at}
                </div>

            </div>

        </div>

    </div>

    """


# ============================================================
# WELCOME MESSAGE
# ============================================================

if not messages_html:

    messages_html = """

    <div class="welcome">

        <div class="welcome-icon">
            ✦
        </div>

        <div class="welcome-badge">
            AI STUDENT ASSISTANT
        </div>

        <h1>
            Learn Smarter with
            <span>EduMind AI</span>
        </h1>

        <p>
            Ask questions, explore concepts
            and learn with your AI assistant.
        </p>

    </div>

    """


# ============================================================
# HISTORY HTML
# ============================================================

history_html = ""


for chat in chat_sessions:

    item_id = chat[0]

    title = html.escape(
        str(chat[1]),
        quote=True
    )


    active = ""


    if item_id == chat_id:

        active = " active"


    history_html += f"""

    <a
        href="{INDEX_URL}?chat_id={item_id}"
        class="history-item{active}"
    >

        <span class="history-icon">
            💬
        </span>

        <span class="history-text">
            {title}
        </span>

    </a>

    """


# ============================================================
# USER DATA
# ============================================================

safe_name = html.escape(
    str(user_name),
    quote=True
)

safe_email = html.escape(
    str(user_email),
    quote=True
)


# ============================================================
# HTML
# ============================================================

print(
    "Content-Type: text/html; charset=UTF-8"
)

print()


print(f"""

<!DOCTYPE html>

<html lang="en">

<head>

<meta charset="UTF-8">

<meta
    name="viewport"
    content="width=device-width, initial-scale=1.0"
>

<title>EduMind AI</title>


<style>


* {{
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}}


html,
body {{
    width: 100%;
    height: 100%;
}}


body {{
    font-family: Arial, sans-serif;

    background: #f6f8fc;

    color: #1f2937;

    overflow: hidden;
}}


a {{
    text-decoration: none;
}}


/* ==========================================================
   APP
========================================================== */

.app {{
    display: flex;

    width: 100%;
    height: 100vh;
}}


/* ==========================================================
   SIDEBAR
========================================================== */

.sidebar {{
    width: 270px;

    height: 100vh;

    flex-shrink: 0;

    display: flex;
    flex-direction: column;

    padding: 18px;

    background: #111827;

    color: white;
}}


/* ==========================================================
   LOGO
========================================================== */

.sidebar-logo {{
    display: flex;
    align-items: center;

    gap: 10px;

    margin-bottom: 25px;

    font-size: 20px;

    font-weight: bold;
}}


.sidebar-logo-icon {{
    width: 38px;
    height: 38px;

    display: flex;
    align-items: center;
    justify-content: center;

    border-radius: 11px;

    background: #2563eb;

    color: white;

    font-size: 19px;
}}


/* ==========================================================
   NEW CHAT
========================================================== */

.new-chat {{
    width: 100%;

    height: 46px;

    border: 1px solid #374151;

    border-radius: 10px;

    background: #1f2937;

    color: white;

    font-size: 14px;

    font-weight: 600;

    cursor: pointer;
}}


.new-chat:hover {{
    background: #374151;
}}


/* ==========================================================
   HISTORY
========================================================== */

.history-title {{
    margin-top: 28px;

    margin-bottom: 12px;

    color: #9ca3af;

    font-size: 10px;

    font-weight: bold;

    letter-spacing: .8px;

    text-transform: uppercase;
}}


.history {{
    flex: 1;

    min-height: 0;

    overflow-y: auto;
}}


.history-item {{
    width: 100%;

    min-height: 42px;

    display: flex;
    align-items: center;

    gap: 9px;

    padding: 9px 10px;

    margin-bottom: 3px;

    border-radius: 9px;

    color: #cbd5e1;

    font-size: 13px;
}}


.history-item:hover,
.history-item.active {{
    background: #1f2937;

    color: white;
}}


.history-icon {{
    flex-shrink: 0;
}}


.history-text {{
    min-width: 0;

    overflow: hidden;

    text-overflow: ellipsis;

    white-space: nowrap;
}}


/* ==========================================================
   SIDEBAR FOOTER
========================================================== */

.sidebar-footer {{
    margin-top: 15px;

    padding-top: 15px;

    border-top: 1px solid #374151;
}}


.user-info {{
    margin-bottom: 12px;

    color: #d1d5db;

    font-size: 13px;

    line-height: 1.5;

    overflow: hidden;
}}


.user-info span {{
    color: #9ca3af;

    font-size: 11px;
}}


.logout-btn {{
    width: 100%;

    padding: 10px;

    border: 0;

    border-radius: 9px;

    background: #dc2626;

    color: white;

    font-size: 12px;

    font-weight: bold;

    cursor: pointer;
}}


.logout-btn:hover {{
    background: #b91c1c;
}}


/* ==========================================================
   MAIN
========================================================== */

.main {{
    flex: 1;

    min-width: 0;

    height: 100vh;

    display: flex;

    flex-direction: column;
}}


/* ==========================================================
   TOPBAR
========================================================== */

.topbar {{
    height: 70px;

    flex-shrink: 0;

    display: flex;

    align-items: center;

    justify-content: space-between;

    padding: 0 30px;

    background: white;

    border-bottom: 1px solid #e5e7eb;
}}


.topbar-title {{
    display: flex;

    align-items: center;

    gap: 11px;
}}


.topbar-icon {{
    width: 40px;
    height: 40px;

    display: flex;

    align-items: center;

    justify-content: center;

    border-radius: 12px;

    background: #eff6ff;

    color: #2563eb;

    font-size: 18px;
}}


.topbar-title h2 {{
    color: #111827;

    font-size: 16px;
}}


.topbar-title p {{
    margin-top: 3px;

    color: #9ca3af;

    font-size: 11px;
}}


.online-status {{
    color: #16a34a;

    font-size: 12px;

    font-weight: bold;
}}


/* ==========================================================
   CHAT
========================================================== */

.chat-wrapper {{
    flex: 1;

    min-height: 0;

    display: flex;

    flex-direction: column;
}}


.chat-body {{
    flex: 1;

    min-height: 0;

    overflow-y: auto;

    padding: 30px 35px;
}}


.message {{
    width: 100%;

    max-width: 900px;

    margin: 0 auto 28px;
}}


/* ==========================================================
   QUESTION
========================================================== */

.user-message {{
    display: flex;

    justify-content: flex-end;

    margin-bottom: 12px;
}}


.question-text {{
    max-width: 70%;

    padding: 10px 14px;

    border-radius: 16px 16px 4px 16px;

    background: #2563eb;

    color: white;

    font-size: 14px;

    line-height: 1.5;

    white-space: pre-wrap;

    word-break: break-word;
}}


/* ==========================================================
   ANSWER
========================================================== */

.ai-message {{
    display: flex;

    align-items: flex-start;

    gap: 10px;
}}


.answer-icon {{
    width: 36px;
    height: 36px;

    flex-shrink: 0;

    display: flex;

    align-items: center;

    justify-content: center;

    border: 1px solid #dbeafe;

    border-radius: 11px;

    background: #eff6ff;

    color: #2563eb;
}}


.answer-box {{
    max-width: 82%;

    padding: 16px 18px;

    border: 1px solid #e3e8f0;

    border-radius: 6px 18px 18px 18px;

    background: white;

    box-shadow:
        0 7px 24px
        rgba(15, 23, 42, .045);
}}


.answer-title {{
    display: flex;

    align-items: center;

    gap: 7px;

    margin-bottom: 9px;

    color: #2563eb;

    font-size: 10px;

    font-weight: bold;

    letter-spacing: .7px;
}}


.ai-dot {{
    width: 6px;
    height: 6px;

    border-radius: 50%;

    background: #2563eb;
}}


.answer-content {{
    color: #374151;

    font-size: 14px;

    line-height: 1.75;

    white-space: pre-wrap;

    word-break: break-word;
}}


.date {{
    margin-top: 10px;

    color: #9ca3af;

    font-size: 10px;
}}


/* ==========================================================
   THINKING
========================================================== */

.thinking-message {{
    width: 100%;

    max-width: 900px;

    margin: 0 auto 25px;

    display: flex;

    align-items: flex-start;

    gap: 10px;
}}


.thinking-icon {{
    width: 36px;
    height: 36px;

    flex-shrink: 0;

    display: flex;

    align-items: center;

    justify-content: center;

    border: 1px solid #dbeafe;

    border-radius: 11px;

    background: #eff6ff;

    color: #2563eb;
}}


.thinking-box {{
    display: flex;

    align-items: center;

    gap: 10px;

    padding: 13px 17px;

    border: 1px solid #e3e8f0;

    border-radius: 6px 18px 18px 18px;

    background: white;
}}


.thinking-text {{
    color: #64748b;

    font-size: 14px;

    font-weight: 500;
}}


.thinking-dots {{
    display: flex;

    align-items: center;

    gap: 4px;
}}


.thinking-dot {{
    width: 5px;
    height: 5px;

    border-radius: 50%;

    background: #2563eb;

    animation:
        thinking 1.2s
        infinite
        ease-in-out;
}}


.thinking-dot:nth-child(2) {{
    animation-delay: .15s;
}}


.thinking-dot:nth-child(3) {{
    animation-delay: .30s;
}}


@keyframes thinking {{

    0%,
    60%,
    100% {{
        opacity: .25;

        transform: translateY(0);
    }}

    30% {{
        opacity: 1;

        transform: translateY(-3px);
    }}

}}


/* ==========================================================
   WELCOME
========================================================== */

.welcome {{
    width: 100%;

    min-height: 100%;

    display: flex;

    flex-direction: column;

    align-items: center;

    justify-content: center;

    padding: 40px 20px;

    text-align: center;
}}


.welcome-icon {{
    width: 68px;
    height: 68px;

    display: flex;

    align-items: center;

    justify-content: center;

    margin-bottom: 17px;

    border-radius: 20px;

    background: #eff6ff;

    color: #2563eb;

    font-size: 30px;
}}


.welcome-badge {{
    margin-bottom: 10px;

    color: #2563eb;

    font-size: 10px;

    font-weight: bold;

    letter-spacing: 1.3px;
}}


.welcome h1 {{
    margin-bottom: 9px;

    color: #111827;

    font-size: 30px;
}}


.welcome h1 span {{
    color: #2563eb;
}}


.welcome p {{
    max-width: 500px;

    color: #9ca3af;

    font-size: 14px;

    line-height: 1.6;
}}


/* ==========================================================
   INPUT
========================================================== */

.input-area {{
    flex-shrink: 0;

    padding: 14px 30px 20px;

    background: #f6f8fc;
}}


.input-container {{
    width: 100%;

    max-width: 850px;

    margin: auto;
}}


.input-box {{
    min-height: 58px;

    display: flex;

    align-items: flex-end;

    gap: 10px;

    padding: 7px 7px 7px 17px;

    border: 1px solid #d5dce7;

    border-radius: 18px;

    background: white;

    box-shadow:
        0 8px 25px
        rgba(15, 23, 42, .06);
}}


.input-box:focus-within {{
    border-color: #8db6f8;

    box-shadow:
        0 0 0 4px
        rgba(37, 99, 235, .07);
}}


textarea {{
    flex: 1;

    min-width: 0;

    min-height: 43px;

    max-height: 130px;

    padding: 10px 2px;

    border: 0;

    outline: 0;

    resize: none;

    background: transparent;

    color: #1f2937;

    font-size: 14px;

    line-height: 23px;
}}


textarea::placeholder {{
    color: #9ca3af;
}}


.send-button {{
    width: 44px;
    height: 44px;

    flex-shrink: 0;

    display: flex;

    align-items: center;

    justify-content: center;

    border: 0;

    border-radius: 50%;

    background: #2563eb;

    color: white;

    font-size: 18px;

    font-weight: bold;

    cursor: pointer;
}}


.send-button:hover {{
    background: #1d4ed8;
}}


.send-button:disabled {{
    background: #93b4ee;

    cursor: not-allowed;
}}


.input-note {{
    margin-top: 7px;

    color: #9ca3af;

    font-size: 10px;

    text-align: center;
}}


/* ==========================================================
   MOBILE
========================================================== */

@media (max-width: 700px) {{

    .sidebar {{
        display: none;
    }}

    .topbar {{
        height: 62px;

        padding: 0 15px;
    }}

    .topbar-icon {{
        display: none;
    }}

    .chat-body {{
        padding: 20px 15px;
    }}

    .question-text {{
        max-width: 85%;
    }}

    .answer-box {{
        max-width: 88%;
    }}

    .input-area {{
        padding: 10px 12px 14px;
    }}

}}


</style>

</head>


<body>


<div class="app">


    <!-- ======================================================
         SIDEBAR
    ======================================================= -->

    <aside class="sidebar">


        <div class="sidebar-logo">

            <div class="sidebar-logo-icon">
                ✦
            </div>

            EduMind AI

        </div>


        <!-- NEW CHAT -->

        <form
            method="POST"
            action="{INDEX_URL}"
        >

            <input
                type="submit"
                name="new_chat"
                value="+  New Chat"
                class="new-chat"
            >

        </form>


        <div class="history-title">
            Recent Chats
        </div>


        <div class="history">

            {history_html}

        </div>


        <!-- USER -->

        <div class="sidebar-footer">


            <div class="user-info">

                👤 {safe_name}

                <br>

                <span>
                    {safe_email}
                </span>

            </div>


            <!-- LOGOUT -->

            <form
                method="GET"
                action="{INDEX_URL}"
            >

                <input
                    type="hidden"
                    name="logout"
                    value="1"
                >

                <input
                    type="submit"
                    value="Logout"
                    class="logout-btn"
                >

            </form>


        </div>


    </aside>


    <!-- ======================================================
         MAIN
    ======================================================= -->

    <main class="main">


        <!-- TOPBAR -->

        <header class="topbar">


            <div class="topbar-title">


                <div class="topbar-icon">
                    ✦
                </div>


                <div>

                    <h2>
                        AI Student Assistant
                    </h2>

                    <p>
                        Powered by Llama 3.2
                    </p>

                </div>


            </div>


            <div class="online-status">
                ● AI Online
            </div>


        </header>


        <!-- CHAT -->

        <div class="chat-wrapper">


            <div
                class="chat-body"
                id="chatBody"
            >

                {messages_html}

            </div>


            <!-- INPUT -->

            <div class="input-area">


                <div class="input-container">


                    <form
                        id="chatForm"
                        autocomplete="off"
                    >


                        <input
                            type="hidden"
                            id="chatId"
                            value="{chat_id}"
                        >


                        <div class="input-box">


                            <textarea
                                id="questionInput"
                                placeholder="Ask anything..."
                                rows="1"
                                required
                            ></textarea>


                            <input
                                type="submit"
                                id="sendButton"
                                value="➤"
                                class="send-button"
                            >


                        </div>


                    </form>


                    <div class="input-note">

                        EduMind AI can make mistakes.
                        Check important information.

                    </div>


                </div>


            </div>


        </div>


    </main>


</div>


<script>


// ============================================================
// ELEMENTS
// ============================================================

const chatBody =
    document.getElementById("chatBody");

const chatForm =
    document.getElementById("chatForm");

const questionInput =
    document.getElementById("questionInput");

const sendButton =
    document.getElementById("sendButton");

const chatId =
    document.getElementById("chatId");


// ============================================================
// THINKING
// ============================================================

function addThinking() {{

    const thinking =
        document.createElement("div");

    thinking.id =
        "thinkingMessage";

    thinking.className =
        "thinking-message";


    thinking.innerHTML = `

        <div class="thinking-icon">
            ✦
        </div>

        <div class="thinking-box">

            <span class="thinking-text">
                Thinking
            </span>

            <div class="thinking-dots">

                <span class="thinking-dot"></span>
                <span class="thinking-dot"></span>
                <span class="thinking-dot"></span>

            </div>

        </div>

    `;


    chatBody.appendChild(
        thinking
    );


    chatBody.scrollTop =
        chatBody.scrollHeight;
}}


// ============================================================
// REMOVE THINKING
// ============================================================

function removeThinking() {{

    const thinking =
        document.getElementById(
            "thinkingMessage"
        );


    if (thinking) {{
        thinking.remove();
    }}
}}


// ============================================================
// ADD USER QUESTION
// ============================================================

function addUserMessage(question) {{

    const message =
        document.createElement("div");


    message.className =
        "message";


    message.innerHTML = `

        <div class="user-message">

            <div class="question-text"></div>

        </div>

    `;


    message
        .querySelector(".question-text")
        .textContent = question;


    chatBody.appendChild(
        message
    );


    chatBody.scrollTop =
        chatBody.scrollHeight;
}}


// ============================================================
// ADD AI ANSWER
// ============================================================

function addAIAnswer(answer) {{

    const message =
        document.createElement("div");


    message.className =
        "message";


    message.innerHTML = `

        <div class="ai-message">

            <div class="answer-icon">
                ✦
            </div>

            <div class="answer-box">

                <div class="answer-title">

                    <span class="ai-dot"></span>

                    AI ANSWER

                </div>

                <div class="answer-content"></div>

            </div>

        </div>

    `;


    message
        .querySelector(".answer-content")
        .textContent = answer;


    chatBody.appendChild(
        message
    );


    chatBody.scrollTop =
        chatBody.scrollHeight;
}}


// ============================================================
// SEND QUESTION
// ============================================================

chatForm.addEventListener(
    "submit",
    async function(event) {{

        event.preventDefault();


        const question =
            questionInput.value.trim();


        if (!question) {{
            return;
        }}


        // Disable

        questionInput.disabled =
            true;

        sendButton.disabled =
            true;

        sendButton.value =
            "•";


        // Show question

        addUserMessage(
            question
        );


        // Show thinking

        addThinking();


        // Clear input

        questionInput.value = "";

        questionInput.style.height =
            "43px";


        try {{

            const data =
                new FormData();


            data.append(
                "ajax",
                "1"
            );


            data.append(
                "send",
                "1"
            );


            data.append(
                "question",
                question
            );


            data.append(
                "chat_id",
                chatId.value
            );


            const response =
                await fetch(
                    "{INDEX_URL}",
                    {{
                        method: "POST",
                        body: data
                    }}
                );


            const result =
                await response.json();


            removeThinking();


            if (result.success) {{

                addAIAnswer(
                    result.answer
                );


            }} else {{

                addAIAnswer(
                    result.message ||
                    "Something went wrong."
                );

            }}


        }} catch (error) {{

            removeThinking();


            addAIAnswer(
                "Unable to connect to server."
            );


            console.error(error);

        }}


        // Enable

        questionInput.disabled =
            false;

        sendButton.disabled =
            false;

        sendButton.value =
            "➤";


        questionInput.focus();

    }}
);


// ============================================================
// ENTER TO SEND
// ============================================================

questionInput.addEventListener(
    "keydown",
    function(event) {{

        if (
            event.key === "Enter" &&
            !event.shiftKey
        ) {{

            event.preventDefault();


            if (
                !sendButton.disabled &&
                this.value.trim()
            ) {{

                chatForm.requestSubmit();

            }}

        }}

    }}
);


// ============================================================
// TEXTAREA AUTO RESIZE
// ============================================================

questionInput.addEventListener(
    "input",
    function() {{

        this.style.height =
            "43px";


        this.style.height =
            Math.min(
                this.scrollHeight,
                130
            ) + "px";

    }}
);


// ============================================================
// SCROLL BOTTOM
// ============================================================

window.addEventListener(
    "load",
    function() {{

        chatBody.scrollTop =
            chatBody.scrollHeight;

    }}
);


</script>


</body>

</html>

""")