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
    LEFT JOIN diretor d ON d.id_dir = f.id_dir
    INNER JOIN classificacao c ON c.id_class = f.id_class
    LEFT JOIN filme_genero fg ON fg.id_filme = f.id
    LEFT JOIN genero g ON g.id_gen = fg.id_gen
    WHERE f.ativo = TRUE
    GROUP BY f.id, f.titulo, f.ano, f.duracao_min, d.nome, c.descricao
    ORDER BY f.titulo;
    """
    return run_query(sql)


def salvar_avaliacao(usuario_id: int, filme_id: int, nota: int, comentario: str | None = None) -> None:
    sql = """
    INSERT INTO avaliacao (id_usuario, id_filme, nota, comentario)
    VALUES (%s, %s, %s, %s)
    ON CONFLICT (id_usuario, id_filme)
    DO UPDATE SET nota = EXCLUDED.nota, comentario = EXCLUDED.comentario;
    """
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, (usuario_id, filme_id, nota, comentario))
        conn.commit()


def listar_avaliacoes_usuario(usuario_id: int) -> pd.DataFrame:
    sql = """
    SELECT
      f.titulo AS "Filme",
      a.nota AS "Nota",
      COALESCE(a.comentario, '—') AS "Comentário",
      a.data_avaliacao AS "Última Atualização"
    FROM avaliacao a
    INNER JOIN filme f ON f.id = a.id_filme
    WHERE a.id_usuario = %s
    ORDER BY a.data_avaliacao DESC;
    """
    return run_query(sql, (usuario_id,))


def recomendar_colaborativa(usuario_id: int) -> pd.DataFrame:
    sql = """
    WITH usuarios_semelhantes AS (
      SELECT
        a2.id_usuario AS semelhante_id,
        COUNT(*) AS em_comum
      FROM avaliacao a1
      INNER JOIN avaliacao a2
        ON a1.id_filme = a2.id_filme
        AND a1.id_usuario <> a2.id_usuario
      WHERE a1.id_usuario = %s
      GROUP BY a2.id_usuario
      HAVING COUNT(*) >= 3
    )
    SELECT
      f.titulo AS "Filme",
      f.ano AS "Ano",
      COUNT(DISTINCT a.id_usuario) AS "Usuários Semelhantes",
      ROUND(AVG(a.nota)::numeric, 2) AS "Média entre Semelhantes"
    FROM usuarios_semelhantes us
    INNER JOIN avaliacao a
      ON a.id_usuario = us.semelhante_id
      AND a.nota >= 4
    INNER JOIN filme f
      ON f.id = a.id_filme
      AND f.ativo = TRUE
    LEFT JOIN avaliacao ja_avaliou
      ON ja_avaliou.id_filme = f.id
      AND ja_avaliou.id_usuario = %s
    WHERE ja_avaliou.id_filme IS NULL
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
    INNER JOIN filme_genero fg ON fg.id_filme = f.id
    INNER JOIN genero g ON g.id_gen = fg.id_gen AND g.ativo = TRUE
    WHERE f.ativo = TRUE
      AND fg.id_gen IN (
        SELECT DISTINCT fg2.id_gen
        FROM avaliacao a
        INNER JOIN filme_genero fg2 ON fg2.id_filme = a.id_filme
        WHERE a.id_usuario = %s AND a.nota >= 4
      )
      AND f.id NOT IN (
        SELECT id_filme FROM avaliacao WHERE id_usuario = %s
      )
    GROUP BY f.id, f.titulo, f.ano
    ORDER BY f.ano DESC;
    """
    return run_query(sql, (usuario_id, usuario_id))


def listar_diretores() -> pd.DataFrame:
    return run_query("SELECT id_dir AS id, nome FROM diretor ORDER BY nome;")


def listar_classificacoes() -> pd.DataFrame:
    return run_query("SELECT id_class AS id, descricao, idade_minima FROM classificacao ORDER BY idade_minima;")


def listar_todos_generos() -> pd.DataFrame:
    return run_query("SELECT id_gen AS id, nome, ativo FROM genero ORDER BY nome;")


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
    LEFT JOIN diretor d ON d.id_dir = f.id_dir
    INNER JOIN classificacao c ON c.id_class = f.id_class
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
                sql_extra = "INSERT INTO filme_genero (id_filme, id_gen) VALUES (%s, %s);"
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
            cursor.execute("UPDATE genero SET ativo = %s WHERE id_gen = %s;", (ativo, genero_id))
        conn.commit()


def excluir_genero_fisico(genero_id: int) -> None:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM genero WHERE id_gen = %s;", (genero_id,))
        conn.commit()


def listar_todas_avaliacoes_admin() -> pd.DataFrame:
    sql = """
    SELECT
      a.id_usuario AS usuario_id,
      a.id_filme AS filme_id,
      u.nome AS "Usuário",
      f.titulo AS "Filme",
      a.nota AS "Nota",
      COALESCE(a.comentario, '—') AS "Comentário",
      a.data_avaliacao AS "Data"
    FROM avaliacao a
    INNER JOIN usuario u ON u.id = a.id_usuario
    INNER JOIN filme f ON f.id = a.id_filme
    ORDER BY a.data_avaliacao DESC;
    """
    return run_query(sql)


def remover_avaliacao_admin(usuario_id: int, filme_id: int) -> None:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "DELETE FROM avaliacao WHERE id_usuario = %s AND id_filme = %s;",
                (usuario_id, filme_id),
            )
        conn.commit()
