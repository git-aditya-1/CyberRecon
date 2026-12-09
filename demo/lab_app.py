from flask import Flask, make_response

app = Flask(__name__)


@app.get("/")
def index():
    response = make_response("<h1>CyberRecon controlled lab</h1><p>Intentionally incomplete security headers.</p>")
    response.set_cookie("lab_session", "synthetic-demo")
    return response


@app.get("/secure")
def secure():
    response = make_response("<h1>Hardened fixture</h1>")
    response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.set_cookie("lab_session", "synthetic-demo", httponly=True, samesite="Strict")
    return response


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5055, debug=False)
