
import services.acesso_service as service


# --------------------------------------------------
# Consulta de reprodução
# --------------------------------------------------

def test_obter_reproducao_existente(monkeypatch):
    reproducao = {
        "id_reproducao": 10,
        "id_usuario": 5,
    }

    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return [reproducao]

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.obter_reproducao(10)

    assert resultado == reproducao
    assert "FROM historico_reproducao" in chamada["sql"]
    assert "WHERE id_reproducao = %s" in chamada["sql"]
    assert chamada["params"] == (10,)


def test_obter_reproducao_inexistente(monkeypatch):
    chamada = {}

    def consultar_fake(sql, params):
        chamada["params"] = params
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.obter_reproducao(999)

    assert resultado is None
    assert chamada["params"] == (999,)
