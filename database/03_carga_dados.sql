-- ============================================================================
-- SISTEMA DE RECOMENDAÇÃO DE FILMES - CARGA INICIAL DE DADOS (PostgreSQL 15+)
-- Equipe Netuno - Universidade de Pernambuco (UPE)
-- ============================================================================

SET client_encoding = 'UTF8';

BEGIN;

-- 1. USUÁRIOS (inclui usuários ativos, usuário novo sem avaliações e 1 admin)
INSERT INTO usuario (id, nome, email, senha_hash, perfil) VALUES
  (1, 'Ana Clara',     'ana.clara@email.com',     '$2b$12$hashExemploAna1234567890',     'USUARIO'),
  (2, 'Lucas Mendes',  'lucas.mendes@email.com',  '$2b$12$hashExemploLucas123456789',    'USUARIO'),
  (3, 'Mariana Costa', 'mariana.costa@email.com', '$2b$12$hashExemploMariana1234567',    'USUARIO'),
  (4, 'Pedro Rocha',   'pedro.rocha@email.com',   '$2b$12$hashExemploPedro123456789',    'USUARIO'),
  (5, 'Sofia Almeida', 'sofia.almeida@email.com', '$2b$12$hashExemploSofia123456789',    'USUARIO'),
  (6, 'Admin Sistema', 'admin@recomendacao.com',  '$2b$12$hashExemploAdmin123456789',    'ADMIN');

-- 2. DIRETORES
INSERT INTO diretor (id_dir, nome) VALUES
  (1, 'Christopher Nolan'),
  (2, 'Denis Villeneuve'),
  (3, 'Bong Joon-ho'),
  (4, 'Greta Gerwig'),
  (5, 'Fernando Meirelles'),
  (6, 'Hayao Miyazaki');

-- 3. CLASSIFICAÇÕES INDICATIVAS
INSERT INTO classificacao (id_class, descricao, idade_minima) VALUES
  (1, 'Livre',   0),
  (2, '10 anos', 10),
  (3, '12 anos', 12),
  (4, '14 anos', 14),
  (5, '16 anos', 16),
  (6, '18 anos', 18);

-- 4. PREMIAÇÕES
INSERT INTO premiacao (id_pre, nome) VALUES
  (1, 'Oscar'),
  (2, 'Globo de Ouro'),
  (3, 'Festival de Cannes'),
  (4, 'BAFTA');

-- 5. GÊNEROS (inclui 1 gênero inativo para testar RN10)
INSERT INTO genero (id_gen, nome, ativo) VALUES
  (1, 'Ficção Científica', TRUE),
  (2, 'Drama',             TRUE),
  (3, 'Suspense',          TRUE),
  (4, 'Ação',              TRUE),
  (5, 'Animação',          TRUE),
  (6, 'Comédia',           TRUE),
  (7, 'Documentário',      FALSE);

-- 6. PROTAGONISTAS
INSERT INTO protagonista (id_pro, nome) VALUES
  (1, 'Cillian Murphy'),
  (2, 'Timothée Chalamet'),
  (3, 'Song Kang-ho'),
  (4, 'Margot Robbie'),
  (5, 'Alexandre Rodrigues'),
  (6, 'Matthew McConaughey'),
  (7, 'Leonardo DiCaprio');

-- 7. FILMES (inclui filme com diretor NULL e filme inativo)
INSERT INTO filme (id, titulo, ano, duracao_min, sinopse, ativo, id_dir, id_class) VALUES
  (1, 'Interestelar',            2014, 169, 'Exploradores viajam através de um buraco de minhoca no espaço.',       TRUE,  1,    3),
  (2, 'Oppenheimer',             2023, 180, 'A história do físico J. Robert Oppenheimer e do Projeto Manhattan.',   TRUE,  1,    5),
  (3, 'Duna: Parte Dois',        2024, 166, 'Paul Atreides se une aos Fremen em busca de vingança em Arrakis.',     TRUE,  2,    4),
  (4, 'Parasita',                2019, 132, 'Uma família desempregada se infiltra na casa de uma família rica.',    TRUE,  3,    5),
  (5, 'Cidade de Deus',          2002, 130, 'O crescimento do crime organizado na Cidade de Deus, Rio de Janeiro.', TRUE,  5,    6),
  (6, 'A Viagem de Chihiro',     2001, 125, 'Uma garota entra em um mundo mágico governado por espíritos.',         TRUE,  6,    1),
  (7, 'Barbie',                  2023, 114, 'Barbie parte para o mundo real após uma crise existencial.',           TRUE,  4,    3),
  (8, 'A Origem',                2010, 148, 'Um ladrão invade os sonhos das pessoas para implantar ideias.',        TRUE,  1,    4),
  (9, 'Curta Experimental',      2025,  45, 'Obra independente sem diretor creditado no catálogo.',                 TRUE,  NULL, 2),
  (10,'Catálogo Antigo Inativo', 1998, 102, 'Filme desativado administrativamente.',                                FALSE, NULL, 3);

-- 8. FILME_GENERO (RN04: todo filme possui ao menos 1 gênero)
INSERT INTO filme_genero (id_filme, id_gen) VALUES
  (1, 1), (1, 2),
  (2, 2), (2, 3),
  (3, 1), (3, 4),
  (4, 2), (4, 3),
  (5, 2), (5, 4),
  (6, 5),
  (7, 6),
  (8, 1), (8, 3), (8, 4),
  (9, 2),
  (10, 6);

-- 9. FILME_PROTAGONISTA
INSERT INTO filme_protagonista (id_filme, id_pro) VALUES
  (1, 6), -- Interestelar / Matthew McConaughey
  (2, 1), -- Oppenheimer / Cillian Murphy
  (3, 2), -- Duna 2 / Timothée Chalamet
  (4, 3), -- Parasita / Song Kang-ho
  (5, 5), -- Cidade de Deus / Alexandre Rodrigues
  (7, 4), -- Barbie / Margot Robbie
  (8, 7); -- A Origem / Leonardo DiCaprio

-- 10. INDICAÇÕES (vinculadas a filmes e protagonistas que atuaram neles)
INSERT INTO indicacao (id_filme, id_pre, id_pro, ano, categoria, venceu) VALUES
  (2, 1, 1, 2024, 'Melhor Ator',             TRUE),
  (2, 1, 1, 2024, 'Melhor Filme',            TRUE),
  (4, 1, 3, 2020, 'Melhor Filme',            TRUE),
  (4, 3, 3, 2019, 'Palma de Ouro',           TRUE),
  (3, 1, 2, 2025, 'Melhor Ator',             FALSE),
  (5, 1, 5, 2004, 'Melhor Direção',          FALSE),
  (1, 1, 6, 2015, 'Melhores Efeitos Visuais',TRUE);

-- 11. AVALIAÇÕES
-- Ana (1), Lucas (2) e Mariana (3) avaliaram os filmes 1, 2 e 4 (3 em comum -> RN07).
-- Lucas e Mariana também avaliaram bem os filmes 3, 5 e 6, que Ana ainda não viu.
-- Filmes 8 e 9 ficam sem avaliações (Relatório 5).
INSERT INTO avaliacao (id_usuario, id_filme, nota, comentario) VALUES
  -- Ana Clara (id 1)
  (1, 1, 5, 'Obra-prima de ficção científica.'),
  (1, 2, 5, 'Atuação impecável e trilha marcante.'),
  (1, 4, 4, NULL),
  -- Lucas Mendes (id 2)
  (2, 1, 5, NULL),
  (2, 2, 4, NULL),
  (2, 4, 5, 'Roteiro brilhante.'),
  (2, 3, 5, NULL),
  (2, 6, 5, NULL),
  -- Mariana Costa (id 3)
  (3, 1, 4, NULL),
  (3, 2, 5, NULL),
  (3, 4, 5, NULL),
  (3, 3, 4, NULL),
  (3, 5, 5, 'Clássico nacional.'),
  -- Pedro Rocha (id 4)
  (4, 1, 4, NULL),
  (4, 3, 4, NULL),
  (4, 5, 4, NULL),
  (4, 7, 3, NULL);

-- Sincroniza as sequences GENERATED BY DEFAULT AS IDENTITY após inserção manual de IDs
SELECT setval(pg_get_serial_sequence('usuario', 'id'),           COALESCE((SELECT MAX(id) FROM usuario), 1));
SELECT setval(pg_get_serial_sequence('diretor', 'id_dir'),       COALESCE((SELECT MAX(id_dir) FROM diretor), 1));
SELECT setval(pg_get_serial_sequence('classificacao', 'id_class'),COALESCE((SELECT MAX(id_class) FROM classificacao), 1));
SELECT setval(pg_get_serial_sequence('premiacao', 'id_pre'),     COALESCE((SELECT MAX(id_pre) FROM premiacao), 1));
SELECT setval(pg_get_serial_sequence('genero', 'id_gen'),        COALESCE((SELECT MAX(id_gen) FROM genero), 1));
SELECT setval(pg_get_serial_sequence('protagonista', 'id_pro'),  COALESCE((SELECT MAX(id_pro) FROM protagonista), 1));
SELECT setval(pg_get_serial_sequence('filme', 'id'),             COALESCE((SELECT MAX(id) FROM filme), 1));
SELECT setval(pg_get_serial_sequence('avaliacao', 'id'),         COALESCE((SELECT MAX(id) FROM avaliacao), 1));

COMMIT;
