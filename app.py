import socket
import boto3
import pymysql
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
ssm = boto3.client("ssm", region_name="ap-south-1")

def param(name):
    return ssm.get_parameter(Name=name, WithDecryption=True)["Parameter"]["Value"]

def db():
    conn = pymysql.connect(
        host=param("/voicedesk/db_host"), user="admin",
        password=param("/voicedesk/db_password"), autocommit=True,
        ssl_ca="/opt/voicedesk/global-bundle.pem",
        ssl_verify_identity=True, connect_timeout=5)
    with conn.cursor() as c:
        c.execute("CREATE DATABASE IF NOT EXISTS voicedesk")
        c.execute("USE voicedesk")
        c.execute("""CREATE TABLE IF NOT EXISTS tickets (
            id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100),
            message TEXT, created TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    return conn

PAGE = """<!doctype html>
<meta charset="utf-8">
<title>VoiceDesk</title>
<h1>VoiceDesk Support</h1>
<form method="post" action="/tickets">
  <p><input name="name" placeholder="Your name" maxlength="100" required></p>
  <p><textarea name="message" placeholder="Your problem" required></textarea></p>
  <button>Submit ticket</button>
</form>
<h2>Tickets</h2>
{% for t in tickets %}
  <p>#{{ t[0] }} <b>{{ t[1] }}</b>: {{ t[2] }} ({{ t[3] }})</p>
{% endfor %}
<small>Served by {{ server }}</small>
"""

@app.route("/")
def home():
    with db() as conn, conn.cursor() as c:
        c.execute("SELECT id, name, message, created FROM tickets ORDER BY id DESC")
        rows = c.fetchall()
    return render_template_string(PAGE, tickets=rows, server=socket.gethostname())

@app.route("/tickets", methods=["POST"])
def add():
    with db() as conn, conn.cursor() as c:
        c.execute("INSERT INTO tickets (name, message) VALUES (%s, %s)",
                  (request.form["name"], request.form["message"]))
    return redirect("/")

@app.route("/health")
def health():
    return "ok"
