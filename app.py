from flask import Flask, request, Response
from markupsafe import escape
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

# Métricas (monitoreo): Prometheus las lee en /metrics
PETICIONES = Counter('http_requests_total', 'Total de peticiones HTTP',
                     ['method', 'endpoint', 'status'])
SOSPECHOSAS = Counter('peticiones_sospechosas_total',
                      'Peticiones con patrones de ataque (XSS)')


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
    endpoint = request.url_rule.rule if request.url_rule else 'no_encontrada'
    PETICIONES.labels(request.method, endpoint, resp.status_code).inc()
    return resp


@app.route('/')
def index():
    user_input = request.args.get('input', '')
    # Detección: contar intentos con caracteres típicos de XSS
    if '<' in user_input or '>' in user_input or 'script' in user_input.lower():
        SOSPECHOSAS.inc()
        app.logger.warning('Posible intento de XSS: %r', user_input)
    # VULN-01 (CWE-79): escapar la entrada del usuario antes de insertarla en HTML
    return f'<h1>{escape(user_input)}</h1>'


@app.route('/metrics')
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run()