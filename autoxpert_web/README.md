# AutoXpert web (Flask)

Versão web do AutoXpert, feita com Flask na UFCD 10789. É a **base comum do grupo**:
cada elemento cria a sua branch a partir da `main` e acrescenta o seu módulo.

A versão Tkinter continua na pasta `autoXpert/`; esta pasta (`autoxpert_web/`) é independente.

## Arrancar

Na pasta `autoxpert_web/`:

```bash
pip install -r requirements.txt     # (Ubuntu: usar um .venv, ou --break-system-packages)
python -m flask --app app db upgrade
python3 seed.py                     # opcional: dados de exemplo (clientes, viaturas, ...)
python3 app.py                      # abre em http://127.0.0.1:5000
```

- As migrações criam a base de dados em `instance/autoxpert.db` (não vai para o Git).
- **Não apagues a base de dados para atualizar modelos.** Quando alterares os modelos, cria uma migração:

```bash
python -m flask --app app db migrate -m "descrição da alteração"
python -m flask --app app db upgrade
```
- A chave que assina as sessões vem da variável de ambiente `AUTOXPERT_SECRET`
  (`export AUTOXPERT_SECRET="uma-frase-longa-e-secreta"`). Se não existir, é gerada uma
  aleatória em cada arranque, e as sessões terminam sempre que a app reinicia.

## Estrutura

```
autoxpert_web/
├── app.py            # app Flask + rotas
├── forms.py          # formulários WTForms (inclui VeiculoForm)
├── extensions.py     # db = SQLAlchemy(), migrate = Migrate()
├── models.py         # Utilizador, Cliente, Viatura, Tecnico, Peca, OrdemTrabalho, LinhaOT, Fatura
├── seed.py           # dados de exemplo
├── static/css/       # style.css (cores iguais às da versão Tkinter)
├── templates/        # base.html (navbar + mensagens) e uma pasta por módulo
├── templates/auth/   # login.html e registo.html
├── templates/orcamentos/  # lista.html + parciais (_tabela, _filtro, _estado_badge, _celula_total, _rodape)
├── migrations/       # histórico de migrações da base de dados
├── requirements.txt  # dependências do projeto
└── tests/            # testes unittest (test_base.py, test_auth.py)
```

Para acrescentar um módulo novo (exemplo: técnicos): criar a rota em `app.py`, o template
em `templates/tecnicos/lista.html` (com `{% extends "base.html" %}`) e a ligação na navbar de
`templates/base.html`.

## Autenticação (Flask-Login)

- `/registo` cria a conta e inicia a sessão; `/login` entra; `/logout` termina a sessão.
- As passwords são guardadas só como **hash** (`werkzeug.security`), nunca em texto.
- Rotas protegidas com `@login_required`: o painel (`/`), `/clientes` e `/viaturas`.
  Quem não tem sessão é enviado para `/login` e, depois de entrar, volta à página que queria.
- **Para proteger uma rota nova**, basta pôr `@login_required` por baixo de `@app.route(...)`:

```python
@app.route("/tecnicos")
@login_required
def tecnicos_lista():
    ...
```

- Nos templates, `current_user` é o utilizador da sessão (`current_user.nome`) e
  `current_user.is_authenticated` diz se há sessão iniciada.
- Os formulários usam `FlaskForm`, que já inclui proteção CSRF (`{{ form.hidden_tag() }}`).

- O registo de viaturas está disponível em `/veiculos/novo` e exige a seleção de um cliente
  já registado, porque a relação `Viatura.cliente_id` é obrigatória na base de dados.

- A listagem de orçamentos está em `/orcamentos` (aceita `?estado=Pendente`) e o formulário
  de criação em `/orcamentos/novo`.
- A API de orçamentos (`/api/orcamentos`: GET, POST, PUT, DELETE) exige sessão iniciada;
  sem sessão responde `401` com `{"erro": "Sessão não iniciada"}`.
- As fotos das viaturas ficam em `static/uploads/viaturas/` (não vão para o Git). Para
  guardar uma foto usa `guardar_foto()` de `uploads.py`: só aceita JPG, PNG e WEBP, dá-lhe
  um nome aleatório (UUID) e o limite é 2 MB. Na base de dados guarda-se só o nome
  (`Viatura.foto_viatura`).
- O layout usa Bootstrap 5 por CDN (ver `base.html`); o `style.css` só tem o que é nosso.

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
