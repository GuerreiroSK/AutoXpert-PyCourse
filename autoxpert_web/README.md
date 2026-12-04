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

## Sessão 7 — Flash Messages e PRG (Pessoa D)

### Flash Messages

O `templates/base.html` apresenta as mensagens flash em todas as páginas. As categorias
são convertidas para as classes de alerta do Bootstrap 5:

| Categoria Flask | Classe Bootstrap |
| --- | --- |
| `success` | `alert-success` |
| `error` | `alert-danger` |
| `warn` | `alert-warning` |
| `info` | `alert-info` |
| `danger` | `alert-danger` |

Todos os alertas incluem o botão de fechar (`btn-close` e `data-bs-dismiss="alert"`).

### Padrão Post/Redirect/Get (PRG)

Nas operações de registo, login, criação de serviços, orçamentos e viaturas, um POST
válido é concluído com um redirect. As mensagens flash são apresentadas no GET seguinte.
Assim, atualizar a página de destino não volta a enviar o formulário nem cria registos
repetidos. Os dados inválidos continuam a ser apresentados no formulário para correção,
sem serem guardados na base de dados.

### Testes da Pessoa D

Executar na pasta `autoxpert_web/`:

```bash
python -m unittest tests.test_prg_flash -v
```

O ficheiro `tests/test_prg_flash.py` verifica o mapeamento e fecho dos alertas, os redirects
depois de POST, a apresentação das mensagens no GET seguinte e a manutenção da contagem
da base de dados quando o GET é repetido.

### Guião da demonstração final

Preparação antes da apresentação:

1. Arrancar a aplicação seguindo as instruções da secção **Arrancar**.
2. Confirmar que existem pelo menos 9 orçamentos de teste, para ser possível demonstrar
   mais do que uma página (a paginação usa 8 registos por página).
3. Confirmar que existe pelo menos uma viatura com uma fotografia carregada.
4. Ter uma conta de utilizador disponível para iniciar sessão.

Demonstração, pela ordem sugerida:

1. **Flash Messages:** provocar uma operação com sucesso e mostrar o alerta verde; mostrar
   também uma mensagem de validação/erro e fechar um alerta no botão `x`.
2. **PRG no registo/login:** submeter um registo ou iniciar sessão e mostrar que o POST
   responde com redirect (302) e que a mensagem aparece na página carregada a seguir.
3. **PRG nos serviços:** criar um serviço, atualizar a página da listagem e confirmar que
   continua a existir apenas um registo criado.
4. **PRG nos orçamentos:** criar um orçamento e repetir o GET da listagem; confirmar que a
   contagem não aumenta.
5. **PRG nas viaturas:** criar uma viatura, repetir o GET da listagem e confirmar que não
   é criada uma segunda viatura com a mesma submissão.
6. **Filtro e paginação de orçamentos:** abrir `/orcamentos`, escolher um estado no filtro,
   avançar para a página seguinte e confirmar que o estado selecionado permanece na URL
   (por exemplo, `?estado=Pendente&pagina=2`). Mostrar que existem mais de 8 orçamentos.
7. **Fotografia da viatura:** abrir o detalhe de uma viatura e apresentar a fotografia.

Nota: os pontos 6 e 7 usam o filtro/paginação e a foto das viaturas, feitos pelas outras
partes do grupo e já integrados no `main`. A Pessoa D não altera esses módulos; o guião
inclui-os porque fazem parte da demonstração global do enunciado da Sessão 7. Para ter
mais de 8 orçamentos, corre `python3 seed.py` (cria 11).
