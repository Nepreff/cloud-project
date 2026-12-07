import os

from flask import Flask, jsonify

app = Flask(__name__)
APP_NAME = os.getenv("APP_NAME", "Cloud project")
VERSION = "1.0"


@app.get("/")
def index():
    return f"{APP_NAME} is running in Docker! Version 2 (auto deploy)"


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/version")
def version():
    return jsonify(version=VERSION)


@app.get("/hello/<name>")
def hello(name):
    if len(name) > 30:
        return jsonify(error="name is too long"), 400
    return jsonify(message=f"Hello, {name}!", app=APP_NAME)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
import os

from flask import Flask, jsonify

app = Flask(__name__)
APP_NAME = os.getenv("APP_NAME", "Cloud project")
VERSION = "1.0"


@app.get("/")
def index():
    return f"{APP_NAME} is running in Docker!"


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/version")
def version():
    return jsonify(version=VERSION)


@app.get("/hello/<name>")
def hello(name):
    if len(name) > 30:
        return jsonify(error="name is too long"), 400
    return jsonify(message=f"Hello, {name}!", app=APP_NAME)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
