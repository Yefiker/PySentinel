import os

from flask import Flask, send_file  

app = Flask(__name__)


@app.route("/")
def status_page():
    """Serve the auto-generated status.html page."""
    if os.path.exists("status.html"):
        return send_file("status.html")
    return "<h1>No status.html found</h1><p>Run 'python main.py' first.</p>", 404


if __name__ == "__main__":
    print("Serving PySentinel status page at http://127.0.0.1:5000")
    app.run(debug=False)