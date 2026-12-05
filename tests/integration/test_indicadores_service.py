
from datetime import date

from services import (
    assinatura_service,
    conteudo_service,
    historico_service,
    indicadores_service,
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


def obter_id_plano(banco_limpo, nome):
    cursor = banco_limpo.cursor()

    try:
        cursor.execute(
            "SELECT id_plano FROM plano WHERE nome = %s",
            (nome,),
        )
        return cursor.fetchone()[0]

    finally:
        cursor.close()


def test_indicadores_inicialmente_zerados(banco_limpo):
    resultado = indicadores_service.obter_indicadores()

    assert resultado["total_usuarios"] == 0
    assert resultado["total_filmes"] == 0
    assert resultado["total_series"] == 0
    assert resultado["total_reproducoes"] == 0
    assert resultado["assinaturas_ativas"] == 0
    assert resultado["top_conteudos"] == []


def test_contagem_de_usuarios(banco_limpo):
    criar_usuario_teste(banco_limpo, "Usuario Um")
    criar_usuario_teste(banco_limpo, "Usuario Dois")

    resultado = indicadores_service.obter_indicadores()

    assert resultado["total_usuarios"] == 2


def test_contagem_de_filmes_e_series(banco_limpo):
    conteudo_service.criar_conteudo(
        "Interestelar", "filme", 2014, 169
    )
    conteudo_service.criar_conteudo(
        "Breaking Bad", "serie", 2008
    )

    resultado = indicadores_service.obter_indicadores()

    assert resultado["total_filmes"] == 1
    assert resultado["total_series"] == 1


def test_contagem_de_reproducoes(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    id_filme_1 = conteudo_service.criar_conteudo(
        "Interestelar", "filme", 2014, 169
    )

    id_filme_2 = conteudo_service.criar_conteudo(
        "Matrix", "filme", 1999, 136
    )

    historico_service.registrar_reproducao(
        id_usuario, id_filme_1, 60
    )

    historico_service.registrar_reproducao(
        id_usuario, id_filme_2, 100
    )

    resultado = indicadores_service.obter_indicadores()

    assert resultado["total_reproducoes"] == 2


def test_contagem_de_assinaturas_ativas(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    assinatura_service.criar_assinatura(
        id_usuario,
        obter_id_plano(banco_limpo, "basico"),
        "2026-01-01",
    )

    resultado = indicadores_service.obter_indicadores()

    assert resultado["assinaturas_ativas"] == 1


def test_ranking_de_conteudos_mais_reproduzidos(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    id_filme_1 = conteudo_service.criar_conteudo(
        "Interestelar", "filme", 2014, 169
    )
    id_filme_2 = conteudo_service.criar_conteudo(
        "O Poderoso Chefão", "filme", 1972, 175
    )

    historico_service.registrar_reproducao(
        id_usuario, id_filme_1, 60
    )

    historico_service.registrar_reproducao(
        id_usuario, id_filme_2, 80
    )

    historico_service.registrar_reproducao(
        id_usuario, id_filme_1, 100
    )

    resultado = indicadores_service.obter_indicadores()

    ranking = resultado["top_conteudos"]

    assert ranking[0]["titulo"] == "Interestelar"
    assert ranking[0]["total_reproducoes"] == 2
    assert ranking[1]["titulo"] == "O Poderoso Chefão"
    assert ranking[1]["total_reproducoes"] == 1


def test_limite_de_conteudos_no_ranking(banco_limpo):
    titulos = ["Filme A", "Filme B", "Filme C"]

    for titulo in titulos:
        conteudo_service.criar_conteudo(
            titulo, "filme", 2020, 100
        )

    resultado = indicadores_service.obter_indicadores(
        limite_top=2
    )

    assert len(resultado["top_conteudos"]) == 2


def test_ranking_inclui_conteudos_sem_reproducoes(banco_limpo):
    conteudo_service.criar_conteudo(
        "Filme sem visualizacao", "filme", 2020, 100
    )

    resultado = indicadores_service.obter_indicadores()

    assert len(resultado["top_conteudos"]) == 1
    assert resultado["top_conteudos"][0]["total_reproducoes"] == 0
