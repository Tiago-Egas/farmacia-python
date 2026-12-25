# farmacia-python

**Versão atual: v0.4.0**

Sistema de Farmácia em Python utilizando FastAPI, SQLAlchemy e PostgreSQL.

## Stack Utilizada

- **Backend:** Python 3.x + FastAPI
- **ORM:** SQLAlchemy
- **Banco de Dados:** PostgreSQL
- **Validação:** Pydantic
- **Gerenciador de Pacotes:** pip (requirements.txt)

## Como Rodar o Projeto

### Novidades v0.4.0
- Campo `cpf` (apenas números, único) para clientes
- Campo `validade` obrigatório para medicamentos
- Validações reforçadas de negócio
- Migrations Alembic e Docker Compose completos

1. **Clone o repositório:**
   ```bash
   git clone <url-do-repositorio>
   cd farmacia-python
   ```

2. **Crie e ative um ambiente virtual:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure as variáveis de ambiente:**
   - Crie um arquivo `.env` com as configurações do banco de dados, exemplo:
   ```
   DATABASE_URL=postgresql+psycopg://farmacia_user:senha123@db:5432/farmacia
   ```

5. **Execute as migrations:**
   ```bash
   alembic upgrade head
   ```

6. **Inicie tudo via Docker Compose:**
   ```bash
   docker compose up -d
   ```

   Ou, para rodar localmente:
   ```bash
   uvicorn src.api:app --reload
   ```

Acesse a documentação automática em: [http://localhost:8000/docs](http://localhost:8000/docs)

## Estrutura do Projeto

```
farmacia-python/
│
├── api.py                # Endpoints FastAPI
├── requirements.txt
├── README.md
├── src/
│   ├── database.py       # Configuração do banco
│   ├── models.py         # Modelos SQLAlchemy
│   ├── medicamento/      # Lógica de medicamentos
│   ├── cliente/          # Lógica de clientes
│   ├── funcionario/      # Lógica de funcionários
│   ├── vendas/           # Lógica de vendas
│   ├── data_manager.py   # Utilitários de dados
│   └── erros.py          # Exceções customizadas
└── ...
```

## Endpoints Principais

- `GET /medicamentos` — Lista medicamentos
- `POST /medicamentos` — Cria medicamento
- `PUT /medicamentos/{id}` — Atualiza medicamento
- `DELETE /medicamentos/{id}` — Remove medicamento
- (Repita para clientes, funcionários, vendas...)

Consulte `/docs` para a lista completa e exemplos.

## Padrão de Respostas e Erros

- Todas as respostas seguem o padrão JSON.
- Erros de domínio retornam mensagens padronizadas conforme definido em `src/erros.py`.

## Como Rodar os Testes

> (Adicionar instruções quando os testes estiverem implementados)

## Contribuição

1. Faça um fork do projeto
2. Crie uma branch para sua feature/fix: `git checkout -b minha-feature`
3. Commit suas alterações: `git commit -m 'Minha contribuição'`
4. Push para o fork: `git push origin minha-feature`
5. Abra um Pull Request

## Contato

Dúvidas ou sugestões? Abra uma issue ou entre em contato.
