
def test_banco_limpo_preserva_dados_iniciais(banco_limpo):
    cursor = banco_limpo.cursor()

    try:
        # Verifica se as tabelas operacionais começam vazias.
        tabelas_vazias = [
            "usuario",
            "conteudo",
            "assinatura",
            "episodio",
            "historico_reproducao",
            "conteudo_genero",
        ]

        for tabela in tabelas_vazias:
            cursor.execute(f"SELECT COUNT(*) FROM {tabela}")
            quantidade = cursor.fetchone()[0]

            assert quantidade == 0, (
                f"A tabela {tabela} deveria começar vazia."
            )

        # Verifica os planos iniciais.
        cursor.execute("SELECT COUNT(*) FROM plano")
        assert cursor.fetchone()[0] == 3

        # Verifica os gêneros iniciais.
        cursor.execute("SELECT COUNT(*) FROM genero")
        assert cursor.fetchone()[0] == 12

    finally:
        cursor.close()
