
import services.indicadores_service as service


# --------------------------------------------------
# Indicadores gerais e ranking
# --------------------------------------------------

def test_obter_indicadores(monkeypatch):
    resumo = {
        "total_usuarios": 10,
        "total_filmes": 20,
        "total_series": 5,
        "total_reproducoes": 100,
        "assinaturas_ativas": 8,
    }

    top_conteudos = [
        {
            "id_conteudo": 1,
            "titulo": "Filme A",
            "tipo": "filme",
            "total_reproducoes": 30,
        },
        {
            "id_conteudo": 2,
            "titulo": "Série B",
            "tipo": "serie",
            "total_reproducoes": 20,
        },
    ]

    chamadas = []

    def consultar_fake(sql, params=None):
        chamadas.append((sql, params))

        if "total_usuarios" in sql:
            return [resumo.copy()]

        if "top_conteudos" in sql or "COUNT(h.id_reproducao)" in sql:
            return top_conteudos

        raise AssertionError("Consulta SQL inesperada")

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.obter_indicadores()

    assert resultado["total_usuarios"] == 10
    assert resultado["total_filmes"] == 20
    assert resultado["total_series"] == 5
    assert resultado["total_reproducoes"] == 100
    assert resultado["assinaturas_ativas"] == 8
    assert resultado["top_conteudos"] == top_conteudos

    assert len(chamadas) == 2
    assert chamadas[1][1] == (5,)


def test_obter_indicadores_com_limite_personalizado(monkeypatch):
    chamadas = []

    def consultar_fake(sql, params=None):
        chamadas.append((sql, params))

        if "total_usuarios" in sql:
            return [{
                "total_usuarios": 1,
                "total_filmes": 2,
                "total_series": 3,
                "total_reproducoes": 4,
                "assinaturas_ativas": 5,
            }]

        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.obter_indicadores(10)

    assert resultado["top_conteudos"] == []
    assert chamadas[1][1] == (10,)


def test_obter_indicadores_converte_limite_para_inteiro(monkeypatch):
    chamadas = []

    def consultar_fake(sql, params=None):
        chamadas.append((sql, params))

        if "total_usuarios" in sql:
            return [{
                "total_usuarios": 0,
                "total_filmes": 0,
                "total_series": 0,
                "total_reproducoes": 0,
                "assinaturas_ativas": 0,
            }]

        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    service.obter_indicadores("7")

    assert chamadas[1][1] == (7,)
