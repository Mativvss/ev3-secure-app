from app import app

def test_index_responde_200():
    cliente = app.test_client()
    respuesta = cliente.get("/?input=hola")
    assert respuesta.status_code == 200
    assert b"hola" in respuesta.data
    
def test_vuln01_xss_se_escapa():
    r = app.test_client().get('/?input=<script>alert(1)</script>')
    assert b'<script>' not in r.data

def test_vuln02_cabeceras_seguridad():
    r = app.test_client().get('/')
    assert r.headers.get('Content-Security-Policy')
    assert r.headers.get('X-Content-Type-Options') == 'nosniff'
    assert r.headers.get('X-Frame-Options') == 'DENY'

def test_metrics_expone_contadores():
    r = app.test_client().get('/metrics')
    assert r.status_code == 200
    assert b'http_requests_total' in r.data