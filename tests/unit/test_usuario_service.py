
import pytest

import services.usuario_service as service
from database.erros import ErroAplicacao


# --------------------------------------------------
# Listagem
# --------------------------------------------------

def test_listar_usuarios(monkeypatch):
    usuarios = [
        {"id_usuario": 1, "nome": "Ana", "email": "ana@email.com"},
        {"id_usuario": 2, "nome": "Bruno", "email": "bruno@email.com"},
    ]

    chamada = {}

    def consultar_fake(sql):
        chamada["sql"] = sql
        return usuarios

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.listar_usuarios()

    assert resultado == usuarios
    assert "FROM usuario" in chamada["sql"]
    assert "ORDER BY nome" in chamada["sql"]


def test_listar_usuarios_com_busca(monkeypatch):
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.listar_usuarios("  ana  ")

    assert resultado == []
    assert "nome LIKE %s OR email LIKE %s" in chamada["sql"]
    assert chamada["params"] == ("%ana%", "%ana%")


def test_listar_usuarios_com_busca_vazia(monkeypatch):
    chamada = {}

    def consultar_fake(sql):
        chamada["sql"] = sql
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    service.listar_usuarios("   ")

    assert "WHERE" not in chamada["sql"]


# --------------------------------------------------
# Consulta individual
# --------------------------------------------------

def test_obter_usuario_existente(monkeypatch):
    usuario = {
        "id_usuario": 5,
        "nome": "Carlos",
        "email": "carlos@email.com",
    }

    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return [usuario]

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.obter_usuario(5)

    assert resultado == usuario
    assert "WHERE id_usuario = %s" in chamada["sql"]
    assert chamada["params"] == (5,)


def test_obter_usuario_inexistente(monkeypatch):
    monkeypatch.setattr(service, "consultar", lambda sql, params: [])

    resultado = service.obter_usuario(999)

    assert resultado is None


# --------------------------------------------------
# Criação
# --------------------------------------------------

def test_criar_usuario(monkeypatch):
    chamada = {}

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return 10

    monkeypatch.setattr(service, "executar", executar_fake)

    resultado = service.criar_usuario("Ana", "ANA@EMAIL.COM")

    assert resultado == 10
    assert "INSERT INTO usuario" in chamada["sql"]
    assert chamada["params"] == ("Ana", "ana@email.com")


@pytest.mark.parametrize("nome", ["", "   ", None])
def test_criar_usuario_com_nome_invalido(monkeypatch, nome):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.criar_usuario(nome, "ana@email.com")

    assert executar_chamado is False


def test_criar_usuario_com_nome_acima_do_limite(monkeypatch):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.criar_usuario("A" * 101, "ana@email.com")

    assert executar_chamado is False


@pytest.mark.parametrize(
    "email",
    ["", "email-invalido", "ana@", "@email.com", None],
)
def test_criar_usuario_com_email_invalido(monkeypatch, email):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.criar_usuario("Ana", email)

    assert executar_chamado is False


# --------------------------------------------------
# Atualização
# --------------------------------------------------

def test_atualizar_usuario(monkeypatch):
    chamada = {}

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params

    monkeypatch.setattr(service, "executar", executar_fake)

    service.atualizar_usuario(5, "Carlos", "CARLOS@EMAIL.COM")

    assert "UPDATE usuario SET nome = %s, email = %s" in chamada["sql"]
    assert chamada["params"] == ("Carlos", "carlos@email.com", 5)


def test_atualizar_usuario_com_dados_invalidos(monkeypatch):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.atualizar_usuario(5, "", "email-invalido")

    assert executar_chamado is False


# --------------------------------------------------
# Exclusão
# --------------------------------------------------

def test_excluir_usuario_existente(monkeypatch):
    chamadas = []

    monkeypatch.setattr(
        service,
        "obter_usuario",
        lambda id_usuario: {"id_usuario": id_usuario},
    )

    def executar_fake(sql, params):
        chamadas.append((sql, params))

    monkeypatch.setattr(service, "executar", executar_fake)

    service.excluir_usuario(5)

    assert len(chamadas) == 1
    assert "DELETE FROM usuario" in chamadas[0][0]
    assert chamadas[0][1] == (5,)


def test_excluir_usuario_inexistente(monkeypatch):
    executar_chamado = False

    monkeypatch.setattr(service, "obter_usuario", lambda id_usuario: None)

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.excluir_usuario(999)

    assert executar_chamado is False
