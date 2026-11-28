# Sistema de Recomendação de Filmes (MySQL + Streamlit)

Projeto de Banco de Dados com modelagem relacional normalizada (3FN), restrições de integridade, views analíticas, triggers, stored procedure transacional e interface interativa em Streamlit.

## Estrutura do Projeto
- `database/01_estrutura_ddl.sql`: Criação do banco, tabelas, chaves estrangeiras, índices B-tree e views.
- `database/02_triggers_procedures.sql`: Regras de negócio ativas (RN04, RN05 e RN10).
- `database/03_carga_dados.sql`: Carga inicial de validação.
- `seed.py`: Gerador de massa de dados em escala (+12.000 avaliações).
- `db.py`: Camada de acesso a dados com consultas parametrizadas.
- `app.py`: Interface web em Streamlit (Catálogo, Recomendações, Avaliações, Relatórios e Administração).

## Como Executar
1. No MySQL 8.0+, execute os scripts SQL na ordem (`01`, `02`, `03`).
2. Crie e ative o ambiente virtual:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt

3.Defina a senha do MySQL e execute a carga em escala (opcional) e a interface:
    $env:MYSQL_PASSWORD="sua_senha"
    python seed.py
    streamlit run app.py