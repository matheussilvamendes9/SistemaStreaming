
import pytest

from services import conteudo_service, genero_service


def test_listar_generos_iniciais(banco_limpo):
    resultado = genero_service.listar_generos()

    assert len(resultado) == 12
    assert any(g["nome"] == "Drama" for g in resultado)


def test_criar_genero(banco_limpo):
    id_genero = genero_service.criar_genero("Ficção")

    resultado = genero_service.listar_generos()
    genero = next(
        (g for g in resultado if g["id_genero"] == id_genero),
        None,
    )

    assert genero is not None
    assert genero["nome"] == "Ficção"


def test_atualizar_genero(banco_limpo):
    id_genero = genero_service.criar_genero("Ficção")

    genero_service.atualizar_genero(id_genero, "Fantasia Espacial")

    resultado = genero_service.listar_generos()
    genero = next(
        (g for g in resultado if g["id_genero"] == id_genero),
        None,
    )

    assert genero is not None
    assert genero["nome"] == "Fantasia Espacial"


def test_excluir_genero(banco_limpo):
    id_genero = genero_service.criar_genero("Gênero temporário")

    genero_service.excluir_genero(id_genero)

    resultado = genero_service.listar_generos()

    assert not any(
        g["id_genero"] == id_genero for g in resultado
    )


def test_excluir_genero_inexistente_deve_falhar(banco_limpo):
    with pytest.raises(Exception):
        genero_service.excluir_genero(999999)


def test_criar_genero_com_nome_vazio_deve_falhar(banco_limpo):
    with pytest.raises(Exception):
        genero_service.criar_genero("   ")


def test_criar_genero_com_nome_acima_do_limite_deve_falhar(banco_limpo):
    with pytest.raises(Exception):
        genero_service.criar_genero("A" * 51)


def test_listar_generos_conta_conteudos_associados(banco_limpo):
    id_genero = genero_service.criar_genero("Drama Teste")

    conteudo_service.criar_conteudo(
        titulo="Filme de Drama",
        tipo="filme",
        ano_lancamento=2020,
        duracao_minutos=120,
        ids_generos=[id_genero],
    )

    resultado = genero_service.listar_generos()
    genero = next(
        g for g in resultado if g["id_genero"] == id_genero
    )

    assert genero["total_conteudos"] == 1


def test_excluir_genero_remove_associacao_com_conteudo(banco_limpo):
    id_genero = genero_service.criar_genero("Gênero temporário")

    id_conteudo = conteudo_service.criar_conteudo(
        titulo="Filme de teste",
        tipo="filme",
        ano_lancamento=2020,
        duracao_minutos=100,
        ids_generos=[id_genero],
    )

    genero_service.excluir_genero(id_genero)

    conteudo = conteudo_service.obter_conteudo(id_conteudo)

    assert id_genero not in conteudo["ids_generos"]
