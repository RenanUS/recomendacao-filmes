SET NAMES utf8mb4;

DROP DATABASE IF EXISTS sistema_recomendacao_filmes;

CREATE DATABASE sistema_recomendacao_filmes
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- ============================================================================
-- SISTEMA DE RECOMENDAÇÃO DE FILMES - SCRIPT DDL (MySQL 8.0+)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS sistema_recomendacao_filmes
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE sistema_recomendacao_filmes;

-- ----------------------------------------------------------------------------
-- 1. USUARIO (RN01: e-mail único)
-- ----------------------------------------------------------------------------
CREATE TABLE usuario (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  nome VARCHAR(150) NOT NULL,
  email VARCHAR(255) NOT NULL,
  senha_hash VARCHAR(255) NOT NULL,
  perfil VARCHAR(20) NOT NULL DEFAULT 'USUARIO',
  data_cadastro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT uq_usuario_email UNIQUE (email),
  CONSTRAINT chk_usuario_perfil CHECK (perfil IN ('USUARIO', 'ADMIN'))
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 2. DIRETOR
-- ----------------------------------------------------------------------------
CREATE TABLE diretor (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  nome VARCHAR(150) NOT NULL
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 3. CLASSIFICACAO
-- ----------------------------------------------------------------------------
CREATE TABLE classificacao (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  descricao VARCHAR(50) NOT NULL,
  idade_minima TINYINT UNSIGNED NOT NULL,
  CONSTRAINT chk_classificacao_idade CHECK (idade_minima <= 21)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 4. PREMIACAO
-- ----------------------------------------------------------------------------
CREATE TABLE premiacao (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  nome VARCHAR(150) NOT NULL,
  CONSTRAINT uq_premiacao_nome UNIQUE (nome)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 5. GENERO (RN10: inativação lógica via coluna 'ativo')
-- ----------------------------------------------------------------------------
CREATE TABLE genero (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  nome VARCHAR(100) NOT NULL,
  ativo BOOLEAN NOT NULL DEFAULT TRUE,
  CONSTRAINT uq_genero_nome UNIQUE (nome)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 6. PROTAGONISTA
-- ----------------------------------------------------------------------------
CREATE TABLE protagonista (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  nome VARCHAR(150) NOT NULL
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 7. FILME
-- Relacionamentos: diretor (0,1 - anulável) | classificacao (1,1 - obrigatório)
-- RN10: inativação lógica via coluna 'ativo'
-- ----------------------------------------------------------------------------
CREATE TABLE filme (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  titulo VARCHAR(255) NOT NULL,
  ano SMALLINT UNSIGNED NULL,
  duracao_min SMALLINT UNSIGNED NULL,
  sinopse TEXT NULL,
  ativo BOOLEAN NOT NULL DEFAULT TRUE,
  diretor_id INT UNSIGNED NULL,
  classificacao_id INT UNSIGNED NOT NULL,
  CONSTRAINT chk_filme_ano CHECK (ano IS NULL OR ano >= 1888),
  CONSTRAINT chk_filme_duracao CHECK (duracao_min IS NULL OR duracao_min > 0),
  CONSTRAINT fk_filme_diretor
    FOREIGN KEY (diretor_id) REFERENCES diretor (id)
    ON UPDATE CASCADE
    ON DELETE SET NULL,
  CONSTRAINT fk_filme_classificacao
    FOREIGN KEY (classificacao_id) REFERENCES classificacao (id)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 8. FILME_GENERO (N:N)
-- ----------------------------------------------------------------------------
CREATE TABLE filme_genero (
  filme_id INT UNSIGNED NOT NULL,
  genero_id INT UNSIGNED NOT NULL,
  PRIMARY KEY (filme_id, genero_id),
  CONSTRAINT fk_fg_filme
    FOREIGN KEY (filme_id) REFERENCES filme (id)
    ON UPDATE CASCADE
    ON DELETE RESTRICT,
  CONSTRAINT fk_fg_genero
    FOREIGN KEY (genero_id) REFERENCES genero (id)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 9. FILME_PROTAGONISTA (N:N)
-- ----------------------------------------------------------------------------
CREATE TABLE filme_protagonista (
  filme_id INT UNSIGNED NOT NULL,
  protagonista_id INT UNSIGNED NOT NULL,
  PRIMARY KEY (filme_id, protagonista_id),
  CONSTRAINT fk_fp_filme
    FOREIGN KEY (filme_id) REFERENCES filme (id)
    ON UPDATE CASCADE
    ON DELETE RESTRICT,
  CONSTRAINT fk_fp_protagonista
    FOREIGN KEY (protagonista_id) REFERENCES protagonista (id)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 10. AVALIACAO
-- RN02: nota inteira de 1 a 5
-- RN03: 1 avaliação por usuário/filme; atualiza data_avaliacao ao editar
-- RN10: ON DELETE RESTRICT em filme impede excluir filme já avaliado
-- ----------------------------------------------------------------------------
CREATE TABLE avaliacao (
  usuario_id INT UNSIGNED NOT NULL,
  filme_id INT UNSIGNED NOT NULL,
  nota TINYINT UNSIGNED NOT NULL,
  data_avaliacao DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (usuario_id, filme_id),
  CONSTRAINT chk_avaliacao_nota CHECK (nota BETWEEN 1 AND 5),
  CONSTRAINT fk_avaliacao_usuario
    FOREIGN KEY (usuario_id) REFERENCES usuario (id)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CONSTRAINT fk_avaliacao_filme
    FOREIGN KEY (filme_id) REFERENCES filme (id)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 11. INDICACAO
-- FK composta garante que o protagonista indicado atuou no respectivo filme.
-- Coluna gerada protagonista_id_uq emula UNIQUE NULLS NOT DISTINCT do PostgreSQL.
-- ----------------------------------------------------------------------------
CREATE TABLE indicacao (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  filme_id INT UNSIGNED NOT NULL,
  premiacao_id INT UNSIGNED NOT NULL,
  protagonista_id INT UNSIGNED NULL,
  ano SMALLINT UNSIGNED NOT NULL,
  categoria VARCHAR(150) NOT NULL,
  venceu BOOLEAN NOT NULL DEFAULT FALSE,
  protagonista_id_uq INT UNSIGNED GENERATED ALWAYS AS (COALESCE(protagonista_id, 0)) STORED,
  CONSTRAINT chk_indicacao_ano CHECK (ano >= 1888),
  CONSTRAINT fk_indicacao_filme
    FOREIGN KEY (filme_id) REFERENCES filme (id)
    ON UPDATE RESTRICT
    ON DELETE RESTRICT,
  CONSTRAINT fk_indicacao_premiacao
    FOREIGN KEY (premiacao_id) REFERENCES premiacao (id)
    ON UPDATE RESTRICT
    ON DELETE RESTRICT,
  CONSTRAINT fk_indicacao_protagonista
    FOREIGN KEY (protagonista_id) REFERENCES protagonista (id)
    ON UPDATE RESTRICT
    ON DELETE RESTRICT,
  CONSTRAINT fk_indicacao_filme_protagonista
    FOREIGN KEY (filme_id, protagonista_id) REFERENCES filme_protagonista (filme_id, protagonista_id)
    ON UPDATE RESTRICT
    ON DELETE RESTRICT,
  CONSTRAINT uq_indicacao_unica
    UNIQUE (filme_id, premiacao_id, protagonista_id_uq, ano, categoria)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- [OPCIONAL - DOC SEÇÃO 6.4 / RN05] SEGUE (Recomendação Social)
-- Caso mantenha a funcionalidade de rede social descrita no documento inicial:
-- ----------------------------------------------------------------------------
CREATE TABLE segue (
  seguidor_id INT UNSIGNED NOT NULL,
  seguido_id INT UNSIGNED NOT NULL,
  data_inicio DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (seguidor_id, seguido_id),
  CONSTRAINT fk_segue_seguidor
    FOREIGN KEY (seguidor_id) REFERENCES usuario (id)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CONSTRAINT fk_segue_seguido
    FOREIGN KEY (seguido_id) REFERENCES usuario (id)
    ON UPDATE CASCADE
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- ÍNDICES B-TREE PARA DESEMPENHO (Requisito Não Funcional - Seção 7)
-- ============================================================================
CREATE INDEX idx_filme_titulo ON filme (titulo);
CREATE INDEX idx_filme_ativo_ano ON filme (ativo, ano);
CREATE INDEX idx_filme_diretor ON filme (diretor_id);
CREATE INDEX idx_filme_classificacao ON filme (classificacao_id);

CREATE INDEX idx_fg_genero_filme ON filme_genero (genero_id, filme_id);
CREATE INDEX idx_fp_protagonista_filme ON filme_protagonista (protagonista_id, filme_id);

CREATE INDEX idx_avaliacao_filme_nota ON avaliacao (filme_id, nota);
CREATE INDEX idx_avaliacao_usuario_nota ON avaliacao (usuario_id, nota);
CREATE INDEX idx_avaliacao_data ON avaliacao (data_avaliacao);

CREATE INDEX idx_indicacao_premiacao_ano ON indicacao (premiacao_id, ano);

-- ============================================================================
-- VIEWS DE RANKING E RELATÓRIOS (RN07 e RN09)
-- ============================================================================

CREATE OR REPLACE VIEW vw_ranking_geral AS
SELECT
  f.id AS filme_id,
  f.titulo,
  f.ano,
  d.nome AS diretor,
  c.descricao AS classificacao,
  COUNT(a.usuario_id) AS total_avaliacoes,
  ROUND(AVG(a.nota), 2) AS media_nota
FROM filme f
LEFT JOIN diretor d ON d.id = f.diretor_id
INNER JOIN classificacao c ON c.id = f.classificacao_id
INNER JOIN avaliacao a ON a.filme_id = f.id
WHERE f.ativo = TRUE
GROUP BY f.id, f.titulo, f.ano, d.nome, c.descricao
HAVING COUNT(a.usuario_id) >= 3
ORDER BY media_nota DESC, total_avaliacoes DESC;

CREATE OR REPLACE VIEW vw_filmes_sem_avaliacao AS
SELECT
  f.id AS filme_id,
  f.titulo,
  f.ano,
  d.nome AS diretor,
  c.descricao AS classificacao
FROM filme f
LEFT JOIN diretor d ON d.id = f.diretor_id
INNER JOIN classificacao c ON c.id = f.classificacao_id
LEFT JOIN avaliacao a ON a.filme_id = f.id
WHERE f.ativo = TRUE
  AND a.filme_id IS NULL;

CREATE OR REPLACE VIEW vw_pares_usuarios_semelhantes AS
SELECT
  a1.usuario_id AS usuario_a_id,
  a2.usuario_id AS usuario_b_id,
  COUNT(*) AS filmes_em_comum,
  ROUND(AVG(ABS(CAST(a1.nota AS SIGNED) - CAST(a2.nota AS SIGNED))), 2) AS diferenca_media_notas
FROM avaliacao a1
INNER JOIN avaliacao a2
  ON a1.filme_id = a2.filme_id
  AND a1.usuario_id < a2.usuario_id
GROUP BY a1.usuario_id, a2.usuario_id
HAVING COUNT(*) >= 3
ORDER BY diferenca_media_notas ASC, filmes_em_comum DESC;