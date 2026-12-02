
from contextlib import contextmanager

import pytest

import services.conteudo_service as service
from database.erros import ErroAplicacao


class CursorFake:
    def __init__(self):
        self.lastrowid = 42
        self.executions = []
        self.batch_executions = []

    def execute(self, sql, params=None):
        self.executions.append((sql, params))

    def executemany(self, sql, params):
        self.batch_executions.append((sql, params))


@pytest.fixture
def cursor_fake(monkeypatch):
    cursor = CursorFake()

    @contextmanager
    def transacao_fake():
        yield cursor

    monkeypatch.setattr(service, "transacao", transacao_fake)
    return cursor


# --------------------------------------------------
# Validações
# --------------------------------------------------

def test_validar_filme_valido():
    resultado = service._validar("Interestelar", "filme", 2014, 169)

    assert resultado == ("Interestelar", "filme", 2014, 169)


def test_validar_serie_sem_duracao():
    resultado = service._validar("Breaking Bad", "serie", 2008, None)

    assert resultado == ("Breaking Bad", "serie", 2008, None)


def test_validar_serie_ignora_duracao_informada():
    resultado = service._validar("Breaking Bad", "serie", 2008, 50)

    assert resultado == ("Breaking Bad", "serie", 2008, None)


@pytest.mark.parametrize(
    "titulo,tipo,ano,duracao",
    [
        ("", "filme", 2020, 100),
        ("   ", "filme", 2020, 100),
        ("Filme", "documentario", 2020, 100),
        ("Filme", "filme", 1887, 100),
        ("Filme", "filme", 2101, 100),
        ("Filme", "filme", 2020, None),
        ("Filme", "filme", 2020, 0),
        ("Filme", "filme", 2020, -10),
    ],
)
def test_validar_dados_invalidos(titulo, tipo, ano, duracao):
    with pytest.raises(ErroAplicacao):
        service._validar(titulo, tipo, ano, duracao)


# --------------------------------------------------
# Criação
# --------------------------------------------------

def test_criar_filme_com_generos(cursor_fake):
    id_conteudo = service.criar_conteudo(
        "Interestelar",
        "filme",
        2014,
        169,
        [3, 1, 3, 2],
    )

    assert id_conteudo == 42

    assert cursor_fake.executions[0][1] == (
        "Interestelar", "filme", 2014, 169
    )

    assert cursor_fake.executions[1][1] == (42,)

    assert cursor_fake.batch_executions[0][1] == [
        (42, 1),
        (42, 2),
        (42, 3),
    ]


def test_criar_serie_sem_generos(cursor_fake):
    id_conteudo = service.criar_conteudo(
        "Breaking Bad",
        "serie",
        2008,
    )

    assert id_conteudo == 42
    assert cursor_fake.executions[0][1] == (
        "Breaking Bad", "serie", 2008, None
    )
    assert cursor_fake.batch_executions == []


def test_criar_conteudo_invalido_nao_abre_transacao(monkeypatch):
    transacao_chamada = False

    def transacao_fake():
        nonlocal transacao_chamada
        transacao_chamada = True

    monkeypatch.setattr(service, "transacao", transacao_fake)

    with pytest.raises(ErroAplicacao):
        service.criar_conteudo("Filme", "filme", 2020)

    assert transacao_chamada is False


# --------------------------------------------------
# Atualização
# --------------------------------------------------

def test_atualizar_conteudo(cursor_fake):
    service.atualizar_conteudo(
        10,
        "Interestelar atualizado",
        "filme",
        2014,
        170,
        [2, 1, 2],
    )

    assert cursor_fake.executions[0][1] == (
        "Interestelar atualizado", "filme", 2014, 170, 10
    )

    assert cursor_fake.executions[1][1] == (10,)

    assert cursor_fake.batch_executions[0][1] == [
        (10, 1),
        (10, 2),
    ]


def test_atualizar_serie_salva_duracao_como_none(cursor_fake):
    service.atualizar_conteudo(
        15,
        "Série atualizada",
        "serie",
        2020,
        50,
    )

    assert cursor_fake.executions[0][1] == (
        "Série atualizada", "serie", 2020, None, 15
    )


# --------------------------------------------------
# Consulta e exclusão
# --------------------------------------------------

def test_obter_conteudo_com_generos(monkeypatch):
    chamadas = []

    def consultar_fake(sql, params):
        chamadas.append((sql, params))

        if "FROM conteudo WHERE" in sql:
            return [{
                "id_conteudo": 10,
                "titulo": "Interestelar",
                "tipo": "filme",
            }]

        return [
            {"id_genero": 1},
            {"id_genero": 3},
        ]

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.obter_conteudo(10)

    assert resultado["titulo"] == "Interestelar"
    assert resultado["ids_generos"] == [1, 3]
    assert len(chamadas) == 2


def test_obter_conteudo_inexistente(monkeypatch):
    monkeypatch.setattr(service, "consultar", lambda sql, params: [])

    resultado = service.obter_conteudo(999)

    assert resultado is None


def test_excluir_conteudo_existente(monkeypatch):
    chamadas = []

    monkeypatch.setattr(
        service,
        "obter_conteudo",
        lambda id_conteudo: {"id_conteudo": id_conteudo},
    )

    def executar_fake(sql, params):
        chamadas.append((sql, params))

    monkeypatch.setattr(service, "executar", executar_fake)

    service.excluir_conteudo(10)

    assert len(chamadas) == 1
    assert chamadas[0][1] == (10,)
    assert "DELETE FROM conteudo" in chamadas[0][0]


def test_excluir_conteudo_inexistente(monkeypatch):
    executar_chamado = False

    monkeypatch.setattr(service, "obter_conteudo", lambda id: None)

    def executar_fake(sql, params):
        nonlocal executar_chamado
        executar_chamado = True

    monkeypatch.setattr(service, "executar", executar_fake)

    with pytest.raises(ErroAplicacao):
        service.excluir_conteudo(999)

    assert executar_chamado is False


# --------------------------------------------------
# Listagem do catálogo
# --------------------------------------------------

def test_listar_catalogo_com_todos_os_filtros(monkeypatch):
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    resultado = service.listar_catalogo(
        busca="  Interestelar  ",
        tipo="filme",
        id_genero=3,
    )

    assert resultado == []
    assert chamada["params"] == ("%Interestelar%", "filme", 3)
    assert "c.titulo LIKE %s" in chamada["sql"]
    assert "c.tipo = %s" in chamada["sql"]
    assert "id_genero = %s" in chamada["sql"]


def test_listar_catalogo_sem_filtros(monkeypatch):
    chamada = {}

    def consultar_fake(sql, params):
        chamada["sql"] = sql
        chamada["params"] = params
        return []

    monkeypatch.setattr(service, "consultar", consultar_fake)

    service.listar_catalogo()

    assert chamada["params"] == ()
    assert "ORDER BY c.titulo" in chamada["sql"]
