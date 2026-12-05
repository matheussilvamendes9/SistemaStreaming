-- Carga inicial de desenvolvimento. Executar em catalogo vazio.
USE streaming_db;
SET NAMES utf8mb4;
START TRANSACTION;

INSERT INTO genero (id_genero, nome) VALUES (13, 'Esporte');

INSERT INTO conteudo (id_conteudo, titulo, tipo, ano_lancamento, duracao_minutos) VALUES
(1,'Interestelar','filme',2014,169),
(2,'Breaking Bad','serie',2008,NULL),
(3,'Oppenheimer','filme',2023,180),
(4,'A Origem','filme',2010,148),
(5,'Batman','filme',2022,176),
(6,'Duna: Parte Dois','filme',2024,166),
(7,'Matrix','filme',1999,136),
(8,'Clube da Luta','filme',1999,139),
(9,'Whiplash','filme',2014,107),
(10,'Ilha do Medo','filme',2010,138),
(11,'Dark','serie',2017,NULL),
(12,'Stranger Things','serie',2016,NULL),
(13,'Better Call Saul','serie',2015,NULL),
(14,'The Last of Us','serie',2023,NULL),
(15,'Mr. Robot','serie',2015,NULL),
(16,'Game of Thrones','serie',2011,NULL),
(17,'F1: O Filme','filme',2025,155),
(18,'Avatar','filme',2009,162);

INSERT INTO conteudo_genero (id_conteudo,id_genero) VALUES
(1,5),(1,7),(2,5),(2,9),(3,5),(4,1),(4,7),(5,1),(5,9),
(6,2),(6,7),(7,1),(7,7),(8,5),(8,9),(9,5),(10,5),(10,9),
(11,7),(11,9),(12,7),(12,10),(13,5),(14,5),(14,2),(15,5),(15,9),
(16,5),(16,6),(17,1),(17,5),(17,13),(18,1),(18,2),(18,7);

INSERT INTO episodio (id_episodio,id_serie,titulo,temporada,episodio,duracao_minutos) VALUES
(1,2,'Piloto',1,1,58),
(2,2,'O Gato na Bolsa',1,2,48),
(3,2,'...And the Bag''s in the River',1,3,48),
(4,2,'Seven Thirty-Seven',2,1,47),
(5,2,'Grilled',2,2,48),
(6,11,'Segredos',1,1,52),
(7,11,'Mentiras',1,2,45),
(8,11,'Começos e finais',2,1,54),
(9,12,'O desaparecimento de Will Byers',1,1,49),
(10,12,'A estranha da Maple Street',1,2,56),
(11,13,'Uno',1,1,53),
(12,13,'Mijo',1,2,46),
(13,14,'When You''re Lost in the Darkness',1,1,81),
(14,14,'Infected',1,2,53),
(15,15,'eps1.0_hellofriend.mov',1,1,64),
(16,15,'eps1.1_ones-and-zer0es.mpeg',1,2,47),
(17,16,'Winter Is Coming',1,1,62),
(18,16,'The Kingsroad',1,2,56);

COMMIT;
