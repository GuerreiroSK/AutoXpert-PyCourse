# AutoXpert web (Flask)

Versão web do AutoXpert, feita com Flask na UFCD 10789. É a **base comum do grupo**:
cada elemento cria a sua branch a partir da `main` e acrescenta o seu módulo.

A versão Tkinter continua na pasta `autoXpert/`; esta pasta (`autoxpert_web/`) é independente.

## Arrancar

Na pasta `autoxpert_web/`:

```bash
pip install -r requirements.txt     # (Ubuntu: usar um .venv, ou --break-system-packages)
python3 seed.py                     # opcional: dados de exemplo (clientes, viaturas, ...)
python3 app.py                      # abre em http://127.0.0.1:5000
```

- A base de dados é criada sozinha em `instance/autoxpert.db` (não vai para o Git).
  **Se mudares as colunas de um modelo**, apaga esse ficheiro para ser criado outra vez.
- A chave que assina as sessões vem da variável de ambiente `AUTOXPERT_SECRET`
  (`export AUTOXPERT_SECRET="uma-frase-longa-e-secreta"`). Se não existir, é gerada uma
  aleatória em cada arranque, e as sessões terminam sempre que a app reinicia.

## Estrutura

```
autoxpert_web/
├── app.py            # app Flask + rotas
├── extensions.py     # db = SQLAlchemy()  (evita importações circulares)
├── models.py         # Cliente, Viatura, Tecnico, Peca, OrdemTrabalho, LinhaOT, Fatura
├── seed.py           # dados de exemplo
├── static/css/       # style.css (cores iguais às da versão Tkinter)
├── templates/        # base.html (navbar + mensagens) e uma pasta por módulo
└── tests/            # testes unittest
```

Para acrescentar um módulo novo (exemplo: técnicos): criar a rota em `app.py`, o template
em `templates/tecnicos/lista.html` (com `{% extends "base.html" %}`) e a ligação na navbar de
`templates/base.html`.

## Testes

```bash
python3 -m unittest discover
```

Usam uma base de dados em memória; nunca tocam em `instance/autoxpert.db`.

## Trabalhar com Git

```bash
git checkout main && git pull
git checkout -b feature/o-meu-modulo
# ... trabalhar, testar ...
git add autoxpert_web
git commit -m "Descrição curta"
git push -u origin feature/o-meu-modulo     # e abrir o Pull Request (nunca push direto para a main)
```
