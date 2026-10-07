#!/Library/Frameworks/Python.framework/Versions/3.11/bin/python3

import cgi
import mysql.connector

form = cgi.FieldStorage()

email = form.getvalue("email")
password = form.getvalue("password")
message = ""

if form.getvalue("login"):

    if not email or not password:
        message = "Please enter your email and password."

    else:
        try:
            db = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="ai_student"
            )

            cursor = db.cursor()

            query = """
                SELECT id, name, email
                FROM users
                WHERE email = %s AND password = %s
            """

            values = (email, password)

            cursor.execute(query, values)

            user = cursor.fetchone()

            cursor.close()
            db.close()

            if user:

                user_id = user[0]

                print("Status: 302 Found")
                print("Set-Cookie: user_id=" + str(user_id) + "; Path=/; HttpOnly")
                print("Location: /EduMind_AI/index.py")
                print()

                raise SystemExit

            else:
                message = "Invalid email or password."

        except Exception as e:
            message = "Database connection failed."


print("Content-Type: text/html")
print()

print("""
<!DOCTYPE html>
<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>EduMind AI - Login</title>

<style>

*{
    margin:0;
    padding:0;
    box-sizing:border-box;
}

body{
    min-height:100vh;
    overflow:hidden;
    font-family:Arial,Helvetica,sans-serif;
    background:#050816;
    display:flex;
    justify-content:center;
    align-items:center;
    position:relative;
}

/* BACKGROUND */

body:before,
body:after{
    content:"";
    position:absolute;
    width:500px;
    height:500px;
    border-radius:50%;
    filter:blur(100px);
    opacity:.35;
    animation:moveGlow 8s infinite alternate ease-in-out;
}

body:before{
    background:#0072ff;
    top:-200px;
    left:-150px;
}

body:after{
    background:#00e5ff;
    right:-180px;
    bottom:-200px;
    animation-delay:2s;
}

@keyframes moveGlow{

    from{
        transform:translate(0,0) scale(1);
    }

    to{
        transform:translate(100px,80px) scale(1.3);
    }

}

/* PARTICLES */

.particle{
    position:absolute;
    width:5px;
    height:5px;
    background:#00d9ff;
    border-radius:50%;
    box-shadow:0 0 15px #00d9ff;
    animation:float 6s infinite ease-in-out;
}

.p1{
    top:15%;
    left:10%;
}

.p2{
    top:70%;
    left:15%;
    animation-delay:1s;
}

.p3{
    top:25%;
    right:12%;
    animation-delay:2s;
}

.p4{
    top:80%;
    right:20%;
    animation-delay:3s;
}

.p5{
    top:45%;
    left:5%;
    animation-delay:1.5s;
}

.p6{
    top:10%;
    right:30%;
    animation-delay:2.5s;
}

@keyframes float{

    0%,100%{
        transform:translateY(0);
        opacity:.3;
    }

    50%{
        transform:translateY(-60px);
        opacity:1;
    }

}

/* MAIN CONTAINER */

.login-container{
    width:1080px;
    max-width:92%;
    min-height:650px;
    display:grid;
    grid-template-columns:1fr 1fr;
    position:relative;
    z-index:5;
    overflow:hidden;
    border-radius:30px;

    background:rgba(255,255,255,.08);

    border:1px solid rgba(255,255,255,.18);

    backdrop-filter:blur(25px);

    box-shadow:
        0 30px 80px rgba(0,0,0,.6),
        0 0 50px rgba(0,198,255,.08);

    animation:cardShow 1s ease forwards;
}

@keyframes cardShow{

    from{
        opacity:0;
        transform:translateY(50px) scale(.95);
    }

    to{
        opacity:1;
        transform:translateY(0) scale(1);
    }

}

/* LEFT SECTION */

.left-section{
    position:relative;
    display:flex;
    flex-direction:column;
    justify-content:center;
    align-items:center;
    padding:40px;

    background:
        linear-gradient(
            145deg,
            rgba(0,198,255,.13),
            rgba(0,114,255,.04)
        );
}

.brand{
    position:absolute;
    top:35px;
    left:40px;
    font-size:25px;
    font-weight:bold;
    color:white;
    letter-spacing:1px;
}

.brand span{
    color:#00d9ff;
}

/* ROBOT */

.robot{
    width:280px;
    height:300px;
    position:relative;
    animation:robotFloat 4s infinite ease-in-out;
}

@keyframes robotFloat{

    0%,100%{
        transform:translateY(0);
    }

    50%{
        transform:translateY(-15px);
    }

}

/* ANTENNA */

.robot-antenna{
    position:absolute;
    width:6px;
    height:45px;
    background:#9fc8df;
    left:137px;
    top:0;
    border-radius:10px;
}

.robot-antenna:before{
    content:"";
    position:absolute;
    width:15px;
    height:15px;
    border-radius:50%;
    background:#00e5ff;
    left:-4px;
    top:-10px;

    box-shadow:
        0 0 10px #00e5ff,
        0 0 25px #00e5ff;

    animation:antennaGlow 1.5s infinite alternate;
}

@keyframes antennaGlow{

    from{
        transform:scale(.8);
    }

    to{
        transform:scale(1.2);
    }

}

/* ROBOT HEAD */

.robot-head{
    position:absolute;
    width:190px;
    height:150px;
    left:45px;
    top:40px;

    border-radius:38px;

    background:
        linear-gradient(
            145deg,
            #eef9ff,
            #9dbdd1
        );

    box-shadow:
        inset 0 -10px 20px rgba(0,0,0,.18),
        0 20px 40px rgba(0,0,0,.3);
}

/* EYES */

.robot-eye{
    position:absolute;
    width:38px;
    height:38px;
    top:48px;

    border-radius:50%;

    background:#07131f;

    border:7px solid #304b60;

    animation:blink 4s infinite;
}

.robot-eye.left{
    left:35px;
}

.robot-eye.right{
    right:35px;
}

.robot-eye:after{
    content:"";
    position:absolute;

    width:10px;
    height:10px;

    left:7px;
    top:6px;

    border-radius:50%;

    background:#00e5ff;

    box-shadow:
        0 0 15px #00e5ff;
}

@keyframes blink{

    0%,45%,50%,100%{
        transform:scaleY(1);
    }

    47%,49%{
        transform:scaleY(.08);
    }

}

/* MOUTH */

.robot-mouth{
    position:absolute;

    width:70px;
    height:25px;

    left:60px;
    top:105px;

    border-bottom:5px solid #304b60;

    border-radius:0 0 50px 50px;
}

/* ROBOT BODY */

.robot-body{
    position:absolute;

    width:150px;
    height:90px;

    left:65px;
    top:190px;

    border-radius:30px 30px 20px 20px;

    background:
        linear-gradient(
            145deg,
            #cce3f2,
            #789bb2
        );

    box-shadow:
        0 20px 35px rgba(0,0,0,.25);
}

.robot-core{
    position:absolute;

    width:40px;
    height:40px;

    border-radius:50%;

    background:#00d9ff;

    left:55px;
    top:25px;

    box-shadow:
        0 0 15px #00d9ff,
        0 0 35px rgba(0,217,255,.7);

    animation:corePulse 1.5s infinite alternate;
}

@keyframes corePulse{

    from{
        transform:scale(.8);
        opacity:.7;
    }

    to{
        transform:scale(1.15);
        opacity:1;
    }

}

/* HANDS */

.robot-hand{
    position:absolute;

    width:35px;
    height:80px;

    top:195px;

    border-radius:20px;

    background:#9dbbd0;
}

.robot-hand.left{
    left:28px;
    transform:rotate(20deg);
}

.robot-hand.right{
    right:28px;
    transform:rotate(-20deg);
}

/* LEFT TEXT */

.left-title{
    color:white;

    font-size:32px;
    font-weight:bold;

    text-align:center;

    margin-top:15px;
}

.left-title span{
    color:#00d9ff;
}

.left-text{
    margin-top:12px;

    max-width:410px;

    color:#b8c7d5;

    text-align:center;

    line-height:1.7;

    font-size:15px;
}

/* RIGHT SECTION */

.right-section{
    background:rgba(255,255,255,.97);

    padding:55px;

    display:flex;

    flex-direction:column;

    justify-content:center;

    color:#17202a;
}

.login-title{
    font-size:36px;
    font-weight:bold;

    margin-bottom:8px;

    animation:slideRight .8s ease;
}

.login-subtitle{
    color:#7c8794;

    font-size:15px;

    margin-bottom:35px;

    animation:slideRight 1s ease;
}

@keyframes slideRight{

    from{
        opacity:0;
        transform:translateX(30px);
    }

    to{
        opacity:1;
        transform:translateX(0);
    }

}

/* FORM */

.form-group{
    margin-bottom:22px;
}

.form-group label{
    display:block;

    margin-bottom:8px;

    font-size:14px;

    font-weight:bold;

    color:#303944;
}

.input-wrapper{
    position:relative;
}

.input-wrapper input{
    width:100%;
    height:54px;

    border:1px solid #dce3ea;

    border-radius:13px;

    padding:0 48px 0 17px;

    font-size:15px;

    outline:none;

    transition:.3s;

    background:#fff;
}

.input-wrapper input:focus{

    border-color:#00a8ff;

    box-shadow:
        0 0 0 4px rgba(0,168,255,.1),
        0 0 20px rgba(0,168,255,.1);

    transform:translateY(-2px);
}

.input-icon{

    position:absolute;

    right:16px;
    top:50%;

    transform:translateY(-50%);

    color:#8995a3;

    cursor:pointer;

    font-size:18px;
}

/* ERROR MESSAGE */

.message{

    background:#ffe8e8;

    color:#d93025;

    border:1px solid #ffcaca;

    padding:12px 15px;

    border-radius:10px;

    font-size:14px;

    margin-bottom:20px;

    animation:shake .4s ease;
}

@keyframes shake{

    0%,100%{
        transform:translateX(0);
    }

    25%{
        transform:translateX(-8px);
    }

    75%{
        transform:translateX(8px);
    }

}

/* LOGIN BUTTON */

.login-btn{

    width:100%;
    height:54px;

    border:0;

    border-radius:13px;

    background:
        linear-gradient(
            135deg,
            #00c6ff,
            #0072ff
        );

    color:white;

    font-size:16px;

    font-weight:bold;

    cursor:pointer;

    transition:.3s;

    box-shadow:
        0 10px 25px rgba(0,114,255,.25);

    position:relative;

    overflow:hidden;
}

.login-btn:before{

    content:"";

    position:absolute;

    top:0;
    left:-100%;

    width:100%;
    height:100%;

    background:
        linear-gradient(
            90deg,
            transparent,
            rgba(255,255,255,.35),
            transparent
        );

    transition:.5s;
}

.login-btn:hover:before{
    left:100%;
}

.login-btn:hover{

    transform:translateY(-3px);

    box-shadow:
        0 15px 35px rgba(0,114,255,.4);
}

.login-btn:active{
    transform:scale(.98);
}

/* REGISTER */

.register-text{

    text-align:center;

    margin-top:25px;

    color:#7b8692;

    font-size:14px;
}

.register-text a{

    color:#0072ff;

    text-decoration:none;

    font-weight:bold;
}

.register-text a:hover{
    text-decoration:underline;
}

/* RESPONSIVE */

@media(max-width:850px){

    body{
        overflow:auto;
        padding:25px 0;
    }

    .login-container{
        grid-template-columns:1fr;
        max-width:550px;
    }

    .left-section{
        min-height:450px;
    }

    .right-section{
        padding:40px 30px;
    }

}

@media(max-width:500px){

    .login-container{
        max-width:94%;
        border-radius:22px;
    }

    .left-section{
        min-height:390px;
        padding:25px 20px;
    }

    .right-section{
        padding:35px 22px;
    }

    .brand{
        left:25px;
        top:25px;
    }

    .robot{
        transform:scale(.8);
        margin-bottom:-10px;
    }

    .left-title{
        font-size:26px;
    }

    .login-title{
        font-size:30px;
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


<div class="login-container">


<div class="left-section">

<div class="brand">
Edu<span>Mind</span> AI
</div>


<div class="robot">

<div class="robot-antenna"></div>


<div class="robot-head">

<div class="robot-eye left"></div>
<div class="robot-eye right"></div>

<div class="robot-mouth"></div>

</div>


<div class="robot-body">

<div class="robot-core"></div>

</div>


<div class="robot-hand left"></div>
<div class="robot-hand right"></div>

</div>


<div class="left-title">
Learn Smarter with <span>AI</span>
</div>


<div class="left-text">
Your intelligent student assistant for learning,
asking questions and getting instant answers.
</div>


</div>


<div class="right-section">


<div class="login-title">
Welcome Back
</div>


<div class="login-subtitle">
Login to continue to EduMind AI
</div>

""")

if message:
    print("""
<div class="message">
""" + message + """
</div>
""")


print("""
<form method="post">


<div class="form-group">

<label>Email Address</label>

<div class="input-wrapper">

<input type="email" name="email" placeholder="Enter your email" value=\"""" + (email or "") + """\" required>

<span class="input-icon">
✉
</span>

</div>

</div>


<div class="form-group">

<label>Password</label>

<div class="input-wrapper">

<input type="password" id="password" name="password" placeholder="Enter your password" required>

<span class="input-icon" onclick="togglePassword()">
👁
</span>

</div>

</div>


<input type="submit" name="login" value="Login" class="login-btn">

</form>


<div class="register-text">

Don't have an account?

<a href="/EduMind_AI/Edumind_Register.py">
Create Account
</a>

</div>


</div>

</div>


<script>

function togglePassword(){

    const password = document.getElementById("password");

    if(password.type === "password"){
        password.type = "text";
    }
    else{
        password.type = "password";
    }

}

</script>

</body>

</html>
""")