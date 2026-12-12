from flask import Flask
import getpass

app = Flask(__name__)

@app.route("/")
def index():
    print("Alguien visitó la página")
    return f"<h1>Hola</h1><p>Este proceso corre como el usuario: {getpass.getuser()}</p>"