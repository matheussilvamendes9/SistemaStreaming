from contextlib import contextmanager
from unittest.mock import Mock

from datetime import date
from decimal import Decimal

import pytest

import services.assinatura_service as service
from database.erros import ErroAplicacao


DATA_INICIO = date(2026, 12, 1)
DATA_TERMINO = date(2026, 12, 2)

PLANO = {
    "id_plano": 1,
    "nome": "basico",
    "valor": Decimal("20.00"),
}


def configurar_plano(monkeypatch, plano=PLANO):
    monkeypatch.setattr(
        service,
        "obter_plano",
        lambda id_plano: plano,
    )


# --------------------------------------------------
# Listagem
# --------------------------------------------------

def test_listar_assinaturas_sem_filtros(monkeypatch):
    resultado_esperado = [{"id_assinatura": 1}]
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return resultado_esperado

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.listar_assinaturas()

    assert resultado == resultado_esperado
    assert chamada["params"] == ()
    assert "FROM assinatura a" in chamada["sql"]
    assert "ORDER BY a.data_inicio DESC" in chamada["sql"]


def test_listar_assinaturas_filtrando_usuario(monkeypatch):
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    service.listar_assinaturas(id_usuario=5)

    assert "a.id_usuario = %s" in chamada["sql"]
    assert chamada["params"] == (5,)


def test_listar_assinaturas_filtrando_status(monkeypatch):
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    service.listar_assinaturas(status="ativa")

    assert "a.status = %s" in chamada["sql"]
    assert chamada["params"] == ("ativa",)


def test_listar_assinaturas_com_dois_filtros(monkeypatch):
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    service.listar_assinaturas(id_usuario=5, status="cancelada")

    assert "a.id_usuario = %s" in chamada["sql"]
    assert "a.status = %s" in chamada["sql"]
    assert chamada["params"] == (5, "cancelada")


def test_listar_assinaturas_ignora_status_invalido(monkeypatch):
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    service.listar_assinaturas(status="invalido")

    assert "a.status = %s" not in chamada["sql"]
    assert chamada["params"] == ()


# --------------------------------------------------
# Consulta individual
# --------------------------------------------------

def test_obter_assinatura_existente(monkeypatch):
    assinatura = {"id_assinatura": 10}
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return [assinatura]

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.obter_assinatura(10)

    assert resultado == assinatura
    assert chamada["params"] == (10,)


def test_obter_assinatura_inexistente(monkeypatch):
    monkeypatch.setattr(
        service,
        "consultar",
        lambda sql, params: [],
    )

    assert service.obter_assinatura(999) is None


# --------------------------------------------------
# Validações
# --------------------------------------------------

def test_validar_assinatura_ativa(monkeypatch):
    configurar_plano(monkeypatch)

    dados = service._validar(
        2, 1, DATA_INICIO, None, "ativa", None
    )

    assert dados == (
        2,
        1,
        Decimal("20.00"),
        DATA_INICIO,
        None,
        "ativa",
    )


def test_validar_usa_valor_atual_do_plano(monkeypatch):
    configurar_plano(monkeypatch)

    dados = service._validar(
        2, 1, DATA_INICIO, None, "ativa", None
    )

    assert dados[2] == Decimal("20.00")


def test_validar_preserva_valor_informado(monkeypatch):
    configurar_plano(monkeypatch)

    dados = service._validar(
        2, 1, DATA_INICIO, None, "ativa", "25.50"
    )

    assert dados[2] == Decimal("25.50")


def test_validar_valor_vazio_usa_valor_do_plano(monkeypatch):
    configurar_plano(monkeypatch)

    dados = service._validar(
        2, 1, DATA_INICIO, None, "ativa", ""
    )

    assert dados[2] == Decimal("20.00")


@pytest.mark.parametrize(
    "id_usuario,id_plano",
    [(0, 1), (-1, 1), (2, 0), (2, -1)],
)
def test_validar_ids_invalidos(monkeypatch, id_usuario, id_plano):
    configurar_plano(monkeypatch)

    with pytest.raises(ErroAplicacao):
        service._validar(
            id_usuario, id_plano, DATA_INICIO, None, "ativa", None
        )


def test_validar_assinatura_com_status_invalido(monkeypatch):
    configurar_plano(monkeypatch)

    with pytest.raises(ErroAplicacao):
        service._validar(
            2, 1, DATA_INICIO, None, "pendente", None
        )


def test_validar_assinatura_ativa_com_termino(monkeypatch):
    configurar_plano(monkeypatch)

    with pytest.raises(ErroAplicacao):
        service._validar(
            2, 1, DATA_INICIO, DATA_TERMINO, "ativa", None
        )


@pytest.mark.parametrize("status", ["cancelada", "expirada"])
def test_validar_assinatura_encerrada_sem_termino(monkeypatch, status):
    configurar_plano(monkeypatch)

    with pytest.raises(ErroAplicacao):
        service._validar(
            2, 1, DATA_INICIO, None, status, None
        )


def test_validar_termino_anterior_ao_inicio(monkeypatch):
    configurar_plano(monkeypatch)

    with pytest.raises(ErroAplicacao):
        service._validar(
            2, 1, DATA_TERMINO, DATA_INICIO, "cancelada", None
        )


def test_validar_plano_inexistente(monkeypatch):
    configurar_plano(monkeypatch, None)

    with pytest.raises(ErroAplicacao, match="Plano nao encontrado"):
        service._validar(
            2, 1, DATA_INICIO, None, "ativa", None
        )


def test_validar_valor_invalido(monkeypatch):
    configurar_plano(monkeypatch)

    with pytest.raises(ErroAplicacao):
        service._validar(
            2, 1, DATA_INICIO, None, "ativa", -10
        )


# --------------------------------------------------
# Criação
# --------------------------------------------------

def test_criar_assinatura(monkeypatch):
    configurar_plano(monkeypatch)

    chamada = {}

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return 15

    monkeypatch.setattr(service, "executar", executar_fake)

    resultado = service.criar_assinatura(
        2, 1, DATA_INICIO
    )

    assert resultado == 15
    assert "INSERT INTO assinatura" in chamada["sql"]
    assert chamada["params"] == (
        2,
        1,
        Decimal("20.00"),
        DATA_INICIO,
        None,
        "ativa",
    )


def test_criar_assinatura_cancelada(monkeypatch):
    configurar_plano(monkeypatch)

    chamada = {}

    def executar_fake(sql, params):
        chamada["params"] = params
        return 16

    monkeypatch.setattr(service, "executar", executar_fake)

    resultado = service.criar_assinatura(
        2, 1, DATA_INICIO,
        data_termino=DATA_TERMINO,
        status="cancelada",
    )

    assert resultado == 16
    assert chamada["params"][4] == DATA_TERMINO
    assert chamada["params"][5] == "cancelada"


def test_criar_assinatura_invalida_nao_executa_insert(monkeypatch):
    configurar_plano(monkeypatch)

    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.criar_assinatura(
            2, 1, DATA_INICIO,
            data_termino=DATA_TERMINO,
            status="ativa",
        )

    assert executar_chamado is False


# --------------------------------------------------
# Atualização
# --------------------------------------------------

def test_atualizar_assinatura(monkeypatch):
    configurar_plano(monkeypatch)
    cursor = Mock()
    cursor.fetchone.return_value = {"id_usuario": 2, "id_plano": 1}

    @contextmanager
    def transacao_fake():
        yield cursor

    monkeypatch.setattr(service, "transacao", transacao_fake)
    service.atualizar_assinatura(10, 2, 1, DATA_INICIO)
    assert cursor.execute.call_count == 2
    sql, params = cursor.execute.call_args_list[0].args
    assert "FOR UPDATE" in sql
    assert params == (10,)
    sql, params = cursor.execute.call_args_list[1].args
    assert "UPDATE assinatura SET" in sql
    assert params == (Decimal("20.00"), DATA_INICIO, None, "ativa", 10)


def test_atualizar_assinatura_invalida_nao_executa_update(monkeypatch):
    configurar_plano(monkeypatch)

    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.atualizar_assinatura(
            10, 2, 1, DATA_INICIO,
            data_termino=DATA_TERMINO,
            status="ativa",
        )

    assert executar_chamado is False


# --------------------------------------------------
# Encerramento
# --------------------------------------------------

def test_encerrar_assinatura(monkeypatch):
    assinatura = {
        "id_assinatura": 10,
        "status": "ativa",
        "data_inicio": DATA_INICIO,
    }

    monkeypatch.setattr(
        service,
        "obter_assinatura",
        lambda id_assinatura: assinatura,
    )

    chamada = {}

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params

    monkeypatch.setattr(service, "executar", executar_fake)

    service.encerrar_assinatura(
        10, DATA_TERMINO, "cancelada"
    )

    assert "UPDATE assinatura SET status" in chamada["sql"]
    assert chamada["params"] == (
        "cancelada",
        DATA_TERMINO,
        10,
    )


def test_encerrar_assinatura_expirada(monkeypatch):
    assinatura = {
        "id_assinatura": 10,
        "status": "ativa",
        "data_inicio": DATA_INICIO,
    }

    monkeypatch.setattr(
        service,
        "obter_assinatura",
        lambda id_assinatura: assinatura,
    )

    chamada = {}

    monkeypatch.setattr(
        service,
        "executar",
        lambda sql, params: chamada.update(params=params),
    )

    service.encerrar_assinatura(
        10, DATA_TERMINO, "expirada"
    )

    assert chamada["params"][0] == "expirada"


def test_encerrar_assinatura_inexistente(monkeypatch):
    executar_chamado = False

    monkeypatch.setattr(
        service,
        "obter_assinatura",
        lambda id_assinatura: None,
    )

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao, match="Assinatura nao encontrada"):
        service.encerrar_assinatura(999, DATA_TERMINO)

    assert executar_chamado is False


def test_encerrar_assinatura_ja_encerrada(monkeypatch):
    assinatura = {
        "id_assinatura": 10,
        "status": "cancelada",
        "data_inicio": DATA_INICIO,
    }

    monkeypatch.setattr(
        service,
        "obter_assinatura",
        lambda id_assinatura: assinatura,
    )

    with pytest.raises(ErroAplicacao, match="Somente assinaturas ativas"):
        service.encerrar_assinatura(10, DATA_TERMINO)


def test_encerrar_assinatura_com_data_anterior_ao_inicio(monkeypatch):
    assinatura = {
        "id_assinatura": 10,
        "status": "ativa",
        "data_inicio": DATA_TERMINO,
    }

    monkeypatch.setattr(
        service,
        "obter_assinatura",
        lambda id_assinatura: assinatura,
    )

    with pytest.raises(ErroAplicacao, match="anterior"):
        service.encerrar_assinatura(10, DATA_INICIO)


def test_encerrar_assinatura_com_status_invalido(monkeypatch):
    with pytest.raises(ErroAplicacao):
        service.encerrar_assinatura(
            10, DATA_TERMINO, "ativa"
        )


# --------------------------------------------------
# Exclusão
# --------------------------------------------------

def test_excluir_assinatura_existente(monkeypatch):
    chamada = {}

    monkeypatch.setattr(
        service,
        "obter_assinatura",
        lambda id_assinatura: {"id_assinatura": id_assinatura},
    )

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params

    monkeypatch.setattr(service, "executar", executar_fake)

    service.excluir_assinatura(10)

    assert "DELETE FROM assinatura" in chamada["sql"]
    assert chamada["params"] == (10,)


def test_excluir_assinatura_inexistente(monkeypatch):
    executar_chamado = False

    monkeypatch.setattr(
        service,
        "obter_assinatura",
        lambda id_assinatura: None,
    )

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.excluir_assinatura(999)

    assert executar_chamado is False
