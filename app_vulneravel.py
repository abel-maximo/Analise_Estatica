# Aplicação Flask com múltiplas vulnerabilidades intencionais
# Apenas para fins educacionais - não usar em produção

import sqlite3
import subprocess
import hashlib
import pickle
import yaml
from flask import Flask, request, render_template_string

app = Flask(__name__)

app.secret_key = "minha_senha_super_secreta_123"
DB_PASSWORD = "admin123"
API_KEY = "sk-prod-abc123xyz789"

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    query = "SELECT * FROM users WHERE username='" + username + "' AND password='" + password + "'"
    cursor.execute(query)
    user = cursor.fetchone()
    conn.close()

    if user:
        return "Login bem-sucedido!"
    return "Credenciais inválidas"

@app.route("/greet")
def greet():
    name = request.args.get("name", "visitante")
    template = "<h1>Olá, " + name + "!</h1>"
    return render_template_string(template)

@app.route("/ping")
def ping():
    host = request.args.get("host", "localhost")
    result = subprocess.run("ping -c 1 " + host, shell=True, capture_output=True, text=True)
    return result.stdout

@app.route("/file")
def read_file():
    filename = request.args.get("name", "")
    with open("/var/data/" + filename, "r") as f:
        return f.read()


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()

@app.route("/load_session", methods=["POST"])
def load_session():
    data = request.data
    session_data = pickle.loads(data)
    return str(session_data)

@app.route("/config", methods=["POST"])
def load_config():
    config_text = request.data.decode()
    config = yaml.load(config_text)
    return str(config)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
