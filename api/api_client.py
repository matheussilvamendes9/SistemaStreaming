
import requests
from threading import local

API_URL = "http://localhost:8000/api/v1"

# Mantém uma sessão HTTP por thread, permitindo reutilizar conexões.
_estado = local()


class ErroAPI(Exception):
    """Erro retornado pela API, preservando o código HTTP."""

    def __init__(self, mensagem, status_code=None):
        super().__init__(mensagem)
        self.status_code = status_code


def obter_sessao():
    """Obtém ou cria uma sessão HTTP persistente para a thread atual."""
    if not hasattr(_estado, "sessao"):
        _estado.sessao = requests.Session()

    return _estado.sessao


def fazer_requisicao(metodo, endpoint, token=None, dados=None):
    """
    Realiza uma requisição HTTP para a API do StreamHub.
    """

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
