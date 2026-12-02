from services import plano_service, usuario_service

SENHA = "SenhaForte123!"


def _id_plano():
    return plano_service.listar_planos()[0]["id_plano"]


def _criar(nome, email, papel="usuario"):
    return usuario_service.criar_usuario(nome, email, SENHA, _id_plano(), papel)


def test_criar_usuario(banco_limpo):
    id_usuario = _criar("Maria Silva", "maria@teste.com")

    usuario = usuario_service.obter_usuario(id_usuario)

    assert usuario is not None
    assert usuario["nome"] == "Maria Silva"
    assert usuario["email"] == "maria@teste.com"
    assert usuario["papel"] == "usuario"


def test_listar_usuarios(banco_limpo):
    _criar("Maria Silva", "maria@teste.com")
    _criar("João Santos", "joao@teste.com")

    usuarios = usuario_service.listar_usuarios()

    assert len(usuarios) == 2
    assert usuarios[0]["nome"] == "João Santos"
    assert usuarios[1]["nome"] == "Maria Silva"


def test_buscar_usuario_por_nome(banco_limpo):
    _criar("Maria Silva", "maria@teste.com")
    _criar("João Santos", "joao@teste.com")

    usuarios = usuario_service.listar_usuarios(busca="Maria")

    assert len(usuarios) == 1
    assert usuarios[0]["nome"] == "Maria Silva"


def test_atualizar_usuario(banco_limpo):
    id_usuario = _criar("Maria Silva", "maria@teste.com")

    usuario_service.atualizar_usuario(
        id_usuario,
        "Maria Souza",
        "maria.souza@teste.com"
    )

    usuario = usuario_service.obter_usuario(id_usuario)

    assert usuario["nome"] == "Maria Souza"
    assert usuario["email"] == "maria.souza@teste.com"
    assert usuario["papel"] == "usuario"


def test_excluir_usuario(banco_limpo):
    id_usuario = _criar("Maria Silva", "maria@teste.com")

    usuario_service.excluir_usuario(id_usuario)

    assert usuario_service.obter_usuario(id_usuario) is None


# ---------- novos: seguranca e autenticacao ----------

def test_usuario_nao_expoe_senha_hash(banco_limpo):
    id_usuario = _criar("Maria Silva", "maria@teste.com")

    assert "senha_hash" not in usuario_service.obter_usuario(id_usuario)
    assert all("senha_hash" not in u for u in usuario_service.listar_usuarios())


def test_usuario_criado_consegue_autenticar(banco_limpo):
    from services import auth_service

    _criar("Maria Silva", "maria@teste.com")

    usuario = auth_service.autenticar("maria@teste.com", SENHA)

    assert usuario["email"] == "maria@teste.com"
    assert "senha_hash" not in usuario


def test_atualizar_senha_e_papel(banco_limpo):
    from services import auth_service

    id_usuario = _criar("Maria Silva", "maria@teste.com")

    usuario_service.atualizar_usuario(
        id_usuario, "Maria Silva", "maria@teste.com",
        senha="NovaSenha456!", papel="admin",
    )

    assert usuario_service.obter_usuario(id_usuario)["papel"] == "admin"
    assert auth_service.autenticar("maria@teste.com", "NovaSenha456!")