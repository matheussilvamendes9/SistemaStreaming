
from decimal import Decimal

import pytest

import services.plano_service as service
from database.erros import ErroAplicacao


# --------------------------------------------------
# Listagem
# --------------------------------------------------

def test_listar_planos(monkeypatch):
    planos = [
        {
            "id_plano": 1,
            "nome": "basico",
            "valor": Decimal("20.00"),
            "total_assinaturas": 10,
        },
        {
            "id_plano": 2,
            "nome": "premium",
            "valor": Decimal("50.00"),
            "total_assinaturas": 5,
        },
    ]

    chamada = {}

    def consultar_fake(sql):
        chamada["sql"] = sql
        return planos

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.listar_planos()

    assert resultado == planos
    assert "FROM plano p" in chamada["sql"]
    assert "LEFT JOIN assinatura" in chamada["sql"]
    assert "COUNT(a.id_assinatura)" in chamada["sql"]
    assert "ORDER BY p.valor, p.nome" in chamada["sql"]


# --------------------------------------------------
# Consulta
# --------------------------------------------------

def test_obter_plano_existente(monkeypatch):
    plano = {
        "id_plano": 1,
        "nome": "basico",
        "valor": Decimal("20.00"),
    }

    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return [plano]

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.obter_plano(1)

    assert resultado == plano
    assert "FROM plano WHERE id_plano = %s" in chamada["sql"]
    assert chamada["params"] == (1,)


def test_obter_plano_inexistente(monkeypatch):
    monkeypatch.setattr(
        service,
        "consultar",
        lambda sql, params: [],
    )

    resultado = service.obter_plano(999)

    assert resultado is None


# --------------------------------------------------
# Criação
# --------------------------------------------------

def test_criar_plano(monkeypatch):
    chamada = {}

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return 10

    monkeypatch.setattr(service, "executar", executar_fake)

    resultado = service.criar_plano("PREMIUM", "50.00")

    assert resultado == 10
    assert "INSERT INTO plano" in chamada["sql"]
    assert chamada["params"][0] == "premium"
    assert chamada["params"][1] == Decimal("50.00")


@pytest.mark.parametrize("nome", ["", "   ", None])
def test_criar_plano_com_nome_invalido(monkeypatch, nome):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.criar_plano(nome, 20)

    assert executar_chamado is False


def test_criar_plano_com_nome_acima_do_limite(monkeypatch):
    executar_chamado = False

    monkeypatch.setattr(
        service,
        "executar",
        lambda sql, params: globals(),
    )

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.criar_plano("A" * 51, 20)

    assert executar_chamado is False


@pytest.mark.parametrize("valor", [0, -1, "0", "-10", None, "abc"])
def test_criar_plano_com_valor_invalido(monkeypatch, valor):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.criar_plano("basico", valor)

    assert executar_chamado is False


# --------------------------------------------------
# Atualização
# --------------------------------------------------

def test_atualizar_plano(monkeypatch):
    chamada = {}

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params

    monkeypatch.setattr(service, "executar", executar_fake)

    service.atualizar_plano(3, "PADRÃO", "35.00")

    assert "UPDATE plano SET nome = %s, valor = %s" in chamada["sql"]
    assert chamada["params"] == (
        "padrão",
        Decimal("35.00"),
        3,
    )


def test_atualizar_plano_com_nome_invalido(monkeypatch):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.atualizar_plano(1, "   ", 20)

    assert executar_chamado is False


def test_atualizar_plano_com_valor_invalido(monkeypatch):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.atualizar_plano(1, "basico", -5)

    assert executar_chamado is False


# --------------------------------------------------
# Exclusão
# --------------------------------------------------

def test_excluir_plano_existente(monkeypatch):
    chamadas = []

    monkeypatch.setattr(
        service,
        "obter_plano",
        lambda id_plano: {"id_plano": id_plano},
    )

    def executar_fake(sql, params):
        chamadas.append((sql, params))

    monkeypatch.setattr(service, "executar", executar_fake)

    service.excluir_plano(5)

    assert len(chamadas) == 1
    assert "DELETE FROM plano" in chamadas[0][0]
    assert chamadas[0][1] == (5,)


def test_excluir_plano_inexistente(monkeypatch):
    executar_chamado = False

    monkeypatch.setattr(
        service,
        "obter_plano",
        lambda id_plano: None,
    )

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.excluir_plano(999)

    assert executar_chamado is False
