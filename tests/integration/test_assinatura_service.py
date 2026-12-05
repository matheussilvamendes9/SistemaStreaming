
import pytest
from datetime import date

from services import assinatura_service
from database.erros import ErroAplicacao

def obter_id_plano(banco_limpo, nome):
    cursor = banco_limpo.cursor()
    try:
        cursor.execute(
            "SELECT id_plano FROM plano WHERE nome = %s",
            (nome,),
        )
        resultado = cursor.fetchone()
        assert resultado is not None, f"Plano {nome} não encontrado."
        return resultado[0]
    finally:
        cursor.close()

def criar_usuario_teste(banco_limpo, nome="Usuario Teste"):
    cursor = banco_limpo.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO usuario (nome, email, senha_hash, papel)
            VALUES (%s, %s, %s, %s)
            """,
            (
                nome,
                f"{nome.lower().replace(' ', '.')}.{date.today().isoformat()}@teste.com",
                "$2b$12$hashficticioapenasparateste",
                "usuario",
            ),
        )
        banco_limpo.commit()
        return cursor.lastrowid
    finally:
        cursor.close()


def test_listar_assinaturas_inicialmente_vazio(banco_limpo):
    resultado = assinatura_service.listar_assinaturas()
    assert resultado == []


def test_criar_assinatura(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    id_assinatura = assinatura_service.criar_assinatura(
        id_usuario=id_usuario,
        id_plano=obter_id_plano(banco_limpo, "basico"),
        data_inicio="2026-01-01",
    )

    resultado = assinatura_service.obter_assinatura(id_assinatura)

    assert resultado is not None
    assert resultado["id_usuario"] == id_usuario
    assert resultado["id_plano"] == obter_id_plano(banco_limpo, "basico")
    assert resultado["status"] == "ativa"
    assert float(resultado["valor"]) == pytest.approx(20.00)


def test_listar_assinaturas_filtrando_usuario(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    assinatura_service.criar_assinatura(
        id_usuario, obter_id_plano(banco_limpo, "basico"), "2026-01-01"
    )

    resultado = assinatura_service.listar_assinaturas(
        id_usuario=id_usuario
    )

    assert len(resultado) == 1
    assert resultado[0]["id_usuario"] == id_usuario


def test_listar_assinaturas_filtrando_status(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    assinatura_service.criar_assinatura(
        id_usuario, obter_id_plano(banco_limpo, "basico"), "2026-01-01"
    )

    resultado = assinatura_service.listar_assinaturas(status="ativa")

    assert len(resultado) == 1
    assert resultado[0]["status"] == "ativa"


def test_obter_assinatura_inexistente(banco_limpo):
    assert assinatura_service.obter_assinatura(999999) is None


def test_atualizar_assinatura(banco_limpo):
    usuario = criar_usuario_teste(banco_limpo)
    plano = obter_id_plano(banco_limpo, "basico")
    assinatura = assinatura_service.criar_assinatura(usuario, plano, "2026-01-01")
    assinatura_service.atualizar_assinatura(assinatura, usuario, plano, "2026-01-01", valor=25)
    resultado = assinatura_service.obter_assinatura(assinatura)
    assert resultado["id_plano"] == plano
    assert resultado["id_usuario"] == usuario
    assert float(resultado["valor"]) == pytest.approx(25)


def test_edicao_nao_permite_trocar_plano_ou_titular(banco_limpo):
    usuario = criar_usuario_teste(banco_limpo)
    outro = criar_usuario_teste(banco_limpo, "Outro Usuario")
    plano = obter_id_plano(banco_limpo, "basico")
    novo = obter_id_plano(banco_limpo, "padrao")
    assinatura = assinatura_service.criar_assinatura(usuario, plano, "2026-01-01")
    for titular, destino in [(usuario, novo), (outro, plano)]:
        with pytest.raises(ErroAplicacao, match="Use a troca de plano"):
            assinatura_service.atualizar_assinatura(assinatura, titular, destino, "2026-01-01")
    resultado = assinatura_service.obter_assinatura(assinatura)
    assert resultado["id_plano"] == plano
    assert resultado["id_usuario"] == usuario


def test_trocar_plano_preserva_historico(banco_limpo):
    usuario = criar_usuario_teste(banco_limpo)
    basico = obter_id_plano(banco_limpo, "basico")
    padrao = obter_id_plano(banco_limpo, "padrao")
    anterior = assinatura_service.criar_assinatura(usuario, basico, "2026-01-01")
    nova = assinatura_service.trocar_plano(anterior, padrao, id_usuario_autorizado=usuario)
    assert nova != anterior
    antiga = assinatura_service.obter_assinatura(anterior)
    atual = assinatura_service.obter_assinatura(nova)
    assert antiga["status"] == "cancelada"
    assert antiga["id_plano"] == basico
    assert float(antiga["valor"]) == pytest.approx(20)
    assert antiga["data_termino"] == date.today()
    assert atual["status"] == "ativa"
    assert atual["id_plano"] == padrao
    assert atual["id_usuario"] == usuario
    assert atual["data_inicio"] == date.today()
    assert atual["data_termino"] is None
    assert float(atual["valor"]) == pytest.approx(35)
    assert len(assinatura_service.listar_assinaturas(id_usuario=usuario)) == 2
    assert len(assinatura_service.listar_assinaturas(id_usuario=usuario, status="ativa")) == 1


def test_encerrar_assinatura(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    id_assinatura = assinatura_service.criar_assinatura(
        id_usuario, obter_id_plano(banco_limpo, "basico"), "2026-01-01"
    )

    assinatura_service.encerrar_assinatura(
        id_assinatura,
        data_termino="2026-02-01",
        status="cancelada",
    )

    resultado = assinatura_service.obter_assinatura(id_assinatura)

    assert resultado["status"] == "cancelada"
    assert str(resultado["data_termino"]) == "2026-02-01"


def test_encerrar_assinatura_como_expirada(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    id_assinatura = assinatura_service.criar_assinatura(
        id_usuario, obter_id_plano(banco_limpo, "basico"), "2026-01-01"
    )

    assinatura_service.encerrar_assinatura(
        id_assinatura,
        data_termino="2026-02-01",
        status="expirada",
    )

    resultado = assinatura_service.obter_assinatura(id_assinatura)

    assert resultado["status"] == "expirada"


def test_excluir_assinatura(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    id_assinatura = assinatura_service.criar_assinatura(
        id_usuario, obter_id_plano(banco_limpo, "basico"), "2026-01-01"
    )

    assinatura_service.excluir_assinatura(id_assinatura)

    assert assinatura_service.obter_assinatura(id_assinatura) is None


def test_nao_permite_duas_assinaturas_ativas(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    assinatura_service.criar_assinatura(
        id_usuario, obter_id_plano(banco_limpo, "basico"), "2026-01-01"
    )

    with pytest.raises(Exception):
        assinatura_service.criar_assinatura(
            id_usuario, obter_id_plano(banco_limpo, "padrao"), "2026-01-02"
        )


def test_nao_permite_termino_em_assinatura_ativa(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    with pytest.raises(Exception):
        assinatura_service.criar_assinatura(
            id_usuario, obter_id_plano(banco_limpo, "basico"), "2026-01-01",
            data_termino="2026-02-01",
        )


def test_nao_permite_assinatura_cancelada_sem_termino(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    with pytest.raises(Exception):
        assinatura_service.criar_assinatura(
            id_usuario, obter_id_plano(banco_limpo, "basico"), "2026-01-01",
            status="cancelada",
        )


def test_nao_permite_data_termino_anterior_ao_inicio(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    with pytest.raises(Exception):
        assinatura_service.criar_assinatura(
            id_usuario,
            obter_id_plano(banco_limpo, "basico"),
            "2026-02-01",
            data_termino="2026-01-01",
            status="cancelada",
        )

def test_nao_permite_plano_inexistente(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    with pytest.raises(Exception):
        assinatura_service.criar_assinatura(
            id_usuario, 999999, "2026-01-01"
        )


def test_nao_permite_valor_zero(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    with pytest.raises(Exception):
        assinatura_service.criar_assinatura(
            id_usuario, obter_id_plano(banco_limpo, "basico"), "2026-01-01",
            valor=0,
        )


def test_nao_permite_encerrar_assinatura_inexistente(banco_limpo):
    with pytest.raises(Exception):
        assinatura_service.encerrar_assinatura(999999)


def test_nao_permite_encerrar_assinatura_ja_encerrada(banco_limpo):
    id_usuario = criar_usuario_teste(banco_limpo)

    id_assinatura = assinatura_service.criar_assinatura(
        id_usuario, obter_id_plano(banco_limpo, "basico"), "2026-01-01"
    )

    assinatura_service.encerrar_assinatura(
        id_assinatura, "2026-02-01"
    )

    with pytest.raises(Exception):
        assinatura_service.encerrar_assinatura(id_assinatura)
