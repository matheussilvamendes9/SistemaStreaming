
import pytest
from database import connection


@pytest.fixture
def banco_teste(monkeypatch):
    # Redireciona temporariamente o banco operacional para o banco de testes.
    monkeypatch.setitem(
        connection.BANCOS,
        "streaming",
        "streaming_test_db"
    )

    conn = connection.get_connection()

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT DATABASE()")
        banco_atual = cursor.fetchone()[0]
        cursor.close()

        # Proteção: impede que os testes usem o banco de desenvolvimento.
        assert banco_atual == "streaming_test_db", (
            f"Banco incorreto: {banco_atual}"
        )

        yield conn

    finally:
        conn.close()


@pytest.fixture
def banco_limpo(banco_teste):
    """Prepara o banco de testes e restaura os dados iniciais."""

    def limpar():
        banco_teste.rollback()

        cursor = banco_teste.cursor()

        try:
            # Limpeza respeitando as dependências entre tabelas.
            tabelas = [
                "historico_reproducao",
                "assinatura",
                "conteudo_genero",
                "episodio",
                "conteudo",
                "usuario",
                "plano",
                "genero",
            ]

            for tabela in tabelas:
                cursor.execute(f"DELETE FROM {tabela}")

            # Restaura os planos iniciais.
            cursor.executemany(
                """
                INSERT INTO plano (nome, valor)
                VALUES (%s, %s)
                """,
                [
                    ("basico", 20.00),
                    ("padrao", 35.00),
                    ("premium", 50.00),
                ],
            )

            # Restaura os gêneros iniciais.
            cursor.executemany(
                """
                INSERT INTO genero (nome)
                VALUES (%s)
                """,
                [
                    ("Ação",),
                    ("Aventura",),
                    ("Animação",),
                    ("Comédia",),
                    ("Drama",),
                    ("Fantasia",),
                    ("Ficção Científica",),
                    ("Romance",),
                    ("Suspense",),
                    ("Terror",),
                    ("Documentário",),
                    ("Musical",),
                ],
            )

            banco_teste.commit()

        except Exception:
            banco_teste.rollback()
            raise

        finally:
            cursor.close()

    limpar()

    try:
        yield banco_teste
    finally:
        limpar()
