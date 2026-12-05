# MySQL com os scripts do projeto executados na primeira inicialização.
FROM mysql:8.0

COPY docker/db/00_criar_bancos.sql /docker-entrypoint-initdb.d/00_criar_bancos.sql
COPY database/criar_tabelas.sql    /docker-entrypoint-initdb.d/01_criar_tabelas.sql
COPY database/popular_catalogo.sql /docker-entrypoint-initdb.d/02_popular_catalogo.sql

# Remove finais de linha do Windows (CRLF), que atrapalham o DELIMITER dos triggers.
RUN sed -i 's/\r$//' /docker-entrypoint-initdb.d/*.sql
