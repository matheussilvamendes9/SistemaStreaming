import os
import requests
from threading import local
from urllib.parse import urlparse, parse_qs
from mocks import catalogo_mock

# API_URL = "http://localhost:8000/api/v1"
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/api/v1")
MODO_MOCK = os.getenv("STREAMHUB_MOCK", "0") == "1"

# Mantém uma sessão HTTP por thread, permitindo reutilizar conexões.
_estado = local()


class ErroAPI(Exception):
    """Erro retornado pela API, preservando o código HTTP."""

    def __init__(self, mensagem, status_code=None):
        super().__init__(mensagem)
        self.status_code = status_code


def fazer_requisicao_mock(metodo, endpoint, token=None, dados=None):

    usuario = {
        "id_usuario": 1,
        "nome": "Usuário Teste",
        "email": "teste@streamhub.com",
        "papel": "usuario"
    }

    if metodo == "GET" and endpoint == "/planos":
        return [
            {"id_plano": 1, "nome": "Básico", "valor": 20.0},
            {"id_plano": 2, "nome": "Padrão", "valor": 35.0},
            {"id_plano": 3, "nome": "Premium", "valor": 50.0}
        ]

    if metodo == "POST" and endpoint == "/auth/login":
        if dados and dados.get("email") == usuario["email"] and dados.get("senha") == "teste123":
            return {
                "access_token": "token_mock",
                "token_type": "bearer",
                "usuario": usuario
            }

        

        raise ErroAPI("E-mail ou senha incorretos.", 401)

    if metodo == "GET" and endpoint == "/auth/me":
        if token != "token_mock":
            raise ErroAPI("Sessão inválida.", 401)

        return usuario

        # Simulação do catálogo
    url = urlparse(endpoint)
    caminho = url.path
    parametros = parse_qs(url.query)

    if metodo == "GET" and (
        caminho == "/generos"
        or caminho == "/conteudos"
        or caminho.startswith("/conteudos/")
    ):
        if token != "token_mock":
            raise ErroAPI("Sessão inválida.", 401)

        if caminho == "/generos":
            return catalogo_mock.listar_generos()

        if caminho == "/conteudos":
            busca = parametros.get("busca", [None])[0]
            tipo = parametros.get("tipo", [None])[0]
            genero = parametros.get("id_genero", [None])[0]

            return catalogo_mock.listar_catalogo(
                busca=busca,
                tipo=tipo,
                id_genero=int(genero) if genero else None
            )

        partes = caminho.strip("/").split("/")

        try:
            id_conteudo = int(partes[1])

            if len(partes) == 2:
                return catalogo_mock.obter_conteudo(id_conteudo)

            if len(partes) == 3 and partes[2] == "episodios":
                catalogo_mock.obter_conteudo(id_conteudo)
                return catalogo_mock.listar_episodios(id_conteudo)

        except ValueError as erro:
            raise ErroAPI(str(erro), 404)

    raise ErroAPI(f"Endpoint ainda não simulado: {endpoint}", 501)

def obter_sessao():
    """Obtém ou cria uma sessão HTTP persistente para a thread atual."""
    if not hasattr(_estado, "sessao"):
        _estado.sessao = requests.Session()

    return _estado.sessao


def fazer_requisicao(metodo, endpoint, token=None, dados=None):
    """
    Realiza uma requisição HTTP para a API do StreamHub.
    """

    if MODO_MOCK:
        return fazer_requisicao_mock(metodo, endpoint, token, dados)

    url = f"{API_URL}{endpoint}"

    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        resposta = obter_sessao().request(
            method=metodo,
            url=url,
            headers=headers,
            json=dados,
            timeout=10
        )

        resposta.raise_for_status()

        if resposta.status_code == 204:
            return None

        return resposta.json()

    except requests.exceptions.HTTPError:
        try:
            erro = resposta.json()
            mensagem = erro.get("detail", "Erro na requisição.")
        except ValueError:
            mensagem = "A API retornou uma resposta inválida."

        raise ErroAPI(mensagem, resposta.status_code)

    except requests.exceptions.ConnectionError:
        raise ErroAPI("Não foi possível conectar à API do StreamHub.")

    except requests.exceptions.Timeout:
        raise ErroAPI("A API demorou muito para responder.")

    except requests.exceptions.RequestException:
        raise ErroAPI("Ocorreu um erro na comunicação com a API.")


# Cache apenas de dados do catálogo, separado por token e modo.
import streamlit as st

@st.cache_data(ttl=30, max_entries=256, show_spinner=False)
def consultar_catalogo(endpoint, token, modo_mock):
    return fazer_requisicao("GET", endpoint, token=token)
