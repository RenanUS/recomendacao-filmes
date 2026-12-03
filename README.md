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