# AutoXpert Web

Versão web do AutoXpert, a aplicação de gestão de uma oficina automóvel, feita com **Flask**
no projeto de grupo do curso IEFP (UFCD 10789, Grupo 2).

A versão desktop (Tkinter) está na pasta [`../autoXpert/`](../autoXpert/) e é independente desta.

## O que faz

| Módulo | Rotas | O que permite |
|---|---|---|
| Autenticação | `/registo`, `/login`, `/logout` | criar conta, entrar e sair |
| Painel | `/` | página inicial (exige sessão) |
| Clientes | `/clientes` | listar clientes |
| Viaturas | `/viaturas`, `/viaturas/<id>`, `/veiculos/novo` | listar, ver detalhe com fotografia e registar viaturas |
| Serviços | `/servicos`, `/servicos/novo` | listar e criar serviços |
| Orçamentos | `/orcamentos`, `/orcamentos/novo` | listar com filtro por estado e paginação (8 por página) e criar |
| API de orçamentos | `/api/orcamentos` | GET, POST, PUT e DELETE em JSON |

Todas as rotas, exceto registo e login, exigem sessão iniciada. A API responde `401` com
`{"erro": "Sessão não iniciada"}` quando não há sessão.

## Como correr

Na pasta `autoxpert_web/`:

```bash
pip install -r requirements.txt     # de preferência dentro de um ambiente virtual
python -m flask --app app db upgrade
python seed.py                      # opcional: dados de exemplo
python app.py                       # abre em http://127.0.0.1:5000
```

- As migrações criam a base de dados em `instance/autoxpert.db` (não vai para o Git).
- A chave que assina as sessões vem da variável de ambiente `AUTOXPERT_SECRET`. Se não existir,
  é gerada uma aleatória em cada arranque e as sessões terminam sempre que a app reinicia:

```powershell
$env:AUTOXPERT_SECRET = "uma-frase-longa-e-secreta"
```

- O `seed.py` cria dados de exemplo, incluindo 11 orçamentos, o suficiente para ver a paginação.

## Alterar a base de dados

**Não apague a base de dados para atualizar os modelos.** Quando alterar `models.py`, crie uma migração:

```bash
python -m flask --app app db migrate -m "descrição da alteração"
python -m flask --app app db upgrade
```

## Estrutura

```
autoxpert_web/
├── app.py              # app Flask, configuração e rotas
├── api_orcamentos.py   # Blueprint da API REST de orçamentos
├── forms.py            # formulários WTForms
├── extensions.py       # db (SQLAlchemy) e migrate (Flask-Migrate)
├── models.py           # Utilizador, Cliente, Viatura, Tecnico, Peca, OrdemTrabalho,
│                       # LinhaOT, Fatura, Servico, Orcamento
├── uploads.py          # guardar_foto(): validação e gravação das fotografias
├── seed.py             # dados de exemplo
├── static/             # css/ e uploads/ (as fotos não vão para o Git)
├── templates/          # base.html e uma pasta por módulo
├── migrations/         # histórico de migrações
├── instance/           # base de dados SQLite (não vai para o Git)
└── tests/              # testes unittest
```

Para acrescentar um módulo novo (por exemplo técnicos): criar a rota em `app.py`, o template em
`templates/tecnicos/lista.html` (com `{% extends "base.html" %}`) e a ligação na navbar de
`templates/base.html`.

## Segurança

- **Passwords:** só se guarda o hash (`werkzeug.security`), nunca o texto.
- **Sessões:** Flask-Login. Para proteger uma rota nova, ponha `@login_required` por baixo de
  `@app.route(...)`. Quem não tem sessão é enviado para `/login` e, depois de entrar, volta à
  página que queria.
- **CSRF:** os formulários usam `FlaskForm` e `{{ form.hidden_tag() }}`.
- **Uploads de fotos:** só JPG, PNG e WEBP, nome aleatório (UUID) e limite de 2 MB
  (`MAX_CONTENT_LENGTH`). Na base de dados guarda-se apenas o nome do ficheiro.
- **Post/Redirect/Get:** um POST válido termina com redirect, por isso atualizar a página não
  repete o envio nem cria registos duplicados.
- **Mensagens flash:** `success`, `error`, `warn`, `info` e `danger`, apresentadas como alertas
  Bootstrap 5 que se podem fechar.

## Testes

```bash
python -m unittest discover
```

Usam uma base de dados em memória e nunca tocam em `instance/autoxpert.db`. Para correr só um
ficheiro: `python -m unittest tests.test_prg_flash -v`.

## Trabalhar com Git

```bash
git checkout main && git pull
git checkout -b feature/o-meu-modulo
# ... trabalhar e correr os testes ...
git add autoxpert_web
git commit -m "Descrição curta"
git push -u origin feature/o-meu-modulo     # e abrir o Pull Request
```

Nunca se faz push direto para a `main`.
