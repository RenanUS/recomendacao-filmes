import os
import psycopg
from psycopg.rows import dict_row
import pandas as pd

DatabaseError = psycopg.Error


def get_connection():
    return psycopg.connect(
        host=os.getenv("PGHOST", "127.0.0.1"),
        port=int(os.getenv("PGPORT", "5432")),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD", os.getenv("POSTGRES_PASSWORD", "")),
        dbname=os.getenv("PGDATABASE", "sistema_recomendacao_filmes"),
        client_encoding="utf8",
    )


def run_query(sql: str, params: tuple = ()) -> pd.DataFrame:
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            return pd.DataFrame(rows)


def listar_usuarios() -> pd.DataFrame:
    return run_query("SELECT id, nome, email, perfil FROM usuario ORDER BY id;")


def listar_catalogo() -> pd.DataFrame:
    sql = """
    SELECT
      f.id,
      f.titulo AS "Título",
      f.ano AS "Ano",
      f.duracao_min AS "Duração (min)",
      COALESCE(d.nome, 'Não informado') AS "Diretor",
      c.descricao AS "Classificação",
      STRING_AGG(g.nome, ', ' ORDER BY g.nome) AS "Gêneros"
    FROM filme f
    LEFT JOIN diretor d ON d.id = f.diretor_id
    INNER JOIN classificacao c ON c.id = f.classificacao_id
    LEFT JOIN filme_genero fg ON fg.filme_id = f.id
    LEFT JOIN genero g ON g.id = fg.genero_id
    WHERE f.ativo = TRUE
    GROUP BY f.id, f.titulo, f.ano, f.duracao_min, d.nome, c.descricao
    ORDER BY f.titulo;
    """
    return run_query(sql)


def salvar_avaliacao(usuario_id: int, filme_id: int, nota: int) -> None:
    sql = """
    INSERT INTO avaliacao (usuario_id, filme_id, nota)
    VALUES (%s, %s, %s)
    ON CONFLICT (usuario_id, filme_id)
    DO UPDATE SET nota = EXCLUDED.nota;
    """
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, (usuario_id, filme_id, nota))
        conn.commit()


def listar_avaliacoes_usuario(usuario_id: int) -> pd.DataFrame:
    sql = """
    SELECT
      f.titulo AS "Filme",
      a.nota AS "Nota",
      a.data_avaliacao AS "Última Atualização"
    FROM avaliacao a
    INNER JOIN filme f ON f.id = a.filme_id
    WHERE a.usuario_id = %s
    ORDER BY a.data_avaliacao DESC;
    """
    return run_query(sql, (usuario_id,))


def recomendar_colaborativa(usuario_id: int) -> pd.DataFrame:
    sql = """
    WITH usuarios_semelhantes AS (
      SELECT
        a2.usuario_id AS semelhante_id,
        COUNT(*) AS em_comum
      FROM avaliacao a1
      INNER JOIN avaliacao a2
        ON a1.filme_id = a2.filme_id
        AND a1.usuario_id <> a2.usuario_id
      WHERE a1.usuario_id = %s
      GROUP BY a2.usuario_id
      HAVING COUNT(*) >= 3
    )
    SELECT
      f.titulo AS "Filme",
      f.ano AS "Ano",
      COUNT(DISTINCT a.usuario_id) AS "Usuários Semelhantes",
      ROUND(AVG(a.nota)::numeric, 2) AS "Média entre Semelhantes"
    FROM usuarios_semelhantes us
    INNER JOIN avaliacao a
      ON a.usuario_id = us.semelhante_id
      AND a.nota >= 4
    INNER JOIN filme f
      ON f.id = a.filme_id
      AND f.ativo = TRUE
    LEFT JOIN avaliacao ja_avaliou
      ON ja_avaliou.filme_id = f.id
      AND ja_avaliou.usuario_id = %s
    WHERE ja_avaliou.filme_id IS NULL
    GROUP BY f.id, f.titulo, f.ano
    ORDER BY "Usuários Semelhantes" DESC, "Média entre Semelhantes" DESC;
    """
    return run_query(sql, (usuario_id, usuario_id))


def recomendar_conteudo(usuario_id: int) -> pd.DataFrame:
    sql = """
    SELECT
      f.titulo AS "Filme",
      f.ano AS "Ano",
      STRING_AGG(DISTINCT g.nome, ', ' ORDER BY g.nome) AS "Gêneros Favoritos"
    FROM filme f
    INNER JOIN filme_genero fg ON fg.filme_id = f.id
    INNER JOIN genero g ON g.id = fg.genero_id AND g.ativo = TRUE
    WHERE f.ativo = TRUE
      AND fg.genero_id IN (
        SELECT DISTINCT fg2.genero_id
        FROM avaliacao a
        INNER JOIN filme_genero fg2 ON fg2.filme_id = a.filme_id
        WHERE a.usuario_id = %s AND a.nota >= 4
      )
      AND f.id NOT IN (
        SELECT filme_id FROM avaliacao WHERE usuario_id = %s
      )
    GROUP BY f.id, f.titulo, f.ano
    ORDER BY f.ano DESC;
    """
    return run_query(sql, (usuario_id, usuario_id))


def recomendar_social(usuario_id: int) -> pd.DataFrame:
    sql = """
    SELECT
      f.titulo AS "Filme",
      f.ano AS "Ano",
      COUNT(DISTINCT a.usuario_id) AS "Seguidos que Recomendaram",
      ROUND(AVG(a.nota)::numeric, 2) AS "Média dos Seguidos"
    FROM segue s
    INNER JOIN avaliacao a ON a.usuario_id = s.seguido_id AND a.nota >= 4
    INNER JOIN filme f ON f.id = a.filme_id AND f.ativo = TRUE
    WHERE s.seguidor_id = %s
      AND f.id NOT IN (
        SELECT filme_id FROM avaliacao WHERE usuario_id = %s
      )
    GROUP BY f.id, f.titulo, f.ano
    ORDER BY "Seguidos que Recomendaram" DESC, "Média dos Seguidos" DESC;
    """
    return run_query(sql, (usuario_id, usuario_id))


def listar_diretores() -> pd.DataFrame:
    return run_query("SELECT id, nome FROM diretor ORDER BY nome;")


def listar_classificacoes() -> pd.DataFrame:
    return run_query("SELECT id, descricao, idade_minima FROM classificacao ORDER BY idade_minima;")


def listar_todos_generos() -> pd.DataFrame:
    return run_query("SELECT id, nome, ativo FROM genero ORDER BY nome;")


def listar_todos_filmes_admin() -> pd.DataFrame:
    sql = """
    SELECT
      f.id,
      f.titulo AS "Título",
      f.ano AS "Ano",
      COALESCE(d.nome, 'Não informado') AS "Diretor",
      c.descricao AS "Classificação",
      CASE WHEN f.ativo THEN 'Ativo' ELSE 'Inativo' END AS "Status",
      f.ativo
    FROM filme f
    LEFT JOIN diretor d ON d.id = f.diretor_id
    INNER JOIN classificacao c ON c.id = f.classificacao_id
    ORDER BY f.id DESC;
    """
    return run_query(sql)


def cadastrar_filme_sp(
    titulo: str,
    ano: int | None,
    duracao_min: int | None,
    sinopse: str | None,
    diretor_id: int | None,
    classificacao_id: int,
    generos_ids: list[int],
) -> int:
    if not titulo.strip():
        raise ValueError("O título do filme é obrigatório.")
    if not generos_ids:
        raise ValueError("RN04: Selecione pelo menos um gênero para o filme.")

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "CALL sp_cadastrar_filme_com_genero(%s, %s, %s, %s, %s, %s, %s, NULL);",
                (
                    titulo.strip(),
                    ano,
                    duracao_min,
                    sinopse.strip() if sinopse else None,
                    diretor_id,
                    classificacao_id,
                    generos_ids[0],
                ),
            )
            row = cursor.fetchone()
            novo_filme_id = int(row[0])

            # Vincula gêneros adicionais, se mais de um foi selecionado
            if len(generos_ids) > 1:
                sql_extra = "INSERT INTO filme_genero (filme_id, genero_id) VALUES (%s, %s);"
                for gid in generos_ids[1:]:
                    cursor.execute(sql_extra, (novo_filme_id, gid))

        conn.commit()
        return novo_filme_id


def alterar_status_filme(filme_id: int, ativo: bool) -> None:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("UPDATE filme SET ativo = %s WHERE id = %s;", (ativo, filme_id))
        conn.commit()


def excluir_filme_fisico(filme_id: int) -> None:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM filme WHERE id = %s;", (filme_id,))
        conn.commit()


def alterar_status_genero(genero_id: int, ativo: bool) -> None:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("UPDATE genero SET ativo = %s WHERE id = %s;", (ativo, genero_id))
        conn.commit()


def excluir_genero_fisico(genero_id: int) -> None:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM genero WHERE id = %s;", (genero_id,))
        conn.commit()


def listar_todas_avaliacoes_admin() -> pd.DataFrame:
    sql = """
    SELECT
      a.usuario_id,
      a.filme_id,
      u.nome AS "Usuário",
      f.titulo AS "Filme",
      a.nota AS "Nota",
      a.data_avaliacao AS "Data"
    FROM avaliacao a
    INNER JOIN usuario u ON u.id = a.usuario_id
    INNER JOIN filme f ON f.id = a.filme_id
    ORDER BY a.data_avaliacao DESC;
    """
    return run_query(sql)


def remover_avaliacao_admin(usuario_id: int, filme_id: int) -> None:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "DELETE FROM avaliacao WHERE usuario_id = %s AND filme_id = %s;",
                (usuario_id, filme_id),
            )
        conn.commit()
