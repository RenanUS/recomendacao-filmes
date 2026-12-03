# Sistema de Recomendação de Filmes (PostgreSQL + Streamlit)

Projeto de Banco de Dados (Equipe Netuno — UPE) com modelagem relacional normalizada (3FN), restrições de integridade, views analíticas, triggers e stored procedure em PL/pgSQL e interface interativa em Streamlit.

## Estrutura do Projeto
- `database/01_estrutura_ddl.sql`: Criação das tabelas, restrições (`CHECK`, `UNIQUE NULLS NOT DISTINCT`, chaves estrangeiras), índices B-tree, views analíticas e extensão `pgcrypto`.
- `database/02_triggers_procedures.sql`: Regras de negócio ativas em PL/pgSQL (`RN03`, `RN04`, `RN05` e `RN10`).
- `database/03_carga_dados.sql`: Carga inicial de validação e sincronização das sequences (`IDENTITY`).
- `seed.py`: Gerador de massa de dados em escala (+12.000 avaliações, 500 usuários e 1.500 conexões).
- `db.py`: Camada de acesso a dados em Python (`psycopg` v3) com consultas parametrizadas.
- `app.py`: Interface web em Streamlit (`Catálogo & Ranking`, `Recomendações`, `Avaliar Filmes`, `Relatórios Gerenciais` e `Administração`).
- `requirements.txt`: Dependências Python do projeto (`psycopg[binary]`, `streamlit` e `pandas`).

## Como Executar

### 1. Configurar a base de dados (PostgreSQL 15+)
No terminal (PowerShell), defina a senha do PostgreSQL, crie a base de dados e execute os scripts SQL na ordem (`01`, `02`, `03`):

```powershell
$env:PGPASSWORD = "sua_senha"
psql -U postgres -c "CREATE DATABASE sistema_recomendacao_filmes ENCODING 'UTF8';"
psql -U postgres -d sistema_recomendacao_filmes -f database\01_estrutura_ddl.sql
psql -U postgres -d sistema_recomendacao_filmes -f database\02_triggers_procedures.sql
psql -U postgres -d sistema_recomendacao_filmes -f database\03_carga_dados.sql

### 2. Preparar o ambiente Python
Crie o ambiente virtual, ative-o e instale as dependências:

PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

### 3. Executar a carga em escala (opcional) e iniciar a aplicação
Com a variável PGPASSWORD definida na sessão, popule os dados de teste em escala e inicie a interface web:

PowerShell
$env:PGPASSWORD = "sua_senha"
python seed.py
python -m streamlit run app.py
Variáveis de ambiente suportadas (db.py): PGHOST (padrão 127.0.0.1), PGPORT (padrão 5432), PGUSER (padrão postgres), PGPASSWORD e PGDATABASE (padrão sistema_recomendacao_filmes).


### Principais ajustes efetuados
* **Migração de SGBD e driver:** Atualização das referências de MySQL 8.0+ e `MYSQL_PASSWORD` para PostgreSQL 15+, `psycopg` (v3) e `PGPASSWORD` (incluindo as variáveis opcionais `PGHOST`, `PGPORT`, `PGUSER` e `PGDATABASE`).
* **Estrutura e regras de negócio:** Inclusão de `requirements.txt`, atualização da descrição dos scripts PL/pgSQL com a regra `RN03` e alinhamento dos nomes dos separadores de `app.py`.
* **Comandos de execução no Windows:** Correção dos blocos de código Markdown e substituição
