import pytest

import services.usuario_service as service
from database.erros import ErroAplicacao

SENHA = "SenhaForte123!"


@pytest.fixture
def sem_transacao(monkeypatch):
    """Garante que, em entradas invalidas, nenhuma transacao e aberta."""
    chamada = {"aberta": False}

    def transacao_fake():
        chamada["aberta"] = True
        raise AssertionError("transacao nao deveria ser aberta")

    monkeypatch.setattr("services.auth_service.transacao", transacao_fake)
    return chamada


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
# Seguranca: senha_hash nunca e selecionada
# --------------------------------------------------

def test_colunas_nao_incluem_senha_hash():
    assert "senha_hash" not in service._COLUNAS
    assert "papel" in service._COLUNAS


def test_consultas_nao_selecionam_senha_hash(monkeypatch):
    sqls = []

    def consultar_fake(sql, params=None):
        sqls.append(sql)
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    service.listar_usuarios()
    service.listar_usuarios("ana")
    service.obter_usuario(1)

    assert len(sqls) == 3
    assert all("senha_hash" not in sql for sql in sqls)
    assert all("SELECT *" not in sql for sql in sqls)


# --------------------------------------------------
# Criacao (delegada ao auth_service.criar_conta)
# --------------------------------------------------

def test_criar_usuario_delega_ao_auth_service(monkeypatch):
    recebido = {}

    def criar_conta_fake(*args, **kwargs):
        recebido["args"] = args
        recebido["kwargs"] = kwargs
        return 10

    monkeypatch.setattr(service.auth_service, "criar_conta", criar_conta_fake)

    resultado = service.criar_usuario("Ana", "ana@email.com", SENHA, 1)

    assert resultado == 10
    assert recebido["args"] == ("Ana", "ana@email.com", SENHA, "usuario", 1)


def test_criar_usuario_admin(monkeypatch):
    recebido = {}

    monkeypatch.setattr(
        service.auth_service,
        "criar_conta",
        lambda *args, **kwargs: recebido.update(args=args) or 11,
    )

    service.criar_usuario("Admin", "admin@email.com", SENHA, 1, papel="admin")

    assert recebido["args"][3] == "admin"


@pytest.mark.parametrize("nome", ["", "   ", None])
def test_criar_usuario_com_nome_invalido(sem_transacao, nome):
    with pytest.raises(ErroAplicacao):
        service.criar_usuario(nome, "ana@email.com", SENHA, 1)

    assert sem_transacao["aberta"] is False


def test_criar_usuario_com_nome_acima_do_limite(sem_transacao):
    with pytest.raises(ErroAplicacao):
        service.criar_usuario("A" * 121, "ana@email.com", SENHA, 1)

    assert sem_transacao["aberta"] is False


@pytest.mark.parametrize(
    "email",
    ["", "email-invalido", "ana@", "@email.com", None],
)
def test_criar_usuario_com_email_invalido(sem_transacao, email):
    with pytest.raises(ErroAplicacao):
        service.criar_usuario("Ana", email, SENHA, 1)

    assert sem_transacao["aberta"] is False


@pytest.mark.parametrize("senha", ["", "123", "curta", None, "a" * 73])
def test_criar_usuario_com_senha_invalida(sem_transacao, senha):
    with pytest.raises(ErroAplicacao):
        service.criar_usuario("Ana", "ana@email.com", senha, 1)

    assert sem_transacao["aberta"] is False


def test_criar_usuario_com_papel_invalido(sem_transacao):
    with pytest.raises(ErroAplicacao):
        service.criar_usuario("Ana", "ana@email.com", SENHA, 1, papel="root")

    assert sem_transacao["aberta"] is False


def test_criar_usuario_sem_plano(sem_transacao):
    with pytest.raises(ErroAplicacao):
        service.criar_usuario("Ana", "ana@email.com", SENHA, None)

    assert sem_transacao["aberta"] is False


# --------------------------------------------------
# Atualizacao
# --------------------------------------------------

@pytest.fixture
def usuario_existente(monkeypatch):
    monkeypatch.setattr(
        service,
        "obter_usuario",
        lambda id_usuario: {"id_usuario": id_usuario},
    )


def test_atualizar_usuario(monkeypatch, usuario_existente):
    chamada = {}

    def executar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params

    monkeypatch.setattr(service, "executar", executar_fake)

    service.atualizar_usuario(5, "Carlos", "CARLOS@EMAIL.COM")

    assert "UPDATE usuario SET nome = %s, email = %s" in chamada["sql"]
    assert chamada["params"] == ("Carlos", "carlos@email.com", 5)


def test_atualizar_usuario_sem_senha_e_papel_nao_mexe_neles(
    monkeypatch, usuario_existente
):
    monkeypatch.setattr(service, "executar", lambda sql, params: None)

    def nao_deve_chamar(*args, **kwargs):
        raise AssertionError("nao deveria ser chamado")

    monkeypatch.setattr(service.auth_service, "definir_senha", nao_deve_chamar)
    monkeypatch.setattr(service.auth_service, "definir_papel", nao_deve_chamar)

    service.atualizar_usuario(5, "Carlos", "carlos@email.com")


def test_atualizar_usuario_com_senha_e_papel(monkeypatch, usuario_existente):
    monkeypatch.setattr(service, "executar", lambda sql, params: None)
    chamadas = {}

    monkeypatch.setattr(
        service.auth_service,
        "definir_senha",
        lambda id_usuario, senha: chamadas.update(senha=(id_usuario, senha)),
    )
    monkeypatch.setattr(
        service.auth_service,
        "definir_papel",
        lambda id_usuario, papel: chamadas.update(papel=(id_usuario, papel)),
    )

    service.atualizar_usuario(
        5, "Carlos", "carlos@email.com", senha=SENHA, papel="admin"
    )

    assert chamadas["senha"] == (5, SENHA)
    assert chamadas["papel"] == (5, "admin")


def test_atualizar_usuario_com_dados_invalidos(monkeypatch, usuario_existente):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.atualizar_usuario(5, "", "email-invalido")

    assert executar_chamado is False


def test_atualizar_usuario_com_senha_invalida_nao_grava_nada(
    monkeypatch, usuario_existente
):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.atualizar_usuario(5, "Carlos", "carlos@email.com", senha="123")

    assert executar_chamado is False


def test_atualizar_usuario_com_papel_invalido_nao_grava_nada(
    monkeypatch, usuario_existente
):
    executar_chamado = False

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.atualizar_usuario(
            5, "Carlos", "carlos@email.com", papel="root"
        )

    assert executar_chamado is False


def test_atualizar_usuario_inexistente(monkeypatch):
    executar_chamado = False

    monkeypatch.setattr(service, "obter_usuario", lambda id_usuario: None)

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao, match="nao encontrado"):
        service.atualizar_usuario(999, "Carlos", "carlos@email.com")

    assert executar_chamado is False


# --------------------------------------------------
# Exclusao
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