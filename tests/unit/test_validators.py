
import pytest
from datetime import date, datetime

from database.erros import ErroAplicacao
from services.validators import (
    exigir_texto,
    validar_email,
    validar_inteiro,
    validar_decimal,
    validar_valor_monetario,
    validar_opcao,
    validar_data,
)


# ==========================================
# TESTES DE TEXTO
# ==========================================

def test_exigir_texto_valido():
    assert exigir_texto("  StreamHub  ", "titulo") == "StreamHub"


@pytest.mark.parametrize("valor", ["", "   ", None])
def test_exigir_texto_obrigatorio(valor):
    with pytest.raises(ErroAplicacao):
        exigir_texto(valor, "titulo")


def test_exigir_texto_limite_maximo():
    with pytest.raises(ErroAplicacao):
        exigir_texto("A" * 256, "titulo", 255)


# ==========================================
# TESTES DE E-MAIL
# ==========================================

def test_validar_email_valido():
    assert validar_email("TESTE@EMAIL.COM") == "teste@email.com"


@pytest.mark.parametrize(
    "email",
    ["", "email", "email@", "@email.com", "email.com"]
)
def test_validar_email_invalido(email):
    with pytest.raises(ErroAplicacao):
        validar_email(email)


# ==========================================
# TESTES DE NÚMEROS INTEIROS
# ==========================================

def test_validar_inteiro_valido():
    assert validar_inteiro("10", "quantidade", 1, 100) == 10


def test_validar_inteiro_abaixo_minimo():
    with pytest.raises(ErroAplicacao):
        validar_inteiro(0, "quantidade", 1)


def test_validar_inteiro_acima_maximo():
    with pytest.raises(ErroAplicacao):
        validar_inteiro(101, "quantidade", 1, 100)


def test_validar_inteiro_texto_invalido():
    with pytest.raises(ErroAplicacao):
        validar_inteiro("abc", "quantidade")


# ==========================================
# TESTES DE NÚMEROS DECIMAIS
# ==========================================

def test_validar_decimal_valido():
    assert validar_decimal("12.345", "progresso") == 12.35


def test_validar_decimal_abaixo_minimo():
    with pytest.raises(ErroAplicacao):
        validar_decimal(-1, "progresso", 0)


@pytest.mark.parametrize("valor", ["abc", float("inf"), float("nan")])
def test_validar_decimal_invalido(valor):
    with pytest.raises(ErroAplicacao):
        validar_decimal(valor, "progresso")


# ==========================================
# TESTES DE VALOR MONETÁRIO
# ==========================================

def test_validar_valor_monetario_valido():
    assert validar_valor_monetario("29.90") == 29.9


@pytest.mark.parametrize("valor", [0, -10, -0.01])
def test_validar_valor_monetario_invalido(valor):
    with pytest.raises(ErroAplicacao):
        validar_valor_monetario(valor)


# ==========================================
# TESTES DE OPÇÕES
# ==========================================

def test_validar_opcao_valida():
    assert validar_opcao(" FILME ", ("filme", "serie"), "tipo") == "filme"


def test_validar_opcao_invalida():
    with pytest.raises(ErroAplicacao):
        validar_opcao("documentario", ("filme", "serie"), "tipo")


# ==========================================
# TESTES DE DATAS
# ==========================================

def test_validar_data_string():
    assert validar_data("2026-12-02", "data") == date(2026, 12, 2)


def test_validar_data_datetime():
    resultado = validar_data(
        datetime(2026, 12, 2, 10, 30),
        "data"
    )
    assert resultado == date(2026, 12, 2)


def test_validar_data_invalida():
    with pytest.raises(ErroAplicacao):
        validar_data("02/12/2026", "data")


def test_validar_data_obrigatoria():
    with pytest.raises(ErroAplicacao):
        validar_data(None, "data")


def test_validar_data_opcional():
    assert validar_data(None, "data", obrigatoria=False) is None
