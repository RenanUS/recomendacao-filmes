import random
from datetime import datetime, timedelta
import db


def carregar_mapa_nome(cursor, tabela: str) -> dict[str, int]:
    cursor.execute(f"SELECT id, nome FROM {tabela};")
    return {row[1]: row[0] for row in cursor.fetchall()}


def inserir_nomes_unicos(
    cursor,
    tabela: str,
    nomes: list[str],
    extra_cols: str = "",
    extra_vals: str = "",
) -> dict[str, int]:
    existentes = carregar_mapa_nome(cursor, tabela)
    for nome in nomes:
        if nome not in existentes:
            if extra_cols:
                cursor.execute(
                    f"INSERT INTO {tabela} (nome, {extra_cols}) VALUES (%s, {extra_vals}) RETURNING id;",
                    (nome,),
                )
            else:
                cursor.execute(
                    f"INSERT INTO {tabela} (nome) VALUES (%s) RETURNING id;",
                    (nome,),
                )
            existentes[nome] = cursor.fetchone()[0]
    return existentes


def garantir_classificacoes(cursor) -> None:
    classificacoes_base = [
        (1, "Livre", 0),
        (2, "10 anos", 10),
        (3, "12 anos", 12),
        (4, "14 anos", 14),
        (5, "16 anos", 16),
        (6, "18 anos", 18),
    ]
    cursor.executemany(
        """
        INSERT INTO classificacao (id, descricao, idade_minima)
        VALUES (%s, %s, %s)
        ON CONFLICT (id) DO NOTHING;
        """,
        classificacoes_base,
    )
    cursor.execute(
        "SELECT setval(pg_get_serial_sequence('classificacao', 'id'), COALESCE((SELECT MAX(id) FROM classificacao), 1));"
    )


def popular_banco():
    random.seed(42)
    conn = db.get_connection()
    cursor = conn.cursor()

    try:
        # 0. Garante classificações indicativas base caso 03_carga_dados.sql não tenha sido executado antes
        garantir_classificacoes(cursor)

        # 1. Diretores, Premiações, Gêneros e Protagonistas
        diretores_lista = [
            "Christopher Nolan", "Denis Villeneuve", "Bong Joon-ho", "Greta Gerwig",
            "Fernando Meirelles", "Hayao Miyazaki", "Martin Scorsese", "Quentin Tarantino",
            "Steven Spielberg", "David Fincher", "Alfonso Cuarón", "Guillermo del Toro",
            "Stanley Kubrick", "Francis Ford Coppola", "Ridley Scott", "James Cameron",
            "Peter Jackson", "Damien Chazelle", "Jordan Peele", "Wes Anderson",
            "Kleber Mendonça Filho", "Walter Salles", "Park Chan-wook", "Akira Kurosawa",
            "Céline Sciamma", "Yorgos Lanthimos", "Makoto Shinkai", "George Miller",
        ]
        diretores_map = inserir_nomes_unicos(cursor, "diretor", diretores_lista)

        premiacoes_lista = [
            "Oscar", "Globo de Ouro", "Festival de Cannes", "BAFTA",
            "Festival de Veneza", "Critics Choice Awards", "SAG Awards",
        ]
        premiacoes_map = inserir_nomes_unicos(cursor, "premiacao", premiacoes_lista)

        generos_lista = [
            "Ficção Científica", "Drama", "Suspense", "Ação", "Animação",
            "Comédia", "Crime", "Aventura", "Fantasia", "Terror",
            "Romance", "Guerra", "Mistério", "Biografia", "Musical",
        ]
        generos_map = inserir_nomes_unicos(cursor, "genero", generos_lista, "ativo", "TRUE")

        protagonistas_lista = [
            "Cillian Murphy", "Timothée Chalamet", "Song Kang-ho", "Margot Robbie",
            "Alexandre Rodrigues", "Matthew McConaughey", "Leonardo DiCaprio",
            "Robert De Niro", "Al Pacino", "Brad Pitt", "Morgan Freeman",
            "Christian Bale", "Heath Ledger", "Joaquin Phoenix", "Emma Stone",
            "Ryan Gosling", "Natalie Portman", "Scarlett Johansson", "Tom Hanks",
            "Keanu Reeves", "Fernanda Montenegro", "Wagner Moura", "Seu Jorge",
            "Tilda Swinton", "Willem Dafoe", "Zendaya", "Rebecca Ferguson",
            "Mads Mikkelsen", "Tony Leung", "Choi Min-sik", "Daniel Kaluuya",
        ]
        protagonistas_map = inserir_nomes_unicos(cursor, "protagonista", protagonistas_lista)

        # 2. Catálogo ampliado de filmes reais
        filmes_catalogo = [
            ("O Poderoso Chefão", 1972, 175, "Francis Ford Coppola", 5, ["Drama", "Crime"], ["Al Pacino"]),
            ("O Poderoso Chefão II", 1974, 202, "Francis Ford Coppola", 5, ["Drama", "Crime"], ["Al Pacino", "Robert De Niro"]),
            ("Batman: O Cavaleiro das Trevas", 2008, 152, "Christopher Nolan", 4, ["Ação", "Crime", "Drama"], ["Christian Bale", "Heath Ledger"]),
            ("Pulp Fiction: Tempo de Violência", 1994, 154, "Quentin Tarantino", 6, ["Crime", "Drama"], []),
            ("Clube da Luta", 1999, 139, "David Fincher", 6, ["Drama", "Suspense"], ["Brad Pitt"]),
            ("Forrest Gump: O Contador de Histórias", 1994, 142, "Steven Spielberg", 3, ["Drama", "Romance"], ["Tom Hanks"]),
            ("Matrix", 1999, 136, "Ridley Scott", 4, ["Ficção Científica", "Ação"], ["Keanu Reeves"]),
            ("Os Bons Companheiros", 1990, 146, "Martin Scorsese", 5, ["Crime", "Drama", "Biografia"], ["Robert De Niro"]),
            ("Seven: Os Sete Crimes Capitais", 1995, 127, "David Fincher", 5, ["Crime", "Mistério", "Suspense"], ["Brad Pitt", "Morgan Freeman"]),
            ("O Silêncio dos Inocentes", 1991, 118, "David Fincher", 5, ["Crime", "Suspense", "Terror"], []),
            ("O Resgate do Soldado Ryan", 1998, 169, "Steven Spielberg", 5, ["Guerra", "Drama", "Ação"], ["Tom Hanks"]),
            ("A Lista de Schindler", 1993, 195, "Steven Spielberg", 4, ["Biografia", "Drama", "Guerra"], []),
            ("O Senhor dos Anéis: A Sociedade do Anel", 2001, 178, "Peter Jackson", 3, ["Aventura", "Fantasia", "Ação"], []),
            ("O Senhor dos Anéis: O Retorno do Rei", 2003, 201, "Peter Jackson", 3, ["Aventura", "Fantasia", "Ação"], []),
            ("Gladiador", 2000, 155, "Ridley Scott", 4, ["Ação", "Aventura", "Drama"], ["Joaquin Phoenix"]),
            ("Blade Runner 2049", 2017, 164, "Denis Villeneuve", 4, ["Ficção Científica", "Mistério", "Drama"], ["Ryan Gosling"]),
            ("A Chegada", 2016, 116, "Denis Villeneuve", 3, ["Ficção Científica", "Drama", "Mistério"], []),
            ("Sicario: Terra de Ninguém", 2015, 121, "Denis Villeneuve", 5, ["Ação", "Crime", "Suspense"], []),
            ("Duna", 2021, 155, "Denis Villeneuve", 4, ["Ficção Científica", "Aventura"], ["Timothée Chalamet", "Zendaya", "Rebecca Ferguson"]),
            ("Whiplash: Em Busca da Perfeição", 2014, 107, "Damien Chazelle", 4, ["Drama", "Musical"], []),
            ("La La Land: Cantando Estações", 2016, 128, "Damien Chazelle", 3, ["Drama", "Musical", "Romance"], ["Emma Stone", "Ryan Gosling"]),
            ("Coringa", 2019, 122, "Martin Scorsese", 5, ["Crime", "Drama", "Suspense"], ["Joaquin Phoenix", "Robert De Niro"]),
            ("Taxi Driver", 1976, 114, "Martin Scorsese", 5, ["Crime", "Drama"], ["Robert De Niro"]),
            ("O Lobo de Wall Street", 2013, 180, "Martin Scorsese", 6, ["Biografia", "Comédia", "Crime"], ["Leonardo DiCaprio", "Margot Robbie"]),
            ("Os Infiltrados", 2006, 151, "Martin Scorsese", 5, ["Crime", "Drama", "Suspense"], ["Leonardo DiCaprio"]),
            ("Bastardos Inglórios", 2009, 153, "Quentin Tarantino", 5, ["Aventura", "Drama", "Guerra"], ["Brad Pitt"]),
            ("Django Livre", 2012, 165, "Quentin Tarantino", 5, ["Drama", "Ação"], ["Leonardo DiCaprio"]),
            ("Era Uma Vez em... Hollywood", 2019, 161, "Quentin Tarantino", 5, ["Comédia", "Drama"], ["Leonardo DiCaprio", "Brad Pitt", "Margot Robbie"]),
            ("Amnésia", 2000, 113, "Christopher Nolan", 4, ["Mistério", "Suspense"], []),
            ("O Grande Truque", 2006, 130, "Christopher Nolan", 3, ["Drama", "Mistério", "Ficção Científica"], ["Christian Bale", "Scarlett Johansson"]),
            ("Dunkirk", 2017, 106, "Christopher Nolan", 4, ["Ação", "Drama", "Guerra"], ["Cillian Murphy"]),
            ("Oldboy", 2003, 120, "Park Chan-wook", 6, ["Ação", "Drama", "Mistério"], ["Choi Min-sik"]),
            ("Memórias de um Assassino", 2003, 132, "Bong Joon-ho", 5, ["Crime", "Drama", "Mistério"], ["Song Kang-ho"]),
            ("O Hospedeiro", 2006, 120, "Bong Joon-ho", 4, ["Terror", "Drama", "Ficção Científica"], ["Song Kang-ho"]),
            ("Expresso do Amanhã", 2013, 126, "Bong Joon-ho", 5, ["Ação", "Drama", "Ficção Científica"], ["Song Kang-ho", "Tilda Swinton"]),
            ("Central do Brasil", 1998, 110, "Walter Salles", 3, ["Drama"], ["Fernanda Montenegro"]),
            ("Ainda Estou Aqui", 2024, 137, "Walter Salles", 4, ["Drama", "Biografia"], ["Fernanda Montenegro"]),
            ("Tropa de Elite", 2007, 115, "Fernando Meirelles", 5, ["Ação", "Crime", "Drama"], ["Wagner Moura"]),
            ("Tropa de Elite 2", 2010, 115, "Fernando Meirelles", 5, ["Ação", "Crime", "Drama"], ["Wagner Moura", "Seu Jorge"]),
            ("Bacurau", 2019, 131, "Kleber Mendonça Filho", 5, ["Mistério", "Suspense", "Ficção Científica"], []),
            ("O Som ao Redor", 2012, 131, "Kleber Mendonça Filho", 4, ["Drama", "Suspense"], []),
            ("Aquarius", 2016, 146, "Kleber Mendonça Filho", 5, ["Drama"], []),
            ("Princesa Mononoke", 1997, 134, "Hayao Miyazaki", 3, ["Animação", "Aventura", "Fantasia"], []),
            ("Meu Amigo Totoro", 1988, 86, "Hayao Miyazaki", 1, ["Animação", "Fantasia"], []),
            ("O Castelo Animado", 2004, 119, "Hayao Miyazaki", 1, ["Animação", "Aventura", "Fantasia"], []),
            ("O Menino e a Garça", 2023, 124, "Hayao Miyazaki", 3, ["Animação", "Aventura", "Drama"], []),
            ("Your Name", 2016, 106, "Makoto Shinkai", 3, ["Animação", "Drama", "Fantasia"], []),
            ("Suzume", 2022, 122, "Makoto Shinkai", 3, ["Animação", "Aventura", "Fantasia"], []),
            ("Corra!", 2017, 104, "Jordan Peele", 4, ["Terror", "Mistério", "Suspense"], ["Daniel Kaluuya"]),
            ("Nós", 2019, 116, "Jordan Peele", 5, ["Terror", "Mistério", "Suspense"], []),
            ("Não! Não Olhe!", 2022, 130, "Jordan Peele", 4, ["Terror", "Mistério", "Ficção Científica"], ["Daniel Kaluuya"]),
            ("O Grande Hotel Budapeste", 2014, 99, "Wes Anderson", 4, ["Aventura", "Comédia", "Crime"], ["Tilda Swinton", "Willem Dafoe"]),
            ("O Labirinto do Fauno", 2006, 118, "Guillermo del Toro", 5, ["Drama", "Fantasia", "Guerra"], []),
            ("A Forma da Água", 2017, 123, "Guillermo del Toro", 5, ["Drama", "Fantasia", "Romance"], []),
            ("Roma", 2018, 135, "Alfonso Cuarón", 4, ["Drama"], []),
            ("Gravidade", 2013, 91, "Alfonso Cuarón", 3, ["Drama", "Ficção Científica", "Suspense"], []),
            ("Filhos da Esperança", 2006, 109, "Alfonso Cuarón", 5, ["Ação", "Drama", "Ficção Científica"], []),
            ("2001: Uma Odisseia no Espaço", 1968, 149, "Stanley Kubrick", 1, ["Aventura", "Ficção Científica"], []),
            ("O Iluminado", 1980, 146, "Stanley Kubrick", 5, ["Drama", "Terror"], []),
            ("Laranja Mecânica", 1971, 136, "Stanley Kubrick", 6, ["Crime", "Ficção Científica"], []),
            ("Mad Max: Estrada da Fúria", 2015, 120, "George Miller", 5, ["Ação", "Aventura", "Ficção Científica"], []),
            ("Furiosa: Uma Saga Mad Max", 2024, 148, "George Miller", 5, ["Ação", "Aventura", "Ficção Científica"], []),
            ("Pobres Criaturas", 2023, 141, "Yorgos Lanthimos", 6, ["Comédia", "Drama", "Romance"], ["Emma Stone", "Willem Dafoe"]),
            ("A Favorita", 2018, 119, "Yorgos Lanthimos", 5, ["Biografia", "Comédia", "Drama"], ["Emma Stone"]),
            ("Retrato de uma Jovem em Chamas", 2019, 122, "Céline Sciamma", 4, ["Drama", "Romance"], []),
            ("Adoráveis Mulheres", 2019, 135, "Greta Gerwig", 1, ["Drama", "Romance"], ["Timothée Chalamet", "Emma Stone"]),
            ("Lady Bird: A Hora de Voar", 2017, 94, "Greta Gerwig", 4, ["Comédia", "Drama"], ["Timothée Chalamet"]),
            ("Alien, o Oitavo Passageiro", 1979, 117, "Ridley Scott", 4, ["Terror", "Ficção Científica"], []),
            ("Blade Runner: O Caçador de Androides", 1982, 117, "Ridley Scott", 4, ["Ação", "Drama", "Ficção Científica"], []),
            ("O Exterminador do Futuro 2", 1991, 137, "James Cameron", 4, ["Ação", "Ficção Científica"], []),
            ("Titanic", 1997, 194, "James Cameron", 3, ["Drama", "Romance"], ["Leonardo DiCaprio"]),
            ("Avatar", 2009, 162, "James Cameron", 3, ["Ação", "Aventura", "Fantasia"], []),
            ("Cisne Negro", 2010, 108, "David Fincher", 5, ["Drama", "Suspense"], ["Natalie Portman"]),
            ("A Rede Social", 2010, 120, "David Fincher", 3, ["Biografia", "Drama"], []),
            ("Garota Exemplar", 2014, 149, "David Fincher", 5, ["Drama", "Mistério", "Suspense"], []),
            ("Zodíaco", 2007, 157, "David Fincher", 4, ["Crime", "Drama", "Mistério"], []),
            ("Prenda-Me se For Capaz", 2002, 141, "Steven Spielberg", 3, ["Biografia", "Crime", "Drama"], ["Leonardo DiCaprio", "Tom Hanks"]),
            ("Jurassic Park", 1993, 127, "Steven Spielberg", 1, ["Ação", "Aventura", "Ficção Científica"], []),
            ("A Origem dos Guardiões", 2012, 97, None, 1, ["Animação", "Aventura", "Fantasia"], []),
            ("Documentário: Planeta Terra", 2020, 90, None, 1, ["Aventura"], []),
        ]

        cursor.execute("SELECT titulo, id FROM filme;")
        filmes_existentes = {row[0]: row[1] for row in cursor.fetchall()}

        filme_protagonista_pares: list[tuple[int, int]] = []
        for titulo, ano, duracao, diretor_nome, class_id, gens, prots in filmes_catalogo:
            if titulo in filmes_existentes:
                fid = filmes_existentes[titulo]
            else:
                dir_id = diretores_map.get(diretor_nome) if diretor_nome else None
                sinopse = f"Sinopse catalogada de {titulo} ({ano})."
                cursor.execute(
                    """
                    INSERT INTO filme (titulo, ano, duracao_min, sinopse, ativo, diretor_id, classificacao_id)
                    VALUES (%s, %s, %s, %s, TRUE, %s, %s)
                    RETURNING id;
                    """,
                    (titulo, ano, duracao, sinopse, dir_id, class_id),
                )
                fid = cursor.fetchone()[0]
                filmes_existentes[titulo] = fid

            for g_nome in gens:
                gid = generos_map[g_nome]
                cursor.execute(
                    """
                    INSERT INTO filme_genero (filme_id, genero_id)
                    VALUES (%s, %s)
                    ON CONFLICT DO NOTHING;
                    """,
                    (fid, gid),
                )

            for p_nome in prots:
                pid = protagonistas_map[p_nome]
                cursor.execute(
                    """
                    INSERT INTO filme_protagonista (filme_id, protagonista_id)
                    VALUES (%s, %s)
                    ON CONFLICT DO NOTHING;
                    """,
                    (fid, pid),
                )
                filme_protagonista_pares.append((fid, pid))

        # 3. Indicações e Premiações (respeitando FK composta filme_protagonista)
        cursor.execute("SELECT id, ano FROM filme WHERE ativo = TRUE;")
        filmes_ativos_info = cursor.fetchall()
        prem_ids = list(premiacoes_map.values())
        categorias_filme = ["Melhor Filme", "Melhor Direção", "Melhor Roteiro Original", "Melhor Fotografia"]
        categorias_ator = ["Melhor Ator", "Melhor Atriz", "Melhor Atuação Protagonista"]

        indicacoes_lote = []
        # Indicações gerais de filme (protagonista_id = NULL)
        for fid, ano_filme in random.sample(filmes_ativos_info, min(55, len(filmes_ativos_info))):
            pid_prem = random.choice(prem_ids)
            cat = random.choice(categorias_filme)
            venceu = random.random() < 0.35
            indicacoes_lote.append((fid, pid_prem, None, ano_filme + 1, cat, venceu))

        # Indicações vinculadas a protagonistas que atuaram no filme
        for fid, prot_id in random.sample(filme_protagonista_pares, min(35, len(filme_protagonista_pares))):
            cursor.execute("SELECT ano FROM filme WHERE id = %s;", (fid,))
            ano_f = cursor.fetchone()[0] or 2020
            pid_prem = random.choice(prem_ids)
            cat = random.choice(categorias_ator)
            venceu = random.random() < 0.30
            indicacoes_lote.append((fid, pid_prem, prot_id, ano_f + 1, cat, venceu))

        cursor.executemany(
            """
            INSERT INTO indicacao (filme_id, premiacao_id, protagonista_id, ano, categoria, venceu)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT DO NOTHING;
            """,
            indicacoes_lote,
        )

        # 4. Gerar 500 Usuários (RN01: e-mails únicos)
        primeiros_nomes = [
            "Lucas", "Gabriel", "Mateus", "Rafael", "Gustavo", "Bruno", "Felipe", "Rodrigo",
            "Thiago", "André", "Carlos", "Eduardo", "Vinícius", "Henrique", "Caio", "Diego",
            "Mariana", "Juliana", "Camila", "Fernanda", "Beatriz", "Larissa", "Amanda", "Letícia",
            "Gabriela", "Carolina", "Natália", "Isabela", "Patrícia", "Renata", "Bianca", "Clara",
        ]
        sobrenomes = [
            "Silva", "Santos", "Oliveira", "Souza", "Rodrigues", "Ferreira", "Alves", "Pereira",
            "Lima", "Gomes", "Costa", "Ribeiro", "Martins", "Carvalho", "Almeida", "Melo",
            "Barbosa", "Cardoso", "Nascimento", "Araújo", "Monteiro", "Cavalcanti", "Dias", "Teixeira",
        ]

        agora = datetime.now()
        usuarios_lote = []
        for idx in range(1, 501):
            nome = f"{random.choice(primeiros_nomes)} {random.choice(sobrenomes)}"
            email = f"usuario_{idx:03d}@recomendacao.com"
            data_cad = agora - timedelta(days=random.randint(1, 365))
            usuarios_lote.append((nome, email, "$2b$12$hashSimuladoBenchmark2026", "USUARIO", data_cad))

        cursor.executemany(
            """
            INSERT INTO usuario (nome, email, senha_hash, perfil, data_cadastro)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (email) DO NOTHING;
            """,
            usuarios_lote,
        )

        # 5. Gerar 12.000 Avaliações (meta de desempenho Seção 7: >= 10.000 avaliações)
        cursor.execute("SELECT id FROM usuario;")
        todos_usuarios = [r[0] for r in cursor.fetchall()]

        cursor.execute("SELECT id FROM filme WHERE ativo = TRUE;")
        todos_filmes_ativos = [r[0] for r in cursor.fetchall()]

        # Divide os filmes em clusters para gerar padrões realistas de afinidade (RN07)
        clusters = [
            todos_filmes_ativos[0:25],
            todos_filmes_ativos[20:50],
            todos_filmes_ativos[45:75],
            todos_filmes_ativos[65:],
        ]

        pares_avaliacao: set[tuple[int, int]] = set()
        avaliacoes_lote = []
        pesos_notas = [1, 2, 3, 4, 5]
        prob_notas = [0.06, 0.09, 0.20, 0.35, 0.30]

        while len(avaliacoes_lote) < 12000:
            uid = random.choice(todos_usuarios)
            if random.random() < 0.70:
                cluster_user = clusters[uid % len(clusters)]
                fid = random.choice(cluster_user)
            else:
                fid = random.choice(todos_filmes_ativos)

            if (uid, fid) not in pares_avaliacao:
                pares_avaliacao.add((uid, fid))
                nota = random.choices(pesos_notas, weights=prob_notas, k=1)[0]
                data_av = agora - timedelta(days=random.randint(0, 300), minutes=random.randint(0, 1440))
                avaliacoes_lote.append((uid, fid, nota, data_av))

        for i in range(0, len(avaliacoes_lote), 2000):
            cursor.executemany(
                """
                INSERT INTO avaliacao (usuario_id, filme_id, nota, data_avaliacao)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (usuario_id, filme_id) DO NOTHING;
                """,
                avaliacoes_lote[i : i + 2000],
            )

        # 6. Gerar 1.500 conexões na rede social SEGUE (RN05: seguidor_id <> seguido_id)
        pares_segue: set[tuple[int, int]] = set()
        segue_lote = []
        while len(segue_lote) < 1500:
            u1 = random.choice(todos_usuarios)
            u2 = random.choice(todos_usuarios)
            if u1 != u2 and (u1, u2) not in pares_segue:
                pares_segue.add((u1, u2))
                data_seg = agora - timedelta(days=random.randint(0, 250))
                segue_lote.append((u1, u2, data_seg))

        cursor.executemany(
            """
            INSERT INTO segue (seguidor_id, seguido_id, data_inicio)
            VALUES (%s, %s, %s)
            ON CONFLICT (seguidor_id, seguido_id) DO NOTHING;
            """,
            segue_lote,
        )

        conn.commit()

        # Resumo final
        print("\nCarga em escala concluída com sucesso!")
        for tabela in ["usuario", "diretor", "protagonista", "filme", "indicacao", "avaliacao", "segue"]:
            cursor.execute(f"SELECT COUNT(*) FROM {tabela};")
            total = cursor.fetchone()[0]
            print(f" - {tabela}: {total} registros")

    except Exception as e:
        conn.rollback()
        print(f"Erro durante a carga: {e}")
        raise
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    popular_banco()
