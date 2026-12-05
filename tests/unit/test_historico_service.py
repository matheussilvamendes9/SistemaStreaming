
from datetime import datetime
from decimal import Decimal

import pytest

import services.historico_service as service
from database.erros import ErroAplicacao


DATA_HORA = datetime(2026, 12, 2, 10, 0, 0)


# --------------------------------------------------
# Registro de reprodução - filmes
# --------------------------------------------------

def configurar_filme(monkeypatch, duracao=120):
    chamadas = []

    def consultar_fake(sql, params):
        chamadas.append((sql, params))

        if "FROM usuario" in sql:
            return [{"1": 1}]

        if "FROM conteudo" in sql:
            return [{
                "tipo": "filme",
                "duracao_minutos": duracao,
            }]

        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)
    return chamadas


def test_registrar_reproducao_filme(monkeypatch):
    chamadas = configurar_filme(monkeypatch)
    executada = {}

    def executar_fake(sql, params):
        executada["sql"] = sql
        executada["params"] = params
        return 50

    monkeypatch.setattr(service, "executar", executar_fake)

    resultado = service.registrar_reproducao(
        1, 10, 60, data_hora=DATA_HORA
    )

    assert resultado == 50
    assert len(chamadas) == 3
    assert "FROM historico_reproducao" in chamadas[-1][0]
    assert chamadas[-1][1] == (DATA_HORA, 1)
    assert "INSERT INTO historico_reproducao" in executada["sql"]
    assert executada["params"] == (
        1, 10, None, DATA_HORA, Decimal("60")
    )


def test_registrar_filme_com_episodio_invalido(monkeypatch):
    configurar_filme(monkeypatch)

    with pytest.raises(ErroAplicacao, match="Filmes nao possuem episodios"):
        service.registrar_reproducao(
            1, 10, 60, id_episodio=5
        )


def test_registrar_filme_com_episodio_vazio(monkeypatch):
    configurar_filme(monkeypatch)

    executada = {}

    monkeypatch.setattr(
        service,
        "executar",
        lambda sql, params: executada.update(params=params) or 1,
    )

    service.registrar_reproducao(
        1, 10, 60, id_episodio="", data_hora=DATA_HORA
    )

    assert executada["params"][2] is None


def test_registrar_filme_com_progresso_igual_duracao(monkeypatch):
    configurar_filme(monkeypatch, duracao=120)

    monkeypatch.setattr(service, "executar", lambda sql, params: 1)

    resultado = service.registrar_reproducao(
        1, 10, 120, data_hora=DATA_HORA
    )

    assert resultado == 1


def test_registrar_filme_com_progresso_maior_duracao(monkeypatch):
    configurar_filme(monkeypatch, duracao=120)

    with pytest.raises(ErroAplicacao, match="ultrapassar a duracao"):
        service.registrar_reproducao(
            1, 10, 121, data_hora=DATA_HORA
        )


def test_registrar_filme_sem_duracao_definida(monkeypatch):
    configurar_filme(monkeypatch, duracao=None)

    monkeypatch.setattr(service, "executar", lambda sql, params: 1)

    resultado = service.registrar_reproducao(
        1, 10, 500, data_hora=DATA_HORA
    )

    assert resultado == 1


# --------------------------------------------------
# Registro de reprodução - séries
# --------------------------------------------------

def configurar_serie(monkeypatch, episodio=None):
    chamadas = []

    def consultar_fake(sql, params):
        chamadas.append((sql, params))

        if "FROM usuario" in sql:
            return [{"1": 1}]

        if "FROM conteudo" in sql:
            return [{
                "tipo": "serie",
                "duracao_minutos": None,
            }]

        if "FROM episodio" in sql:
            return episodio or []

        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)
    return chamadas


def test_registrar_reproducao_serie(monkeypatch):
    configurar_serie(
        monkeypatch,
        [{"duracao_minutos": 45}],
    )

    executada = {}

    def executar_fake(sql, params):
        executada["sql"] = sql
        executada["params"] = params
        return 20

    monkeypatch.setattr(service, "executar", executar_fake)

    resultado = service.registrar_reproducao(
        1, 10, 30, id_episodio=5, data_hora=DATA_HORA
    )

    assert resultado == 20
    assert executada["params"] == (
        1, 10, 5, DATA_HORA, Decimal("30")
    )


def test_registrar_serie_sem_episodio(monkeypatch):
    configurar_serie(monkeypatch)

    with pytest.raises(ErroAplicacao, match="informe o episodio"):
        service.registrar_reproducao(
            1, 10, 30, data_hora=DATA_HORA
        )


def test_registrar_serie_com_episodio_vazio(monkeypatch):
    configurar_serie(monkeypatch)

    with pytest.raises(ErroAplicacao, match="informe o episodio"):
        service.registrar_reproducao(
            1, 10, 30, id_episodio="", data_hora=DATA_HORA
        )


def test_registrar_serie_com_episodio_inexistente(monkeypatch):
    configurar_serie(monkeypatch, episodio=[])

    with pytest.raises(ErroAplicacao, match="Episodio nao encontrado"):
        service.registrar_reproducao(
            1, 10, 30, id_episodio=5, data_hora=DATA_HORA
        )


def test_registrar_serie_com_episodio_de_outra_serie(monkeypatch):
    chamadas = configurar_serie(monkeypatch, episodio=[])

    with pytest.raises(ErroAplicacao):
        service.registrar_reproducao(
            1, 10, 30, id_episodio=99, data_hora=DATA_HORA
        )

    chamada_episodio = [
        item for item in chamadas if "FROM episodio" in item[0]
    ]

    assert chamada_episodio[0][1] == (99, 10)


def test_registrar_serie_com_progresso_maior_duracao(monkeypatch):
    configurar_serie(
        monkeypatch,
        [{"duracao_minutos": 45}],
    )

    with pytest.raises(ErroAplicacao, match="ultrapassar a duracao"):
        service.registrar_reproducao(
            1, 10, 46, id_episodio=5, data_hora=DATA_HORA
        )


def test_registrar_serie_com_progresso_igual_duracao(monkeypatch):
    configurar_serie(
        monkeypatch,
        [{"duracao_minutos": 45}],
    )

    monkeypatch.setattr(service, "executar", lambda sql, params: 1)

    resultado = service.registrar_reproducao(
        1, 10, 45, id_episodio=5, data_hora=DATA_HORA
    )

    assert resultado == 1


# --------------------------------------------------
# Validação de dados
# --------------------------------------------------

@pytest.mark.parametrize(
    "id_usuario,id_conteudo",
    [(0, 10), (-1, 10), (1, 0), (1, -1)],
)
def test_registrar_com_ids_invalidos(monkeypatch, id_usuario, id_conteudo):
    consultar_chamado = False

    def consultar_fake(sql, params):
        nonlocal consultar_chamado
        consultar_chamado = True
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    with pytest.raises(ErroAplicacao):
        service.registrar_reproducao(
            id_usuario, id_conteudo, 30
        )

    assert consultar_chamado is False


@pytest.mark.parametrize("progresso", [-1, "abc", None])
def test_registrar_com_progresso_invalido(monkeypatch, progresso):
    consultar_chamado = False

    def consultar_fake(sql, params):
        nonlocal consultar_chamado
        consultar_chamado = True
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    with pytest.raises(ErroAplicacao):
        service.registrar_reproducao(1, 10, progresso)

    assert consultar_chamado is False


def test_registrar_com_usuario_inexistente(monkeypatch):
    monkeypatch.setattr(
        service,
        "consultar",
        lambda sql, params: [],
    )

    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao, match="Usuario nao encontrado"):
        service.registrar_reproducao(
            1, 10, 30, data_hora=DATA_HORA
        )

    assert executar_chamado is False


def test_registrar_com_conteudo_inexistente(monkeypatch):
    def consultar_fake(sql, params):
        if "FROM usuario" in sql:
            return [{"1": 1}]
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao, match="Conteudo nao encontrado"):
        service.registrar_reproducao(
            1, 10, 30, data_hora=DATA_HORA
        )

    assert executar_chamado is False


def test_registrar_com_data_hora_informada(monkeypatch):
    configurar_filme(monkeypatch)

    executada = {}

    def executar_fake(sql, params):
        executada["params"] = params
        return 1

    monkeypatch.setattr(service, "executar", executar_fake)

    service.registrar_reproducao(
        1, 10, 30, data_hora=DATA_HORA
    )

    assert executada["params"][3] == DATA_HORA


# --------------------------------------------------
# Listagem
# --------------------------------------------------

def test_listar_historico_sem_filtro(monkeypatch):
    registros = [{"id_reproducao": 1}]
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return registros

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.listar_historico()

    assert resultado == registros
    assert chamada["params"] == (200,)
    assert "LEFT JOIN episodio" in chamada["sql"]
    assert "ORDER BY h.data_hora DESC" in chamada["sql"]


def test_listar_historico_filtrando_usuario(monkeypatch):
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    service.listar_historico(id_usuario=5, limite=50)

    assert "WHERE h.id_usuario = %s" in chamada["sql"]
    assert chamada["params"] == (5, 50)


def test_listar_historico_converte_limite_para_inteiro(monkeypatch):
    chamada = {}

    def consultar_fake(sql, params):
        chamada["params"] = params
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    service.listar_historico(limite="30")

    assert chamada["params"] == (30,)


def test_listar_historico_limite_personalizado(monkeypatch):
    chamada = {}

    monkeypatch.setattr(
        service,
        "consultar",
        lambda sql, params: chamada.update(params=params) or [],
    )

    service.listar_historico(limite=500)

    assert chamada["params"] == (500,)


# --------------------------------------------------
# Exclusão
# --------------------------------------------------

def test_excluir_reproducao(monkeypatch):
    chamada = {}

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params

    monkeypatch.setattr(service, "executar", executar_fake)

    service.excluir_reproducao(10)

    assert "DELETE FROM historico_reproducao" in chamada["sql"]
    assert chamada["params"] == (10,)


@pytest.mark.parametrize("episodio", [None, 5])
def test_atualiza_ultima_reproducao(monkeypatch, episodio):
    if episodio is None:
        configurar_filme(monkeypatch)
    else:
        configurar_serie(monkeypatch, [{"duracao_minutos": 45}])
    consultar_original = service.consultar

    def consultar_fake(sql, params):
        if "FROM historico_reproducao" in sql:
            assert params == (DATA_HORA, 1)
            return [{"id_reproducao": 50, "id_conteudo": 10,
                     "id_episodio": episodio, "cronologico": 1}]
        return consultar_original(sql, params)

    chamadas = []
    monkeypatch.setattr(service, "consultar", consultar_fake)
    monkeypatch.setattr(service, "executar", lambda sql, params: chamadas.append((sql, params)))
    assert service.registrar_reproducao(1, 10, 30, id_episodio=episodio, data_hora=DATA_HORA) == 50
    assert len(chamadas) == 1
    assert "UPDATE historico_reproducao" in chamadas[0][0]
    assert chamadas[0][1] == (DATA_HORA, Decimal("30"), 50, 1)
