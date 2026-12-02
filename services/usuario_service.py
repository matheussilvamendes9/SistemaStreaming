"""RF01 - CRUD de usuarios (senha e papel delegados ao auth_service)."""
from database.connection import consultar, executar
from database.erros import ErroAplicacao
from services import auth_service
from services.validators import exigir_texto, validar_email, validar_opcao

# Nunca inclui senha_hash.
_COLUNAS = "id_usuario, nome, email, papel, data_cadastro"


def listar_usuarios(busca=None):
    if busca and busca.strip():
        like = f"%{busca.strip()}%"
        return consultar(
            f"SELECT {_COLUNAS} FROM usuario WHERE nome LIKE %s OR email LIKE %s ORDER BY nome",
            (like, like),
        )
    return consultar(f"SELECT {_COLUNAS} FROM usuario ORDER BY nome")


def obter_usuario(id_usuario):
    r = consultar(f"SELECT {_COLUNAS} FROM usuario WHERE id_usuario = %s", (id_usuario,))
    return r[0] if r else None


def criar_usuario(nome, email, senha, id_plano, papel="usuario"):
    """Cria usuario + assinatura inicial (mesma transacao do cadastro)."""
    return auth_service.criar_conta(nome, email, senha, papel, id_plano)


def atualizar_usuario(id_usuario, nome, email, senha=None, papel=None):
    """senha e papel so mudam se informados."""
    if not obter_usuario(id_usuario):
        raise ErroAplicacao("Usuario nao encontrado.")
    nome = exigir_texto(nome, "nome", 120)
    email = validar_email(email)
    if senha is not None:
        auth_service.validar_senha(senha)
    if papel is not None:
        validar_opcao(papel, auth_service.PAPEIS, "papel")

    executar("UPDATE usuario SET nome = %s, email = %s WHERE id_usuario = %s",
             (nome, email, id_usuario))
    if senha is not None:
        auth_service.definir_senha(id_usuario, senha)
    if papel is not None:
        auth_service.definir_papel(id_usuario, papel)


def excluir_usuario(id_usuario):
    if not obter_usuario(id_usuario):
        raise ErroAplicacao("Usuario nao encontrado.")
    executar("DELETE FROM usuario WHERE id_usuario = %s", (id_usuario,))