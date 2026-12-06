import html

import psycopg
import streamlit as st

import db

st.set_page_config(
    page_title="CineRecomenda | Recomendação de Filmes",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Estilo
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1400px; }

    .hero {
        padding: 1.6rem 1.8rem;
        border-radius: 16px;
        margin-bottom: 1.2rem;
        background: linear-gradient(135deg, #7f1d1d 0%, #b91c1c 45%, #f59e0b 100%);
        color: #ffffff;
    }
    .hero h1 { margin: 0; font-size: 2rem; font-weight: 800; color: #ffffff; padding: 0; }
    .hero p  { margin: .35rem 0 0 0; font-size: 1rem; opacity: .92; color: #ffffff; }

    [data-testid="stMetric"] {
        background: rgba(128, 128, 128, 0.08);
        border: 1px solid rgba(128, 128, 128, 0.25);
        padding: 14px 18px;
        border-radius: 14px;
    }

    .stTabs [data-baseweb="tab-list"] { gap: 6px; flex-wrap: wrap; }
    .stTabs [data-baseweb="tab"] {
        height: 44px;
        padding: 0 16px;
        border-radius: 10px 10px 0 0;
        font-weight: 600;
    }

    .badge {
        display: inline-block;
        padding: 2px 12px;
        border-radius: 999px;
        font-size: .78rem;
        font-weight: 700;
        letter-spacing: .04em;
    }
    .badge-admin { background: #b91c1c; color: #ffffff; }
    .badge-user  { background: #0f766e; color: #ffffff; }

    .user-card {
        padding: 12px 14px;
        border-radius: 12px;
        border: 1px solid rgba(128, 128, 128, 0.3);
        background: rgba(128, 128, 128, 0.08);
        margin-top: .5rem;
    }
    .user-card .nome { font-weight: 700; font-size: 1.05rem; margin-bottom: 4px; }

    .section-note { opacity: .75; font-size: .92rem; margin-bottom: .6rem; }

    div[data-testid="stForm"] { border-radius: 14px; }
    .stButton > button, .stFormSubmitButton > button { border-radius: 10px; font-weight: 600; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def pg_err_msg(err: psycopg.Error) -> str:
    """Extrai a mensagem principal do erro do PostgreSQL (ex.: RAISE EXCEPTION)."""
    if getattr(err, "diag", None) and err.diag.message_primary:
        return err.diag.message_primary
    return str(err)


def show_df(df, column_config=None):
    """Exibe um DataFrame ocupando toda a largura, compatível com várias versões do Streamlit."""
    kwargs = {"hide_index": True}
    if column_config:
        kwargs["column_config"] = column_config
    try:
        st.dataframe(df, width="stretch", **kwargs)
    except Exception:
        st.dataframe(df, use_container_width=True, **kwargs)


def estrelas(nota) -> str:
    try:
        return "⭐" * int(nota)
    except (TypeError, ValueError):
        return str(nota)


def flash(tipo: str, mensagem: str) -> None:
    """Guarda uma mensagem para ser exibida após o st.rerun()."""
    st.session_state["_flash"] = (tipo, mensagem)


def section(titulo: str, descricao: str | None = None) -> None:
    st.subheader(titulo)
    if descricao:
        st.markdown(f"<div class='section-note'>{html.escape(descricao)}</div>", unsafe_allow_html=True)


def safe_query(sql: str):
    """Executa uma consulta e mostra um erro amigável caso falhe."""
    try:
        return db.run_query(sql)
    except psycopg.Error as err:
        st.error(f"Erro ao consultar o banco de dados: {pg_err_msg(err)}")
        return None


# ---------------------------------------------------------------------------
# Cabeçalho
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <h1>🎬 Sistema de Recomendação de Filmes</h1>
        <p>Descubra, avalie e receba sugestões personalizadas com base no seu gosto.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "_flash" in st.session_state:
    _tipo, _msg = st.session_state.pop("_flash")
    st.toast(_msg, icon="✅" if _tipo == "success" else "⚠️")

# ---------------------------------------------------------------------------
# Usuário ativo
# ---------------------------------------------------------------------------
try:
    usuarios_df = db.listar_usuarios()
except psycopg.Error as err:
    st.error(f"Não foi possível conectar ao banco de dados: {pg_err_msg(err)}")
    st.info(
        "Verifique se o PostgreSQL está em execução (porta 5432) e se a variável de ambiente PGPASSWORD está definida."
    )
    st.stop()

if usuarios_df.empty:
    st.warning("Nenhum usuário cadastrado no banco de dados.")
    st.stop()

usuario_opcoes = {
    f"{row['nome']} ({row['perfil']})": (int(row["id"]), row["perfil"], row["nome"])
    for _, row in usuarios_df.iterrows()
}

with st.sidebar:
    st.header("👤 Usuário Ativo")
    usuario_label = st.selectbox("Simular acesso como:", list(usuario_opcoes.keys()))
    usuario_id, usuario_perfil, usuario_nome = usuario_opcoes[usuario_label]

    badge_cls = "badge-admin" if usuario_perfil == "ADMIN" else "badge-user"
    st.markdown(
        f"""
        <div class="user-card">
            <div class="nome">{html.escape(str(usuario_nome))}</div>
            <span class="badge {badge_cls}">{html.escape(str(usuario_perfil))}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()
    st.caption("Use o seletor acima para simular o acesso de diferentes usuários e perfis.")

# ---------------------------------------------------------------------------
# Dados compartilhados
# ---------------------------------------------------------------------------
catalogo_df = db.listar_catalogo()
minhas_avaliacoes_df = db.listar_avaliacoes_usuario(usuario_id)

# ---------------------------------------------------------------------------
# Indicadores
# ---------------------------------------------------------------------------
k1, k2, k3 = st.columns(3)
k1.metric("🎞️ Filmes ativos no catálogo", len(catalogo_df))
k2.metric("👥 Usuários cadastrados", len(usuarios_df))
k3.metric("⭐ Minhas avaliações", len(minhas_avaliacoes_df))

st.write("")

aba_catalogo, aba_recomendar, aba_avaliar, aba_relatorios, aba_admin = st.tabs(
    [
        "🎞️ Catálogo & Ranking",
        "✨ Recomendações",
        "⭐ Avaliar Filmes",
        "📊 Relatórios Gerenciais",
        "🛠️ Administração",
    ]
)

# ---------------------------------------------------------------------------
# Catálogo & Ranking
# ---------------------------------------------------------------------------
with aba_catalogo:
    section("🏆 Ranking Geral", "Considera apenas filmes com no mínimo 3 avaliações (RN09).")
    ranking_df = safe_query(
        """
        SELECT
          titulo AS "Título",
          ano AS "Ano",
          diretor AS "Diretor",
          classificacao AS "Classificação",
          total_avaliacoes AS "Avaliações",
          media_nota AS "Média"
        FROM vw_ranking_geral;
        """
    )
    if ranking_df is not None:
        if ranking_df.empty:
            st.info("Ainda não há filmes com avaliações suficientes para compor o ranking.")
        else:
            show_df(
                ranking_df,
                {
                    "Ano": st.column_config.NumberColumn(format="%d"),
                    "Avaliações": st.column_config.NumberColumn(format="%d"),
                    "Média": st.column_config.NumberColumn(format="%.2f ⭐"),
                },
            )

    st.divider()
    section("📚 Catálogo Completo de Filmes Ativos")

    if catalogo_df.empty:
        st.info("Nenhum filme ativo no catálogo.")
    else:
        busca = st.text_input(
            "Filtrar por título ou gênero:",
            placeholder="Ex.: Matrix, Drama, Ficção...",
        )
        exibicao_df = catalogo_df
        if busca:
            mask = exibicao_df["Título"].str.contains(busca, case=False, na=False, regex=False) | exibicao_df[
                "Gêneros"
            ].str.contains(busca, case=False, na=False, regex=False)
            exibicao_df = exibicao_df[mask]

        st.caption(f"{len(exibicao_df)} filme(s) encontrado(s)")
        if exibicao_df.empty:
            st.info("Nenhum filme corresponde ao filtro informado.")
        else:
            show_df(
                exibicao_df.drop(columns=["id"]),
                {
                    "Ano": st.column_config.NumberColumn(format="%d"),
                    "Duração (min)": st.column_config.NumberColumn(format="%d min"),
                },
            )

# ---------------------------------------------------------------------------
# Recomendações
# ---------------------------------------------------------------------------
with aba_recomendar:
    section("✨ Sugestões para você")
    estrategia = st.radio(
        "Escolha a estratégia de recomendação:",
        ["Filtragem Colaborativa", "Baseada em Conteúdo"],
        horizontal=True,
    )

    try:
        if estrategia == "Filtragem Colaborativa":
            st.info("Sugere filmes com nota ≥ 4 avaliados por usuários com ≥ 3 filmes em comum (RN06-RN08).")
            df_rec = db.recomendar_colaborativa(usuario_id)
            cfg_rec = {
                "Ano": st.column_config.NumberColumn(format="%d"),
                "Usuários Semelhantes": st.column_config.NumberColumn(format="%d"),
                "Média entre Semelhantes": st.column_config.NumberColumn(format="%.2f ⭐"),
            }
        else:
            st.info("Sugere filmes não vistos dos mesmos gêneros que você avaliou com nota ≥ 4.")
            df_rec = db.recomendar_conteudo(usuario_id)
            cfg_rec = {
                "Ano": st.column_config.NumberColumn(format="%d"),
            }
    except psycopg.Error as err:
        st.error(f"Erro ao gerar recomendações: {pg_err_msg(err)}")
        df_rec = None
        cfg_rec = None

    if df_rec is not None:
        if df_rec.empty:
            st.warning("Nenhuma recomendação disponível para este usuário nesta estratégia ainda.")
        else:
            st.metric("Filmes recomendados", len(df_rec))
            show_df(df_rec, cfg_rec)

# ---------------------------------------------------------------------------
# Avaliar Filmes
# ---------------------------------------------------------------------------
with aba_avaliar:
    filmes_map = {f"{r['Título']} ({r['Ano']})": int(r["id"]) for _, r in catalogo_df.iterrows()}

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        section(
            "📝 Registrar ou Atualizar Nota",
            "Se você já avaliou o filme, a nota anterior será substituída (RN02 / RN03).",
        )
        if not filmes_map:
            st.info("Não há filmes ativos para avaliar.")
        else:
            with st.form("form_avaliacao"):
                filme_escolhido = st.selectbox("Filme:", list(filmes_map.keys()))
                nota = st.select_slider(
                    "Nota (1 a 5):",
                    options=[1, 2, 3, 4, 5],
                    value=5,
                    format_func=estrelas,
                )
                comentario = st.text_area("Comentário (opcional):", placeholder="O que você achou do filme?")
                enviado = st.form_submit_button("💾 Salvar Avaliação", type="primary")
                if enviado:
                    try:
                        db.salvar_avaliacao(
                            usuario_id,
                            filmes_map[filme_escolhido],
                            int(nota),
                            comentario.strip() or None,
                        )
                        flash("success", "Avaliação salva com sucesso!")
                        st.rerun()
                    except psycopg.Error as err:
                        st.error(f"Erro ao salvar avaliação: {pg_err_msg(err)}")

    with col2:
        section("🗂️ Minhas Avaliações")
        if minhas_avaliacoes_df.empty:
            st.info("Você ainda não avaliou nenhum filme.")
        else:
            av_view = minhas_avaliacoes_df.copy()
            av_view["Nota"] = av_view["Nota"].map(estrelas)
            show_df(
                av_view,
                {
                    "Última Atualização": st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm"),
                },
            )

# ---------------------------------------------------------------------------
# Relatórios
# ---------------------------------------------------------------------------
with aba_relatorios:
    section("🕳️ Filmes sem Nenhuma Avaliação")
    sem_av_df = safe_query(
        """
        SELECT
          titulo AS "Título",
          ano AS "Ano",
          diretor AS "Diretor",
          classificacao AS "Classificação"
        FROM vw_filmes_sem_avaliacao;
        """
    )
    if sem_av_df is not None:
        if sem_av_df.empty:
            st.success("Todos os filmes possuem ao menos uma avaliação.")
        else:
            show_df(sem_av_df, {"Ano": st.column_config.NumberColumn(format="%d")})

    st.divider()
    section("🤝 Pares de Usuários Semelhantes", "Usuários com gostos parecidos (RN07).")
    pares_df = safe_query(
        """
        SELECT
          u1.nome AS "Usuário A",
          u2.nome AS "Usuário B",
          p.filmes_em_comum AS "Filmes em Comum",
          p.diferenca_media_notas AS "Diferença Média (Notas)"
        FROM vw_pares_usuarios_semelhantes p
        INNER JOIN usuario u1 ON u1.id = p.usuario_a_id
        INNER JOIN usuario u2 ON u2.id = p.usuario_b_id
        ORDER BY p.diferenca_media_notas ASC, p.filmes_em_comum DESC;
        """
    )
    if pares_df is not None:
        if pares_df.empty:
            st.info("Nenhum par de usuários semelhantes encontrado.")
        else:
            show_df(
                pares_df,
                {
                    "Filmes em Comum": st.column_config.NumberColumn(format="%d"),
                    "Diferença Média (Notas)": st.column_config.NumberColumn(format="%.2f"),
                },
            )

    st.divider()
    section("🏅 Premiações e Indicações")
    sql_indicacoes = """
    SELECT
      f.titulo AS "Filme",
      p.nome AS "Premiação",
      i.ano AS "Ano",
      i.categoria AS "Categoria",
      pr.nome AS "Protagonista",
      CASE WHEN i.venceu THEN 'Venceu' ELSE 'Indicado' END AS "Resultado"
    FROM indicacao i
    INNER JOIN filme f ON f.id = i.id_filme
    INNER JOIN premiacao p ON p.id_pre = i.id_pre
    INNER JOIN protagonista pr ON pr.id_pro = i.id_pro
    ORDER BY i.ano DESC, p.nome;
    """
    indicacoes_df = safe_query(sql_indicacoes)
    if indicacoes_df is not None:
        if indicacoes_df.empty:
            st.info("Nenhuma indicação registrada.")
        else:
            indicacoes_df = indicacoes_df.copy()
            indicacoes_df["Resultado"] = indicacoes_df["Resultado"].map(
                lambda r: "🏆 Venceu" if r == "Venceu" else "🎯 Indicado"
            )
            show_df(indicacoes_df, {"Ano": st.column_config.NumberColumn(format="%d")})

# ---------------------------------------------------------------------------
# Administração
# ---------------------------------------------------------------------------
with aba_admin:
    if usuario_perfil != "ADMIN":
        st.warning(
            "🔒 RN12: Acesso restrito ao perfil ADMIN. "
            "Selecione 'Admin Sistema (ADMIN)' na barra lateral para gerenciar o catálogo."
        )
    else:
        # ----- 1. Cadastro -----
        section(
            "➕ 1. Cadastrar Novo Filme",
            "Operação transacional via procedure (RN04): é obrigatório informar ao menos um gênero.",
        )
        diretores_df = db.listar_diretores()
        classificacoes_df = db.listar_classificacoes()
        generos_df = db.listar_todos_generos()

        diretores_map = {"Nenhum / Não informado": None}
        diretores_map.update({r["nome"]: int(r["id"]) for _, r in diretores_df.iterrows()})

        classificacoes_map = {
            f"{r['descricao']} ({r['idade_minima']} anos)": int(r["id"])
            for _, r in classificacoes_df.iterrows()
        }

        generos_ativos_df = generos_df[generos_df["ativo"].astype(bool)]
        generos_map = {r["nome"]: int(r["id"]) for _, r in generos_ativos_df.iterrows()}

        if not classificacoes_map:
            st.error("Nenhuma classificação indicativa cadastrada. Cadastre ao menos uma para incluir filmes.")
        else:
            with st.form("form_novo_filme"):
                c1, c2, c3 = st.columns([3, 1, 1])
                titulo = c1.text_input("Título do Filme *")
                ano = c2.number_input("Ano", min_value=1888, max_value=2100, value=2025, step=1)
                duracao_min = c3.number_input("Duração (min)", min_value=1, max_value=600, value=120, step=1)

                c4, c5 = st.columns([1, 1])
                diretor_nome = c4.selectbox("Diretor (opcional)", list(diretores_map.keys()))
                classificacao_nome = c5.selectbox("Classificação Indicativa *", list(classificacoes_map.keys()))

                generos_selecionados = st.multiselect(
                    "Gêneros * (obrigatório ao menos 1)",
                    list(generos_map.keys()),
                )
                sinopse = st.text_area("Sinopse (opcional)")

                cadastrar_btn = st.form_submit_button("🎬 Cadastrar Filme", type="primary")
                if cadastrar_btn:
                    try:
                        novo_id = db.cadastrar_filme_sp(
                            titulo=titulo,
                            ano=int(ano),
                            duracao_min=int(duracao_min),
                            sinopse=sinopse,
                            diretor_id=diretores_map[diretor_nome],
                            classificacao_id=classificacoes_map[classificacao_nome],
                            generos_ids=[generos_map[g] for g in generos_selecionados],
                        )
                        flash("success", f"Filme '{titulo}' cadastrado com sucesso (ID: {novo_id})!")
                        st.rerun()
                    except (ValueError, psycopg.Error) as err:
                        msg = pg_err_msg(err) if isinstance(err, psycopg.Error) else str(err)
                        st.error(f"Erro ao cadastrar filme: {msg}")

        st.divider()

        # ----- 2. Status e integridade -----
        section(
            "🧩 2. Gerenciar Status e Integridade",
            "Inativação lógica preserva o histórico (RN10). A exclusão física só é permitida para itens sem vínculos.",
        )
        col_filmes, col_generos = st.columns([3, 2], gap="large")

        with col_filmes:
            st.markdown("**🎞️ Filmes Cadastrados**")
            todos_filmes_df = db.listar_todos_filmes_admin()

            if todos_filmes_df.empty:
                st.info("Nenhum filme cadastrado.")
            else:
                total_f = len(todos_filmes_df)
                ativos_f = int(todos_filmes_df["ativo"].astype(bool).sum())
                m1, m2 = st.columns(2)
                m1.metric("Ativos", ativos_f)
                m2.metric("Inativos", total_f - ativos_f)

                show_df(
                    todos_filmes_df.drop(columns=["ativo"]).rename(columns={"id": "ID"}),
                    {
                        "ID": st.column_config.NumberColumn(format="%d"),
                        "Ano": st.column_config.NumberColumn(format="%d"),
                    },
                )

                filmes_admin_map = {
                    f"#{r['id']} - {r['Título']} [{r['Status']}]": (int(r["id"]), bool(r["ativo"]))
                    for _, r in todos_filmes_df.iterrows()
                }
                filme_sel_label = st.selectbox("Selecionar filme:", list(filmes_admin_map.keys()))
                filme_sel_id, filme_sel_ativo = filmes_admin_map[filme_sel_label]

                bf1, bf2 = st.columns(2)
                if bf1.button(
                    "⏸️ Inativar Filme" if filme_sel_ativo else "▶️ Reativar Filme",
                    use_container_width=True,
                ):
                    try:
                        db.alterar_status_filme(filme_sel_id, not filme_sel_ativo)
                        flash("success", "Status do filme atualizado!")
                        st.rerun()
                    except psycopg.Error as err:
                        st.error(f"Erro ao atualizar status: {pg_err_msg(err)}")

                if bf2.button("🗑️ Excluir (Trigger RN10)", use_container_width=True, key="btn_excluir_filme"):
                    try:
                        db.excluir_filme_fisico(filme_sel_id)
                        flash("success", "Filme sem vínculos excluído fisicamente.")
                        st.rerun()
                    except psycopg.Error as err:
                        st.error(f"Bloqueado pelo PostgreSQL: {pg_err_msg(err)}")

        with col_generos:
            st.markdown("**🏷️ Gêneros Cadastrados**")
            if generos_df.empty:
                st.info("Nenhum gênero cadastrado.")
            else:
                generos_view_df = generos_df.copy()
                generos_view_df["Status"] = generos_view_df["ativo"].apply(lambda x: "Ativo" if x else "Inativo")
                show_df(
                    generos_view_df[["id", "nome", "Status"]].rename(columns={"id": "ID", "nome": "Gênero"}),
                    {"ID": st.column_config.NumberColumn(format="%d")},
                )

                generos_admin_map = {
                    f"#{r['id']} - {r['nome']} [{'Ativo' if r['ativo'] else 'Inativo'}]": (
                        int(r["id"]),
                        bool(r["ativo"]),
                    )
                    for _, r in generos_df.iterrows()
                }
                genero_sel_label = st.selectbox("Selecionar gênero:", list(generos_admin_map.keys()))
                genero_sel_id, genero_sel_ativo = generos_admin_map[genero_sel_label]

                bg1, bg2 = st.columns(2)
                if bg1.button(
                    "⏸️ Inativar Gênero" if genero_sel_ativo else "▶️ Reativar Gênero",
                    use_container_width=True,
                ):
                    try:
                        db.alterar_status_genero(genero_sel_id, not genero_sel_ativo)
                        flash("success", "Status do gênero atualizado!")
                        st.rerun()
                    except psycopg.Error as err:
                        st.error(f"Erro ao atualizar status: {pg_err_msg(err)}")

                if bg2.button("🗑️ Excluir (Trigger RN10)", use_container_width=True, key="btn_excluir_genero"):
                    try:
                        db.excluir_genero_fisico(genero_sel_id)
                        flash("success", "Gênero sem vínculos excluído fisicamente.")
                        st.rerun()
                    except psycopg.Error as err:
                        st.error(f"Bloqueado pelo PostgreSQL: {pg_err_msg(err)}")

        st.divider()

        # ----- 3. Moderação -----
        section("🛡️ 3. Moderação de Avaliações", "Remova avaliações impróprias (RN12).")
        todas_av_df = db.listar_todas_avaliacoes_admin()

        if todas_av_df.empty:
            st.info("Não há avaliações para moderar.")
        else:
            mod_view = todas_av_df.drop(columns=["usuario_id", "filme_id"]).copy()
            mod_view["Nota"] = mod_view["Nota"].map(estrelas)
            show_df(
                mod_view,
                {
                    "Data": st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm"),
                },
            )

            av_map = {
                f"{r['Usuário']} -> {r['Filme']} (Nota {r['Nota']})": (
                    int(r["usuario_id"]),
                    int(r["filme_id"]),
                )
                for _, r in todas_av_df.iterrows()
            }
            av_sel = st.selectbox("Selecionar avaliação para remover:", list(av_map.keys()))
            if st.button("🚫 Remover Avaliação Imprópria", type="primary"):
                uid, fid = av_map[av_sel]
                try:
                    db.remover_avaliacao_admin(uid, fid)
                    flash("success", "Avaliação removida com sucesso!")
                    st.rerun()
                except psycopg.Error as err:
                    st.error(f"Erro ao remover avaliação: {pg_err_msg(err)}")
