
import pytest
from datetime import date, datetime

from services import (
    conteudo_service,
    episodio_service,
    historico_service,
)


def criar_usuario_teste(banco_limpo, nome="Usuario Teste"):
    cursor = banco_limpo.cursor()

    try:
        email = f"{nome.lower().replace(' ', '.')}@teste.com"

        cursor.execute(
            """
            INSERT INTO usuario (nome, email, senha_hash, papel)
            VALUES (%s, %s, %s, %s)
            """,
            (
                nome,
                email,
                "$2b$12$hashficticioapenasparateste",
                "usuario",
            ),
        )

        banco_limpo.commit()
        return cursor.lastrowid

    finally:
        cursor.close()


def criar_filme(titulo="Interestelar"):
    return conteudo_service.criar_conteudo(
        titulo=titulo,
        tipo="filme",
        ano_lancamento=2014,
        duracao_minutos=169,
    )


def criar_serie():
    return conteudo_service.criar_conteudo(
        titulo="Breaking Bad",
        tipo="serie",
        ano_lancamento=2008,
    )


def criar_episodio(id_serie):
    return episodio_service.criar_episodio(
        id_serie,
        "Pilot",
        1,
        1,
        58,
    )


def test_registrar_reproducao_de_filme(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)
    id_filme = criar_filme()

    id_reproducao = historico_service.registrar_reproducao(
        id_usuario,
        id_filme,
        60,
    )

    assert id_reproducao is not None

    historico = historico_service.listar_historico(id_usuario)

    assert len(historico) == 1
    assert historico[0]["conteudo"] == "Interestelar"
    assert historico[0]["tipo"] == "filme"
    assert historico[0]["progresso_minutos"] == 60


def test_registrar_reproducao_de_serie(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)
    id_serie = criar_serie()
    id_episodio = criar_episodio(id_serie)

    id_reproducao = historico_service.registrar_reproducao(
        id_usuario,
        id_serie,
        30,
        id_episodio=id_episodio,
    )

    assert id_reproducao is not None

    historico = historico_service.listar_historico(id_usuario)

    assert len(historico) == 1
    assert historico[0]["conteudo"] == "Breaking Bad"
    assert historico[0]["tipo"] == "serie"
    assert historico[0]["titulo_episodio"] == "Pilot"


def test_listar_historico_inicialmente_vazio(banco_limpo):
    resultado = historico_service.listar_historico()

    assert resultado == []


def test_listar_historico_filtrando_usuario(banco_limpo):
    id_usuario_1 = criar_usuario_teste(
        banco_limpo, "Usuario Um"
    )
    id_usuario_2 = criar_usuario_teste(
        banco_limpo, "Usuario Dois"
    )
    id_filme = criar_filme()

    historico_service.registrar_reproducao(
        id_usuario_1, id_filme, 50
    )
    historico_service.registrar_reproducao(
        id_usuario_2, id_filme, 80
    )

    resultado = historico_service.listar_historico(
        id_usuario=id_usuario_1
    )

    assert len(resultado) == 1
    assert resultado[0]["usuario"] == "Usuario Um"


def test_listar_historico_com_limite(banco_limpo):
    usuario = criar_usuario_teste(banco_limpo)
    ids = [criar_filme(titulo) for titulo in ("Filme A", "Filme B", "Filme C")]
    registros = [historico_service.registrar_reproducao(usuario, filme, 10,
                 data_hora=datetime(2026, 1, i, 10)) for i, filme in enumerate(ids, 1)]
    assert len(historico_service.listar_historico(id_usuario=usuario)) == 3
    resultado = historico_service.listar_historico(id_usuario=usuario, limite=2)
    assert [r["id_reproducao"] for r in resultado] == registros[::-1][:2]


def test_listar_historico_ordenado_por_data(banco_limpo):
    usuario = criar_usuario_teste(banco_limpo)
    recente = historico_service.registrar_reproducao(usuario, criar_filme("Filme B"), 20,
                  data_hora=datetime(2026, 1, 2, 10))
    antigo = historico_service.registrar_reproducao(usuario, criar_filme("Filme A"), 10,
                  data_hora=datetime(2026, 1, 1, 10))
    resultado = historico_service.listar_historico(id_usuario=usuario)
    assert [r["id_reproducao"] for r in resultado] == [recente, antigo]


@pytest.mark.parametrize("serie", [False, True])
def test_reproducao_consecutiva_e_alternancia(banco_limpo, serie):
    usuario = criar_usuario_teste(banco_limpo)
    outro = criar_usuario_teste(banco_limpo, "Outro Usuario")
    if serie:
        conteudo = criar_serie()
        a = (conteudo, criar_episodio(conteudo))
        b = (conteudo, episodio_service.criar_episodio(conteudo, "Segundo", 1, 2, 58))
    else:
        a = (criar_filme("Filme A"), None)
        b = (criar_filme("Filme B"), None)

    def registrar(alvo, progresso, dia, titular=usuario):
        return historico_service.registrar_reproducao(titular, alvo[0], progresso,
                   id_episodio=alvo[1], data_hora=datetime(2026, 1, dia, 10))

    primeiro = registrar(a, 10, 1)
    registrar(a, 15, 2, outro)
    assert registrar(a, 20, 3) == primeiro
    resultado = historico_service.listar_historico(id_usuario=usuario)
    assert len(resultado) == 1
    assert resultado[0]["progresso_minutos"] == 20
    assert resultado[0]["data_hora"] == datetime(2026, 1, 3, 10)
    segundo = registrar(b, 25, 4)
    terceiro = registrar(a, 30, 5)
    assert len({primeiro, segundo, terceiro}) == 3
    assert [r["id_reproducao"] for r in historico_service.listar_historico(usuario)] == [terceiro, segundo, primeiro]
    assert historico_service.listar_historico(outro)[0]["progresso_minutos"] == 15


def test_excluir_reproducao(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)
    id_filme = criar_filme()

    id_reproducao = historico_service.registrar_reproducao(
        id_usuario, id_filme, 60
    )

    historico_service.excluir_reproducao(id_reproducao)

    resultado = historico_service.listar_historico(
        id_usuario=id_usuario
    )

    assert resultado == []


def test_nao_permitir_usuario_inexistente(banco_limpo):
    id_filme = criar_filme()

    with pytest.raises(Exception):
        historico_service.registrar_reproducao(
            999999, id_filme, 30
        )


def test_nao_permitir_conteudo_inexistente(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    with pytest.raises(Exception):
        historico_service.registrar_reproducao(
            id_usuario, 999999, 30
        )


def test_nao_permitir_episodio_em_filme(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)
    id_filme = criar_filme()

    id_serie = criar_serie()
    id_episodio = criar_episodio(id_serie)

    with pytest.raises(Exception):
        historico_service.registrar_reproducao(
            id_usuario,
            id_filme,
            30,
            id_episodio=id_episodio,
        )


def test_serie_exige_episodio(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)
    id_serie = criar_serie()

    with pytest.raises(Exception):
        historico_service.registrar_reproducao(
            id_usuario, id_serie, 30
        )


def test_episodio_deve_pertencer_a_serie(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    id_serie_1 = criar_serie()

    id_serie_2 = conteudo_service.criar_conteudo(
        "Outra Série",
        "serie",
        2020,
    )

    id_episodio = criar_episodio(id_serie_2)

    with pytest.raises(Exception):
        historico_service.registrar_reproducao(
            id_usuario,
            id_serie_1,
            30,
            id_episodio=id_episodio,
        )


def test_nao_permitir_progresso_maior_que_duracao(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)
    id_filme = criar_filme()

    with pytest.raises(Exception):
        historico_service.registrar_reproducao(
            id_usuario, id_filme, 170
        )


def test_nao_permitir_progresso_negativo(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)
    id_filme = criar_filme()

    with pytest.raises(Exception):
        historico_service.registrar_reproducao(
            id_usuario, id_filme, -10
        )


def test_reproducao_consecutiva_com_microssegundos(banco_limpo):
    from datetime import datetime

    id_usuario = criar_usuario_teste(banco_limpo)
    id_filme = criar_filme()

    primeira_data = datetime(2026, 1, 1, 10, 30, 0, 800000)
    segunda_data = datetime(2026, 1, 1, 10, 30, 0, 900000)

    id_primeira = historico_service.registrar_reproducao(
        id_usuario,
        id_filme,
        60,
        data_hora=primeira_data
    )

    id_segunda = historico_service.registrar_reproducao(
        id_usuario,
        id_filme,
        100,
        data_hora=segunda_data
    )

    assert id_primeira == id_segunda

    historico = historico_service.listar_historico(
        id_usuario=id_usuario
    )

    assert len(historico) == 1
    assert historico[0]["progresso_minutos"] == 100
    assert historico[0]["data_hora"] == segunda_data