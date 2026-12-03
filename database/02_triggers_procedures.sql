-- ============================================================================
-- SISTEMA DE RECOMENDAÇÃO DE FILMES - TRIGGERS E PROCEDURES (PL/pgSQL)
-- Equipe Netuno - Universidade de Pernambuco (UPE)
-- ============================================================================

SET client_encoding = 'UTF8';

-- ----------------------------------------------------------------------------
-- RN03: Atualiza automaticamente data_avaliacao quando a nota é alterada
-- (Substitui ON UPDATE CURRENT_TIMESTAMP do MySQL)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_atualiza_data_avaliacao()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
  NEW.data_avaliacao := CURRENT_TIMESTAMP;
  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_atualiza_data_avaliacao ON avaliacao;
CREATE TRIGGER trg_atualiza_data_avaliacao
BEFORE UPDATE ON avaliacao
FOR EACH ROW
EXECUTE FUNCTION fn_atualiza_data_avaliacao();

-- ----------------------------------------------------------------------------
-- RN10: Bloqueia exclusão física de FILME com avaliações, gêneros ou indicações
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_bloqueia_delete_filme()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
  IF EXISTS (SELECT 1 FROM avaliacao WHERE filme_id = OLD.id)
     OR EXISTS (SELECT 1 FROM filme_genero WHERE filme_id = OLD.id)
     OR EXISTS (SELECT 1 FROM filme_protagonista WHERE filme_id = OLD.id)
     OR EXISTS (SELECT 1 FROM indicacao WHERE filme_id = OLD.id) THEN
    RAISE EXCEPTION 'RN10: Filme possui vínculos ou avaliações e não pode ser excluído. Utilize ativo = FALSE.'
      USING ERRCODE = 'P0001';
  END IF;
  RETURN OLD;
END;
$$;

DROP TRIGGER IF EXISTS trg_bloqueia_delete_filme ON filme;
CREATE TRIGGER trg_bloqueia_delete_filme
BEFORE DELETE ON filme
FOR EACH ROW
EXECUTE FUNCTION fn_bloqueia_delete_filme();

-- ----------------------------------------------------------------------------
-- RN10: Bloqueia exclusão física de GENERO vinculado a algum filme
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_bloqueia_delete_genero()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
  IF EXISTS (SELECT 1 FROM filme_genero WHERE genero_id = OLD.id) THEN
    RAISE EXCEPTION 'RN10: Gênero possui filmes vinculados e não pode ser excluído. Utilize ativo = FALSE.'
      USING ERRCODE = 'P0001';
  END IF;
  RETURN OLD;
END;
$$;

DROP TRIGGER IF EXISTS trg_bloqueia_delete_genero ON genero;
CREATE TRIGGER trg_bloqueia_delete_genero
BEFORE DELETE ON genero
FOR EACH ROW
EXECUTE FUNCTION fn_bloqueia_delete_genero();

-- ----------------------------------------------------------------------------
-- RN04 + Seção 7 (Integridade Transacional):
-- Cadastra filme e vincula obrigatoriamente ao menos um gênero na mesma transação
-- ----------------------------------------------------------------------------
CREATE OR REPLACE PROCEDURE sp_cadastrar_filme_com_genero (
  IN p_titulo VARCHAR(255),
  IN p_ano INTEGER,
  IN p_duracao_min INTEGER,
  IN p_sinopse TEXT,
  IN p_diretor_id INTEGER,
  IN p_classificacao_id INTEGER,
  IN p_genero_id INTEGER,
  OUT p_novo_filme_id INTEGER
)
LANGUAGE plpgsql
AS $$
BEGIN
  IF p_titulo IS NULL OR TRIM(p_titulo) = '' THEN
    RAISE EXCEPTION 'O título do filme é obrigatório.'
      USING ERRCODE = 'P0001';
  END IF;

  IF p_genero_id IS NULL THEN
    RAISE EXCEPTION 'RN04: Todo filme deve pertencer a pelo menos um gênero ativo.'
      USING ERRCODE = 'P0001';
  END IF;

  INSERT INTO filme (titulo, ano, duracao_min, sinopse, ativo, diretor_id, classificacao_id)
  VALUES (TRIM(p_titulo), p_ano, p_duracao_min, p_sinopse, TRUE, p_diretor_id, p_classificacao_id)
  RETURNING id INTO p_novo_filme_id;

  INSERT INTO filme_genero (filme_id, genero_id)
  VALUES (p_novo_filme_id, p_genero_id);
END;
$$;

-- ----------------------------------------------------------------------------
-- RN05: Impede que um usuário siga a si mesmo
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_valida_segue_insert()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
  IF NEW.seguidor_id = NEW.seguido_id THEN
    RAISE EXCEPTION 'RN05: Um usuário não pode seguir a si mesmo.'
      USING ERRCODE = 'P0001';
  END IF;
  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_valida_segue_insert ON segue;
CREATE TRIGGER trg_valida_segue_insert
BEFORE INSERT ON segue
FOR EACH ROW
EXECUTE FUNCTION fn_valida_segue_insert();
