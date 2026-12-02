
import pytest

from services import plano_service


def test_listar_planos_iniciais(banco_limpo):
    resultado = plano_service.listar_planos()

    assert len(resultado) == 3
    nomes = [plano["nome"] for plano in resultado]

    assert "basico" in nomes
    assert "padrao" in nomes
    assert "premium" in nomes


def test_obter_plano_existente(banco_limpo):
    planos = plano_service.listar_planos()
    id_plano = planos[0]["id_plano"]

    resultado = plano_service.obter_plano(id_plano)

    assert resultado is not None
    assert resultado["id_plano"] == id_plano


def test_obter_plano_inexistente(banco_limpo):
    resultado = plano_service.obter_plano(999999)

    assert resultado is None


def test_criar_plano(banco_limpo):
    id_plano = plano_service.criar_plano("Estudante", 15.90)

    resultado = plano_service.obter_plano(id_plano)

    assert resultado is not None
    assert resultado["nome"] == "estudante"
    assert float(resultado["valor"]) == pytest.approx(15.90)


def test_atualizar_plano(banco_limpo):
    id_plano = plano_service.criar_plano("Estudante", 15.90)

    plano_service.atualizar_plano(id_plano, "Universitario", 18.90)

    resultado = plano_service.obter_plano(id_plano)

    assert resultado["nome"] == "universitario"
    assert float(resultado["valor"]) == pytest.approx(18.90)


def test_excluir_plano(banco_limpo):
    id_plano = plano_service.criar_plano("Temporario", 10.00)

    plano_service.excluir_plano(id_plano)

    assert plano_service.obter_plano(id_plano) is None


def test_excluir_plano_inexistente_deve_falhar(banco_limpo):
    with pytest.raises(Exception):
        plano_service.excluir_plano(999999)


def test_criar_plano_com_nome_vazio_deve_falhar(banco_limpo):
    with pytest.raises(Exception):
        plano_service.criar_plano("   ", 15.00)


def test_criar_plano_com_valor_zero_deve_falhar(banco_limpo):
    with pytest.raises(Exception):
        plano_service.criar_plano("Estudante", 0)


def test_criar_plano_com_nome_acima_do_limite_deve_falhar(banco_limpo):
    with pytest.raises(Exception):
        plano_service.criar_plano("A" * 51, 15.00)
