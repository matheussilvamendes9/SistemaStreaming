
from services import usuario_service


def test_criar_usuario(banco_limpo):
    id_usuario = usuario_service.criar_usuario(
        "Maria Silva",
        "maria@teste.com"
    )

    usuario = usuario_service.obter_usuario(id_usuario)

    assert usuario is not None
    assert usuario["nome"] == "Maria Silva"
    assert usuario["email"] == "maria@teste.com"


def test_listar_usuarios(banco_limpo):
    usuario_service.criar_usuario(
        "Maria Silva",
        "maria@teste.com"
    )
    usuario_service.criar_usuario(
        "João Santos",
        "joao@teste.com"
    )

    usuarios = usuario_service.listar_usuarios()

    assert len(usuarios) == 2
    assert usuarios[0]["nome"] == "João Santos"
    assert usuarios[1]["nome"] == "Maria Silva"


def test_buscar_usuario_por_nome(banco_limpo):
    usuario_service.criar_usuario(
        "Maria Silva",
        "maria@teste.com"
    )
    usuario_service.criar_usuario(
        "João Santos",
        "joao@teste.com"
    )

    usuarios = usuario_service.listar_usuarios(busca="Maria")

    assert len(usuarios) == 1
    assert usuarios[0]["nome"] == "Maria Silva"


def test_atualizar_usuario(banco_limpo):
    id_usuario = usuario_service.criar_usuario(
        "Maria Silva",
        "maria@teste.com"
    )

    usuario_service.atualizar_usuario(
        id_usuario,
        "Maria Souza",
        "maria.souza@teste.com"
    )

    usuario = usuario_service.obter_usuario(id_usuario)

    assert usuario["nome"] == "Maria Souza"
    assert usuario["email"] == "maria.souza@teste.com"


def test_excluir_usuario(banco_limpo):
    id_usuario = usuario_service.criar_usuario(
        "Maria Silva",
        "maria@teste.com"
    )

    usuario_service.excluir_usuario(id_usuario)

    usuario = usuario_service.obter_usuario(id_usuario)

    assert usuario is None
