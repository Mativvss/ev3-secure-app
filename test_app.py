from app import app

def test_index_responde_200():
    cliente = app.test_client()
    respuesta = cliente.get("/?input=hola")
    assert respuesta.status_code == 200
    assert b"hola" in respuesta.data