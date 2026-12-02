
import pytest

from services import conteudo_service, episodio_service


def criar_serie():
    return conteudo_service.criar_conteudo(
        titulo="Breaking Bad",
        tipo="serie",
        ano_lancamento=2008,
    )


def test_criar_episodio(banco_limpo):
    id_serie = criar_serie()

    id_episodio = episodio_service.criar_episodio(
        id_serie,
        "Pilot",
        1,
        1,
        58,
    )

    episodio = episodio_service.obter_episodio(id_episodio)

    assert episodio is not None
    assert episodio["titulo"] == "Pilot"
    assert episodio["temporada"] == 1
    assert episodio["episodio"] == 1
    assert episodio["duracao_minutos"] == 58


def test_listar_episodios(banco_limpo):
    id_serie = criar_serie()

    episodio_service.criar_episodio(
        id_serie, "Pilot", 1, 1, 58
    )
    episodio_service.criar_episodio(
        id_serie, "Cat's in the Bag", 1, 2, 48
    )

    resultado = episodio_service.listar_episodios()

    assert len(resultado) == 2


def test_listar_episodios_filtrando_por_serie(banco_limpo):
    id_serie_1 = criar_serie()

    id_serie_2 = conteudo_service.criar_conteudo(
        "Outra Série", "serie", 2020
    )

    episodio_service.criar_episodio(
        id_serie_1, "Pilot", 1, 1, 58
    )
    episodio_service.criar_episodio(
        id_serie_2, "Episódio 1", 1, 1, 45
    )

    resultado = episodio_service.listar_episodios(id_serie_1)

    assert len(resultado) == 1
    assert resultado[0]["id_serie"] == id_serie_1


def test_obter_episodio_inexistente(banco_limpo):
    assert episodio_service.obter_episodio(999999) is None


def test_atualizar_episodio(banco_limpo):
    id_serie = criar_serie()

    id_episodio = episodio_service.criar_episodio(
        id_serie, "Pilot", 1, 1, 58
    )

    episodio_service.atualizar_episodio(
        id_episodio,
        "Pilot Atualizado",
        1,
        1,
        60,
    )

    episodio = episodio_service.obter_episodio(id_episodio)

    assert episodio["titulo"] == "Pilot Atualizado"
    assert episodio["duracao_minutos"] == 60


def test_excluir_episodio(banco_limpo):
    id_serie = criar_serie()

    id_episodio = episodio_service.criar_episodio(
        id_serie, "Pilot", 1, 1, 58
    )

    episodio_service.excluir_episodio(id_episodio)

    assert episodio_service.obter_episodio(id_episodio) is None


def test_excluir_episodio_inexistente_deve_falhar(banco_limpo):
    with pytest.raises(Exception):
        episodio_service.excluir_episodio(999999)


def test_nao_permitir_episodio_em_filme(banco_limpo):
    id_filme = conteudo_service.criar_conteudo(
        "Interestelar", "filme", 2014, 169
    )

    with pytest.raises(Exception):
        episodio_service.criar_episodio(
            id_filme, "Episódio inválido", 1, 1, 50
        )


def test_nao_permitir_duracao_invalida(banco_limpo):
    id_serie = criar_serie()

    with pytest.raises(Exception):
        episodio_service.criar_episodio(
            id_serie, "Pilot", 1, 1, 0
        )
