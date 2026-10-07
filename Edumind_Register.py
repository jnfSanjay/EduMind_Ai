#!/Library/Frameworks/Python.framework/Versions/3.11/bin/python3
import cgi
import mysql.connector

form = cgi.FieldStorage()

name = form.getfirst("name", "").strip()
email = form.getfirst("email", "").strip()
password = form.getfirst("password", "")
confirm_password = form.getfirst("confirm_password", "")
message = ""

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="ai_student"
    )

if "register" in form:
    if not name or not email or not password or not confirm_password:
        message = "Please fill all fields."
    elif password != confirm_password:
        message = "Passwords do not match."
    else:
        try:
            db = get_db_connection()
            cursor = db.cursor()
            cursor.execute(
                "SELECT id FROM users WHERE email = %s",
                (email,)
            )
            existing_user = cursor.fetchone()
            if existing_user:
                message = "Email already registered."
                cursor.close()
                db.close()
            else:
                cursor.execute(
                    """
                    INSERT INTO users (name, email, password)
                    VALUES (%s, %s, %s)
                    """,
                    (name, email, password)
                )
                db.commit()
                cursor.close()
                db.close()
                print("Content-Type: text/html")
                print()
                print("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Registration Successful</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: Arial, sans-serif;
            background: #050816;
        }
        .success-box {
            width: 380px;
            max-width: 90%;
            padding: 40px;
            text-align: center;
            border-radius: 20px;
            background: white;
            box-shadow: 0 20px 60px rgba(0,0,0,.4);
            animation: show .6s ease;
        }
        @keyframes show {
            from {
                opacity: 0;
                transform: translateY(30px) scale(.95);
            }
            to {
                opacity: 1;
                transform: translateY(0) scale(1);
            }
        }
        .success-icon {
            width: 65px;
            height: 65px;
            margin: 0 auto 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 50%;
            background: #22c55e;
            color: white;
            font-size: 32px;
        }
        h2 {
            color: #111827;
            margin-bottom: 10px;
        }
        p {
            color: #6b7280;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="success-box">
        <div class="success-icon">✓</div>
        <h2>Registration Successful</h2>
        <p>Redirecting to login...</p>
    </div>
    <script>
        setTimeout(function() {
            window.location.href = "/EduMind_AI/Edumind_login.py";
        }, 1500);
    </script>
</body>
</html>
""")
                raise SystemExit
        except Exception as e:
            message = "Database Error: " + str(e)

print("Content-Type: text/html")
print()

print("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Create Account - EduMind AI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: Arial, Helvetica, sans-serif;
            background: #050816;
            position: relative;
            overflow: hidden;
        }
        body:before,
        body:after {
            content: "";
            position: absolute;
            width: 500px;
            height: 500px;
            border-radius: 50%;
            filter: blur(100px);
            opacity: .35;
            animation: moveGlow 8s infinite alternate ease-in-out;
        }
        body:before {
            background: #0072ff;
            top: -220px;
            left: -180px;
        }
        body:after {
            background: #00e5ff;
            right: -180px;
            bottom: -220px;
            animation-delay: 2s;
        }
        @keyframes moveGlow {
            from {
                transform: translate(0,0) scale(1);
            }
            to {
                transform: translate(100px,80px) scale(1.3);
            }
        }
        .particle {
            position: absolute;
            width: 5px;
            height: 5px;
            background: #00d9ff;
            border-radius: 50%;
            box-shadow: 0 0 15px #00d9ff;
            animation: float 6s infinite ease-in-out;
        }
        .p1 {
            top: 15%;
            left: 10%;
        }
        .p2 {
            top: 70%;
            left: 15%;
            animation-delay: 1s;
        }
        .p3 {
            top: 25%;
            right: 12%;
            animation-delay: 2s;
        }
        .p4 {
            top: 80%;
            right: 20%;
            animation-delay: 3s;
        }
        .p5 {
            top: 45%;
            left: 5%;
            animation-delay: 1.5s;
        }
        .p6 {
            top: 10%;
            right: 30%;
            animation-delay: 2.5s;
        }
        @keyframes float {
            0%, 100% {
                transform: translateY(0);
                opacity: .3;
            }
            50% {
                transform: translateY(-60px);
                opacity: 1;
            }
        }
        .auth-container {
            width: 430px;
            max-width: 92%;
            padding: 38px;
            position: relative;
            z-index: 5;
            border-radius: 25px;
            background: rgba(255,255,255,.96);
            box-shadow: 0 30px 80px rgba(0,0,0,.5);
            animation: containerShow .8s ease forwards;
        }
        @keyframes containerShow {
            from {
                opacity: 0;
                transform: translateY(40px) scale(.95);
            }
            to {
                opacity: 1;
                transform: translateY(0) scale(1);
            }
        }
        .logo {
            width: 62px;
            height: 62px;
            margin: 0 auto 18px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 17px;
            background: linear-gradient(135deg,#00c6ff,#0072ff);
            color: white;
            font-size: 28px;
            box-shadow: 0 10px 25px rgba(0,114,255,.3);
            animation: logoPulse 2s infinite alternate;
        }
        @keyframes logoPulse {
            from {
                transform: scale(1);
            }
            to {
                transform: scale(1.08);
            }
        }
        h1 {
            text-align: center;
            color: #111827;
            font-size: 27px;
            margin-bottom: 8px;
        }
        .subtitle {
            text-align: center;
            color: #9ca3af;
            font-size: 13px;
            margin-bottom: 28px;
        }
        .message {
            background: #fee2e2;
            color: #b91c1c;
            padding: 11px;
            border-radius: 9px;
            font-size: 13px;
            margin-bottom: 17px;
            text-align: center;
            border: 1px solid #fecaca;
            animation: shake .4s ease;
        }
        @keyframes shake {
            0%,100% {
                transform: translateX(0);
            }
            25% {
                transform: translateX(-7px);
            }
            75% {
                transform: translateX(7px);
            }
        }
        .form-group {
            margin-bottom: 17px;
        }
        label {
            display: block;
            color: #374151;
            font-size: 13px;
            font-weight: 600;
            margin-bottom: 7px;
        }
        input {
            width: 100%;
            padding: 13px 14px;
            border: 1px solid #d1d5db;
            border-radius: 10px;
            outline: none;
            font-size: 14px;
            transition: .3s;
            background: #fff;
        }
        input:focus {
            border-color: #2563eb;
            box-shadow: 0 0 0 3px rgba(37,99,235,.08);
            transform: translateY(-1px);
        }
        .auth-btn {
            width: 100%;
            padding: 14px;
            border: none;
            border-radius: 10px;
            background: linear-gradient(135deg,#00c6ff,#0072ff);
            color: white;
            font-size: 15px;
            font-weight: 600;
            cursor: pointer;
            transition: .3s;
            box-shadow: 0 10px 25px rgba(0,114,255,.25);
        }
        .auth-btn:hover {
            transform: translateY(-3px);
            box-shadow: 0 15px 30px rgba(0,114,255,.35);
        }
        .auth-btn:active {
            transform: scale(.98);
        }
        .bottom-text {
            text-align: center;
            margin-top: 22px;
            color: #6b7280;
            font-size: 13px;
        }
        .bottom-text a {
            color: #2563eb;
            text-decoration: none;
            font-weight: 600;
        }
        .bottom-text a:hover {
            text-decoration: underline;
        }
        @media(max-width:500px) {
            body {
                padding: 20px;
                overflow: auto;
            }
            .auth-container {
                width: 100%;
                padding: 30px 22px;
                border-radius: 20px;
            }
            h1 {
                font-size: 24px;
            }
        }
    </style>
</head>
<body>
    <div class="particle p1"></div>
    <div class="particle p2"></div>
    <div class="particle p3"></div>
    <div class="particle p4"></div>
    <div class="particle p5"></div>
    <div class="particle p6"></div>
    <div class="auth-container">
        <div class="logo">✦</div>
        <h1>Create Account</h1>
        <p class="subtitle">Join EduMind AI and start learning</p>
""")

if message:
    print('<div class="message">' + message + '</div>')

print("""
        <form method="POST" action="/EduMind_AI/Edumind_Register.py">
            <div class="form-group">
                <label>Full Name</label>
                <input type="text" name="name" placeholder="Enter your name" required>
            </div>
            <div class="form-group">
                <label>Email</label>
                <input type="email" name="email" placeholder="Enter your email" required>
            </div>
            <div class="form-group">
                <label>Password</label>
                <input type="password" name="password" placeholder="Create a password" required>
            </div>
            <div class="form-group">
                <label>Confirm Password</label>
                <input type="password" name="confirm_password" placeholder="Confirm your password" required>
            </div>
            <input type="submit" name="register" value="Create Account" class="auth-btn">
        </form>
        <div class="bottom-text">
            Already have an account?
            <a href="/EduMind_AI/Edumind_login.py">Login</a>
        </div>
    </div>
</body>
</html>
""")