
def test_conexao_utiliza_banco_de_testes(banco_teste):
    cursor = banco_teste.cursor()

    try:
        cursor.execute("SELECT DATABASE()")
        resultado = cursor.fetchone()

        assert resultado[0] == "streaming_test_db"

    finally:
        cursor.close()
