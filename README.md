# 🎬 Sistema de Recomendação de Filmes (PostgreSQL + Streamlit)

Projeto da disciplina de **Banco de Dados** (**Equipe Netuno — Universidade de Pernambuco / UPE**) com modelagem relacional normalizada na Terceira Forma Normal (**3FN**), restrições de integridade declarativas, views analíticas, triggers e stored procedure em **PL/pgSQL**, carga de dados em escala e interface web interativa em **Streamlit**.

---

## 📁 Estrutura do Projeto

```text
recomendacao-filmes/
├── database/
│   ├── 01_estrutura_ddl.sql          # Tabelas, PK/FK, CHECK, UNIQUE NULLS NOT DISTINCT, índices B-tree e views
│   ├── 02_triggers_procedures.sql    # Regras ativas em PL/pgSQL (RN03, RN04, RN05 e RN10)
│   └── 03_carga_dados.sql            # Carga inicial de validação e ajuste das sequences IDENTITY
├── app.py                            # Interface web em Streamlit (Catálogo, Recomendações, Avaliações, Relatórios e Admin)
├── db.py                             # Camada de acesso a dados em Python (psycopg v3) com consultas parametrizadas
├── seed.py                           # Gerador de massa de dados em escala (+12.000 avaliações, 500 usuários e 1.500 conexões)
├── requirements.txt                  # Dependências Python (psycopg, streamlit e pandas)
└── README.md                         # Documentação de arquitetura e execução
```

---

## ⚙️ Pré-requisitos

* **PostgreSQL 15 ou superior** (com o utilitário `psql` disponível no `PATH` do sistema)
* **Python 3.10 ou superior**

---

## 🗄️ 1. Configuração do Banco de Dados (PostgreSQL)

No terminal (**PowerShell**), na raiz do projeto (`recomendacao-filmes`), defina a senha do usuário `postgres`, crie o banco de dados com codificação UTF-8 e execute os scripts SQL na ordem:

```powershell
$env:PGPASSWORD = "sua_senha"

psql -U postgres -c "CREATE DATABASE sistema_recomendacao_filmes ENCODING 'UTF8';"
psql -U postgres -d sistema_recomendacao_filmes -f database\01_estrutura_ddl.sql
psql -U postgres -d sistema_recomendacao_filmes -f database\02_triggers_procedures.sql
psql -U postgres -d sistema_recomendacao_filmes -f database\03_carga_dados.sql
```

---

## 🐍 2. Configuração do Ambiente Python

Crie o ambiente virtual, ative-o e instale as dependências listadas em `requirements.txt`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

---

## 🚀 3. Carga em Escala e Execução da Aplicação

Com o ambiente virtual ativado e a variável `PGPASSWORD` definida na sessão atual:

1. **(Opcional) Popular o banco em escala para testes de desempenho (+12.000 avaliações):**
   ```powershell
   python seed.py
   ```

2. **Iniciar a interface web em Streamlit:**
   ```powershell
   python -m streamlit run app.py
   ```

A aplicação ficará acessível no navegador em `http://localhost:8501`.

---

## 🔐 Variáveis de Ambiente de Conexão (`db.py`)

A camada de acesso a dados utiliza os valores padrão abaixo caso nenhuma variável seja sobrescrita no ambiente:

| Variável | Descrição | Valor Padrão |
| :--- | :--- | :--- |
| `PGHOST` | Endereço do servidor PostgreSQL | `127.0.0.1` |
| `PGPORT` | Porta de conexão do PostgreSQL | `5432` |
| `PGUSER` | Usuário de autenticação no banco | `postgres` |
| `PGPASSWORD` | Senha do usuário do banco | *(obrigatório definir na sessão)* |
| `PGDATABASE` | Nome da base de dados | `sistema_recomendacao_filmes` |

---

## 📌 Regras de Negócio Implementadas

* **RN01 — Unicidade de e-mail:** restrição `UNIQUE` na tabela `usuario`.
* **RN02 — Escala de avaliação:** notas inteiras restritas ao intervalo de `1` a `5` via `CHECK`.
* **RN03 — Avaliação única atualizável:** chave primária composta `(usuario_id, filme_id)` com `ON CONFLICT ... DO UPDATE` e trigger `trg_atualiza_data_avaliacao` atualizando `data_avaliacao` automaticamente.
* **RN04 — Gênero obrigatório:** cadastro transacional de filmes via procedure `sp_cadastrar_filme_com_genero`, exigindo ao menos um gênero ativo.
* **RN05 — Integridade da rede social:** restrição `CHECK (seguidor_id <> seguido_id)` e trigger `trg_valida_segue_insert` impedindo auto-seguimento, além de PK composta contra duplicidade.
* **RN06 a RN08 — Recomendações personalizadas:** sugestões apenas de filmes ativos ainda não avaliados pelo usuário, considerando notas $\ge 4$ e mínimo de 3 filmes em comum na filtragem colaborativa.
* **RN09 — Ranking geral:** view `vw_ranking_geral` exibe apenas filmes ativos com no mínimo 3 avaliações.
* **RN10 — Inativação lógica e bloqueio de exclusão:** filmes e gêneros com vínculos ou avaliações têm o `DELETE` físico bloqueado por triggers, devendo ser inativados (`ativo = FALSE`).
* **RN12 — Controle administrativo:** cadastro de filmes, alteração de status e moderação de avaliações restritos ao perfil `ADMIN`.

---

## 👥 Equipe Netuno (UPE)

* Adenilson Gomes
* Gabriel Leal
* Rennan de Castro
* Vítor Cavalcanti
