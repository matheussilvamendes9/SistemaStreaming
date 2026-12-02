
import pytest

import services.episodio_service as service
from database.erros import ErroAplicacao


# --------------------------------------------------
# Validações
# --------------------------------------------------

def test_validar_episodio_valido():
    resultado = service._validar("Piloto", 1, 1, 45)

    assert resultado == ("Piloto", 1, 1, 45)


@pytest.mark.parametrize(
    "titulo,temporada,numero,duracao",
    [
        ("", 1, 1, 45),
        ("   ", 1, 1, 45),
        ("Episodio", 0, 1, 45),
        ("Episodio", 65536, 1, 45),
        ("Episodio", 1, 0, 45),
        ("Episodio", 1, 65536, 45),
        ("Episodio", 1, 1, 0),
        ("Episodio", 1, 1, -10),
        ("Episodio", "abc", 1, 45),
        ("Episodio", 1, "abc", 45),
        ("Episodio", 1, 1, "abc"),
    ],
)
def test_validar_episodio_invalido(titulo, temporada, numero, duracao):
    with pytest.raises(ErroAplicacao):
        service._validar(titulo, temporada, numero, duracao)


def test_validar_episodio_limites_maximos():
    resultado = service._validar(
        "Episodio",
        65535,
        65535,
        120,
    )

    assert resultado == ("Episodio", 65535, 65535, 120)


# --------------------------------------------------
# Criação
# --------------------------------------------------

def test_criar_episodio(monkeypatch):
    chamada = {}

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return 25

    monkeypatch.setattr(service, "executar", executar_fake)

    resultado = service.criar_episodio(
        10,
        "Piloto",
        1,
        1,
        45,
    )

    assert resultado == 25
    assert "INSERT INTO episodio" in chamada["sql"]
    assert chamada["params"] == (10, "Piloto", 1, 1, 45)


@pytest.mark.parametrize("id_serie", [0, -1, "abc"])
def test_criar_episodio_com_id_serie_invalido(monkeypatch, id_serie):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.criar_episodio(
            id_serie,
            "Piloto",
            1,
            1,
            45,
        )

    assert executar_chamado is False


def test_criar_episodio_com_dados_invalidos_nao_executa_sql(monkeypatch):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.criar_episodio(
            10,
            "Piloto",
            0,
            1,
            45,
        )

    assert executar_chamado is False


# --------------------------------------------------
# Atualização
# --------------------------------------------------

def test_atualizar_episodio(monkeypatch):
    chamada = {}

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params

    monkeypatch.setattr(service, "executar", executar_fake)

    service.atualizar_episodio(
        25,
        "Piloto atualizado",
        1,
        1,
        50,
    )

    assert "UPDATE episodio" in chamada["sql"]
    assert chamada["params"] == (
        "Piloto atualizado",
        1,
        1,
        50,
        25,
    )


def test_atualizar_episodio_invalido_nao_executa_sql(monkeypatch):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.atualizar_episodio(
            25,
            "Piloto",
            0,
            1,
            45,
        )

    assert executar_chamado is False


# --------------------------------------------------
# Consulta
# --------------------------------------------------

def test_obter_episodio_existente(monkeypatch):
    episodio = {
        "id_episodio": 25,
        "id_serie": 10,
        "titulo": "Piloto",
        "temporada": 1,
        "episodio": 1,
        "duracao_minutos": 45,
    }

    monkeypatch.setattr(
        service,
        "consultar",
        lambda sql, params: [episodio],
    )

    resultado = service.obter_episodio(25)

    assert resultado == episodio


def test_obter_episodio_inexistente(monkeypatch):
    monkeypatch.setattr(
        service,
        "consultar",
        lambda sql, params: [],
    )

    resultado = service.obter_episodio(999)

    assert resultado is None


def test_listar_episodios_sem_filtro(monkeypatch):
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.listar_episodios()

    assert resultado == []
    assert chamada["params"] == ()
    assert "ORDER BY c.titulo, e.temporada, e.episodio" in chamada["sql"]
    assert "WHERE e.id_serie" not in chamada["sql"]


def test_listar_episodios_filtrando_serie(monkeypatch):
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.listar_episodios(10)

    assert resultado == []
    assert chamada["params"] == (10,)
    assert "WHERE e.id_serie = %s" in chamada["sql"]


# --------------------------------------------------
# Exclusão
# --------------------------------------------------

def test_excluir_episodio_existente(monkeypatch):
    chamadas = []

    monkeypatch.setattr(
        service,
        "obter_episodio",
        lambda id_episodio: {"id_episodio": id_episodio},
    )

    def executar_fake(sql, params):
        chamadas.append((sql, params))

    monkeypatch.setattr(service, "executar", executar_fake)

    service.excluir_episodio(25)

    assert len(chamadas) == 1
    assert "DELETE FROM episodio" in chamadas[0][0]
    assert chamadas[0][1] == (25,)


def test_excluir_episodio_inexistente(monkeypatch):
    executar_chamado = False

    monkeypatch.setattr(
        service,
        "obter_episodio",
        lambda id_episodio: None,
    )

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.excluir_episodio(999)

    assert executar_chamado is False
