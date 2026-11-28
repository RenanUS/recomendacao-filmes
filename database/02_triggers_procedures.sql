SET NAMES utf8mb4;

USE sistema_recomendacao_filmes;

DELIMITER $$

-- ----------------------------------------------------------------------------
-- RN10: Bloqueia exclusão física de FILME com avaliações, gêneros ou indicações
-- ----------------------------------------------------------------------------
CREATE TRIGGER trg_bloqueia_delete_filme
BEFORE DELETE ON filme
FOR EACH ROW
BEGIN
  IF EXISTS (SELECT 1 FROM avaliacao WHERE filme_id = OLD.id)
     OR EXISTS (SELECT 1 FROM filme_genero WHERE filme_id = OLD.id)
     OR EXISTS (SELECT 1 FROM filme_protagonista WHERE filme_id = OLD.id)
     OR EXISTS (SELECT 1 FROM indicacao WHERE filme_id = OLD.id) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'RN10: Filme possui vínculos ou avaliações e não pode ser excluído. Utilize ativo = FALSE.';
  END IF;
END$$

-- ----------------------------------------------------------------------------
-- RN10: Bloqueia exclusão física de GENERO vinculado a algum filme
-- ----------------------------------------------------------------------------
CREATE TRIGGER trg_bloqueia_delete_genero
BEFORE DELETE ON genero
FOR EACH ROW
BEGIN
  IF EXISTS (SELECT 1 FROM filme_genero WHERE genero_id = OLD.id) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'RN10: Gênero possui filmes vinculados e não pode ser excluído. Utilize ativo = FALSE.';
  END IF;
END$$

-- ----------------------------------------------------------------------------
-- RN04 + Seção 7 (Integridade Transacional):
-- Cadastra filme e vincula obrigatoriamente ao menos um gênero na mesma transação
-- ----------------------------------------------------------------------------
CREATE PROCEDURE sp_cadastrar_filme_com_genero (
  IN p_titulo VARCHAR(255),
  IN p_ano SMALLINT UNSIGNED,
  IN p_duracao_min SMALLINT UNSIGNED,
  IN p_sinopse TEXT,
  IN p_diretor_id INT UNSIGNED,
  IN p_classificacao_id INT UNSIGNED,
  IN p_genero_id INT UNSIGNED,
  OUT p_novo_filme_id INT UNSIGNED
)
BEGIN
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;

  IF p_genero_id IS NULL THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'RN04: Todo filme deve pertencer a pelo menos um gênero ativo.';
  END IF;

  START TRANSACTION;

  INSERT INTO filme (titulo, ano, duracao_min, sinopse, ativo, diretor_id, classificacao_id)
  VALUES (p_titulo, p_ano, p_duracao_min, p_sinopse, TRUE, p_diretor_id, p_classificacao_id);

  SET p_novo_filme_id = LAST_INSERT_ID();

  INSERT INTO filme_genero (filme_id, genero_id)
  VALUES (p_novo_filme_id, p_genero_id);

  COMMIT;
END$$

-- ----------------------------------------------------------------------------
-- RN05: Impede que um usuário siga a si mesmo
-- ----------------------------------------------------------------------------
CREATE TRIGGER trg_valida_segue_insert
BEFORE INSERT ON segue
FOR EACH ROW
BEGIN
  IF NEW.seguidor_id = NEW.seguido_id THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'RN05: Um usuário não pode seguir a si mesmo.';
  END IF;
END$$

DELIMITER ;