
import pytest

from services import conteudo_service


def test_criar_filme(banco_limpo):
    id_conteudo = conteudo_service.criar_conteudo(
        titulo="Interestelar",
        tipo="filme",
        ano_lancamento=2014,
        duracao_minutos=169,
    )

    conteudo = conteudo_service.obter_conteudo(id_conteudo)

    assert conteudo is not None
    assert conteudo["titulo"] == "Interestelar"
    assert conteudo["tipo"] == "filme"
    assert conteudo["ano_lancamento"] == 2014
    assert conteudo["duracao_minutos"] == 169


def test_criar_serie_sem_duracao(banco_limpo):
    id_conteudo = conteudo_service.criar_conteudo(
        titulo="Breaking Bad",
        tipo="serie",
        ano_lancamento=2008,
    )

    conteudo = conteudo_service.obter_conteudo(id_conteudo)

    assert conteudo is not None
    assert conteudo["tipo"] == "serie"
    assert conteudo["duracao_minutos"] is None


def test_criar_conteudo_com_generos(banco_limpo):
    cursor = banco_limpo.cursor()
    try:
        cursor.execute(
            "SELECT id_genero FROM genero WHERE nome = %s",
            ("Drama",),
        )
        id_genero = cursor.fetchone()[0]
    finally:
        cursor.close()

    id_conteudo = conteudo_service.criar_conteudo(
        titulo="O Poderoso Chefão",
        tipo="filme",
        ano_lancamento=1972,
        duracao_minutos=175,
        ids_generos=[id_genero],
    )

    conteudo = conteudo_service.obter_conteudo(id_conteudo)

    assert id_genero in conteudo["ids_generos"]


def test_listar_catalogo_por_tipo_e_titulo(banco_limpo):
    conteudo_service.criar_conteudo(
        "Interestelar", "filme", 2014, 169
    )
    conteudo_service.criar_conteudo(
        "Breaking Bad", "serie", 2008
    )

    resultado = conteudo_service.listar_catalogo(
        busca="Interestelar",
        tipo="filme",
    )

    assert len(resultado) == 1
    assert resultado[0]["titulo"] == "Interestelar"


def test_atualizar_conteudo_e_generos(banco_limpo):
    cursor = banco_limpo.cursor()
    try:
        cursor.execute(
            "SELECT id_genero FROM genero WHERE nome = %s",
            ("Ação",),
        )
        id_genero = cursor.fetchone()[0]
    finally:
        cursor.close()

    id_conteudo = conteudo_service.criar_conteudo(
        "Filme Antigo", "filme", 2000, 100
    )

    conteudo_service.atualizar_conteudo(
        id_conteudo,
        "Filme Atualizado",
        "filme",
        2020,
        120,
        [id_genero],
    )

    conteudo = conteudo_service.obter_conteudo(id_conteudo)

    assert conteudo["titulo"] == "Filme Atualizado"
    assert conteudo["ano_lancamento"] == 2020
    assert conteudo["duracao_minutos"] == 120
    assert id_genero in conteudo["ids_generos"]


def test_excluir_conteudo(banco_limpo):
    id_conteudo = conteudo_service.criar_conteudo(
        "Filme para excluir", "filme", 2010, 100
    )

    conteudo_service.excluir_conteudo(id_conteudo)

    assert conteudo_service.obter_conteudo(id_conteudo) is None


def test_filme_sem_duracao_deve_falhar(banco_limpo):
    with pytest.raises(Exception):
        conteudo_service.criar_conteudo(
            "Filme inválido", "filme", 2020
        )


def test_tipo_invalido_deve_falhar(banco_limpo):
    with pytest.raises(Exception):
        conteudo_service.criar_conteudo(
            "Conteúdo inválido", "documentario", 2020, 100
        )


def test_ano_fora_do_intervalo_deve_falhar(banco_limpo):
    with pytest.raises(Exception):
        conteudo_service.criar_conteudo(
            "Filme inválido", "filme", 1800, 100
        )
