from flask import Flask, request
from markupsafe import escape

app = Flask(__name__)


@app.after_request
def cabeceras_seguridad(resp):
    # VULN-02 (CWE-693): cabeceras HTTP de seguridad
    resp.headers['Content-Security-Policy'] = "default-src 'none'; frame-ancestors 'none'; form-action 'none'; base-uri 'none'"
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    resp.headers['X-Frame-Options'] = 'DENY'
    resp.headers['Referrer-Policy'] = 'no-referrer'
    resp.headers['Permissions-Policy'] = 'geolocation=(), camera=(), microphone=()'
    resp.headers['Cross-Origin-Resource-Policy'] = 'same-origin'
    resp.headers['Cross-Origin-Embedder-Policy'] = 'require-corp'
    resp.headers['Cross-Origin-Opener-Policy'] = 'same-origin'
    return resp


@app.route('/')
def index():
    user_input = request.args.get('input', '')
    # VULN-01 (CWE-79): escapar la entrada del usuario antes de insertarla en HTML
    return f'<h1>{escape(user_input)}</h1>'


if __name__ == "__main__":
    app.run()