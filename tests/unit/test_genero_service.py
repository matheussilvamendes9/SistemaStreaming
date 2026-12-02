
import pytest

import services.genero_service as service
from database.erros import ErroAplicacao


# --------------------------------------------------
# Listagem
# --------------------------------------------------

def test_listar_generos(monkeypatch):
    generos = [
        {"id_genero": 1, "nome": "Ação", "total_conteudos": 5},
        {"id_genero": 2, "nome": "Drama", "total_conteudos": 8},
    ]

    chamada = {}

    def consultar_fake(sql):
        chamada["sql"] = sql
        return generos

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.listar_generos()

    assert resultado == generos
    assert "FROM genero g" in chamada["sql"]
    assert "ORDER BY g.nome" in chamada["sql"]
    assert "COUNT(cg.id_conteudo)" in chamada["sql"]


# --------------------------------------------------
# Criação
# --------------------------------------------------

def test_criar_genero(monkeypatch):
    chamada = {}

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return 15

    monkeypatch.setattr(service, "executar", executar_fake)

    resultado = service.criar_genero("Ficção científica")

    assert resultado == 15
    assert "INSERT INTO genero" in chamada["sql"]
    assert chamada["params"] == ("Ficção científica",)


@pytest.mark.parametrize("nome", ["", "   ", None])
def test_criar_genero_com_nome_invalido(monkeypatch, nome):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.criar_genero(nome)

    assert executar_chamado is False


def test_criar_genero_com_nome_acima_do_limite(monkeypatch):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.criar_genero("A" * 51)

    assert executar_chamado is False


def test_criar_genero_com_nome_no_limite(monkeypatch):
    chamada = {}

    def executar_fake(sql, params):
        chamada["params"] = params
        return 20

    monkeypatch.setattr(service, "executar", executar_fake)

    nome = "A" * 50
    resultado = service.criar_genero(nome)

    assert resultado == 20
    assert chamada["params"] == (nome,)


# --------------------------------------------------
# Atualização
# --------------------------------------------------

def test_atualizar_genero(monkeypatch):
    chamada = {}

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params

    monkeypatch.setattr(service, "executar", executar_fake)

    service.atualizar_genero(5, "Suspense")

    assert "UPDATE genero SET nome" in chamada["sql"]
    assert chamada["params"] == ("Suspense", 5)


def test_atualizar_genero_com_nome_invalido(monkeypatch):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.atualizar_genero(5, "   ")

    assert executar_chamado is False


# --------------------------------------------------
# Exclusão
# --------------------------------------------------

def test_excluir_genero_existente(monkeypatch):
    chamadas = []

    monkeypatch.setattr(
        service,
        "consultar",
        lambda sql, params: [{"1": 1}],
    )

    def executar_fake(sql, params):
        chamadas.append((sql, params))

    monkeypatch.setattr(service, "executar", executar_fake)

    service.excluir_genero(5)

    assert len(chamadas) == 1
    assert "DELETE FROM genero" in chamadas[0][0]
    assert chamadas[0][1] == (5,)


def test_excluir_genero_inexistente(monkeypatch):
    executar_chamado = False

    monkeypatch.setattr(
        service,
        "consultar",
        lambda sql, params: [],
    )

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.excluir_genero(999)

    assert executar_chamado is False
