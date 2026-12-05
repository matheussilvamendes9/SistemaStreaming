-- Executado como root na primeira inicialização do volume.
-- streaming_db e o usuario streamhub_app ja sao criados pelas variaveis MYSQL_* do compose.
CREATE DATABASE IF NOT EXISTS analise_db CHARACTER SET utf8mb4;
CREATE DATABASE IF NOT EXISTS streaming_test_db CHARACTER SET utf8mb4;

GRANT SELECT, INSERT, UPDATE, DELETE ON analise_db.* TO 'streamhub_app'@'%';
GRANT SELECT, INSERT, UPDATE, DELETE ON streaming_test_db.* TO 'streamhub_app'@'%';
