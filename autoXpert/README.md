# AutoXpert 🚗🔧

Aplicação de gestão de uma oficina automóvel, feita em **Python** no projeto de grupo do curso IEFP (UFCD 10790, Grupo 2).

É um programa de **ambiente de trabalho** (janelas Tkinter) com os dados guardados numa base de dados **SQLite**.

## O que faz

| Módulo | O que permite |
|---|---|
| Clientes | registar, editar, eliminar e listar clientes |
| Viaturas | registar, procurar por matrícula, atualizar, eliminar e ver o histórico de OTs |
| Técnicos | registar, editar, eliminar e listar (com filtro "apenas ativos") |
| Peças | catálogo, stock, receção de material, ajuste de stock e alerta de stock baixo |
| Ordens de trabalho (OT) | criar OT, atribuir técnico, mudar de estado, linhas de mão de obra e de peças, custo total, pesquisas |
| Faturação | gerar fatura a partir de uma OT, marcar como paga, relatório mensal em Excel |
| Pesquisa | todas as listagens têm uma barra **"Pesquisar:"** que filtra à medida que se escreve (sem distinguir maiúsculas nem acentos) e um botão **Limpar** |
| Registo de alterações | consultar as alterações às OTs (o estado e o técnico ficam gravados automaticamente) |

## Como correr

### 1. Requisitos

- **Python 3.12** ou superior
- **Tkinter** (as janelas), **openpyxl** (o relatório em Excel), **bcrypt** (hash das palavras-passe) e **PyJWT** (tokens de sessão)

No Ubuntu/Debian:

```bash
sudo apt install python3-tk python3-openpyxl
```

Noutros sistemas, o Tkinter já vem com o Python; o `openpyxl` instala-se com `pip install -r requirements.txt`.

### 2. Arrancar

Abrir um terminal **dentro da pasta `autoXpert/`** (a que tem o `main.py`) e correr:

```bash
python3 main.py
```

Na primeira execução, a aplicação pede a criação da primeira conta de administrador. Nas execuções seguintes, pede o utilizador e a palavra-passe antes de abrir o **menu principal**, com um botão por módulo. A base de dados (`db/autoxpert.db`) é criada sozinha na primeira vez, a partir de `db/schema.sql`. Para começar do zero, basta apagar esse ficheiro. **Se o schema mudar** (como aconteceu com `km_entrada`), apagar o `autoxpert.db` antigo para ser criado outra vez.

### 3. Primeiro uso (ordem recomendada)

Os dados dependem uns dos outros, por isso o caminho natural é:

1. **Clientes** → registar um cliente.
2. **Viaturas** → registar uma viatura (o cliente escolhe-se numa lista).
3. **Técnicos** → registar pelo menos um técnico (toda a OT tem técnico).
4. **Peças** → registar peças (para as linhas de tipo peça).
5. **Ordens de trabalho** → criar a OT, juntar linhas e ir mudando o estado.
6. **Faturação** → gerar a fatura da OT e marcá-la como paga.

O relatório mensal fica gravado em `docs/Faturacao_AAAA_MM.xlsx`.

## Regras das ordens de trabalho

- Cada OT tem de ter **viatura** e **técnico** que existam.
- Estados: `Pendente`, `Em Curso`, `Aguarda Peça`, `Concluída` e `Entregue`.
- Só se pode **entregar** uma OT que esteja `Concluída`; uma OT entregue já não pode ser alterada.
- O **custo total** é recalculado sempre que se junta ou remove uma linha.
- Linhas `mao_obra` não têm peça; linhas `peca` têm de indicar a peça.
- Cada OT só pode ter **uma fatura**, e só se fatura uma OT que tenha linhas.

## Como o código está organizado

O programa está dividido em camadas. Cada camada só fala com a seguinte:

```
view  →  controller  →  service  →  repository  →  SQLite
```

| Camada | Responsabilidade |
|---|---|
| **model** | classes com os dados (`Cliente`, `Viatura`, `OrdemTrabalho`, ...) |
| **view** | desenha as janelas e recolhe o que o utilizador escreve (sem SQL, sem regras) |
| **controller** | converte o texto das janelas nos tipos certos e chama o service |
| **service** | regras de negócio e validações |
| **repository** | **único** sítio com SQL; recebe a ligação à base de dados no construtor |

```
autoXpert/
├── main.py              # liga todas as camadas e abre o menu principal
├── requirements.txt     # bibliotecas externas (openpyxl)
├── db/
│   ├── connection.py    # get_connection() e inicializar_bd()
│   └── schema.sql       # tabelas
├── docs/                # relatórios Excel gerados
├── src/
│   ├── models/          # <entidade>_model.py
│   ├── repositories/    # <entidade>_repository.py
│   ├── services/        # <entidade>_service.py (+ validacao.py)
│   ├── controllers/     # <entidade>_controller.py (+ conversoes.py)
│   └── views/           # <entidade>_view.py (+ estilo.py: aspeto e avisos comuns)
└── tests/
    ├── cliente_testes/  ├── viatura_testes/  ├── tecnico_testes/  ├── peca_testes/
    ├── ot_testes/       ├── linha_ot_testes/ ├── fatura_testes/   ├── log_alteracao_testes/
    └── bd_testes/       # base de dados em memória usada nos testes
```

### Tema visual

O ficheiro `src/views/tema.py` disponibiliza `aplicar_tema(root)`, com uma
paleta navy e branco, fundo cinzento claro e fontes uniformes para botões,
campos, tabelas, frames e labels. Os cabeçalhos usam fonte maior (14 pt).
As tabelas têm cabeçalhos navy e alternam o fundo das linhas para facilitar
a leitura.
Para o ativar, chamar a função depois de criar `root = tk.Tk()`, antes de
construir as vistas:

```python
from src.views.tema import aplicar_tema

aplicar_tema(root)
```

O arranque em `main.py` já chama esta função. As janelas `Toplevel` partilham
o estilo ttk da janela principal e recebem o mesmo fundo.

- Tema base `clam`, que permite personalizar os estilos ttk.
- `TButton`: fundo azul navy `#1A3A5C`, texto branco e fonte **Calibri 10 bold**.
- `Perigo.TButton`: fundo vermelho para eliminar registos ou remover linhas,
  com a mesma fonte e texto branco.
- `Menu.TButton` e `Menu.Perigo.TButton`: mantêm as cores e a fonte dos
  respetivos estilos, com mais espaço interior para os menus.

Exemplo de botão de perigo:

```python
ttk.Button(pai, text="Eliminar", style="Perigo.TButton", command=eliminar)
```

### Convenções do grupo

- **Nomes de ficheiros:** `<entidade>_<camada>.py`, por exemplo `peca_service.py`. As entidades são `cliente`, `viatura`, `tecnico`, `peca`, `ot`, `linha_ot`, `fatura` e `log_alteracao_ot`.
- **Repositórios:** todos são classes que recebem a `conexao` no construtor e devolvem objetos do model. Métodos com os mesmos nomes em todos: `inserir`, `obter_por_id`, `listar_todos`, `atualizar` e `eliminar` (mais os específicos de cada um, como `listar_por_ot`).
- **Pesquisa nas listagens:** usar sempre a classe `PesquisaTabela` de `estilo.py` (barra + filtro em tempo real). A view entrega-lhe a lista completa com `definir_linhas(...)` e ela trata do resto; não inserir linhas na tabela diretamente.
- **Erros nas views:** as regras levantam `ValueError`; a view mostra-os sempre através de `estilo.py` (uma caixa de aviso), nunca com `messagebox` diretamente.
- **Código:** só o que demos no curso (sem `lambda`, `dataclass`, anotações de tipos, `*args`...).

## Sessão e perfis (JWT + RBAC)

- Ao iniciar sessão, `criar_token(login, perfil)` (em `src/auth.py`) emite um token JWT
  assinado com HS256 que **expira ao fim de 8 horas**.
- `validar_token(token)` verifica a assinatura, a expiração e o emissor. Se o token for
  inválido ou tiver expirado, levanta uma exceção do PyJWT, que o `src/rbac.py` converte em
  `PermissionError`.
- Cada operação restrita dos controllers usa o decorador `@require_perfil(...)`, que valida
  o token antes de executar o método.

| Área | Administrador | Rececionista | Técnico |
|---|---|---|---|
| Clientes | sim | sim | **não** |
| Faturas (gerir) | sim | sim | **não** |
| Relatório mensal de faturação | sim | **não** | **não** |
| Técnicos | sim | **não** | **não** |

A chave que assina os tokens vem da variável de ambiente `AUTOXPERT_SECRET`. Se não existir,
é gerada uma aleatória em cada arranque e as sessões terminam quando o programa fecha.

## Log de alterações — Auditoria segura (Lab 2)

Antes de abrir o AutoXpert, configure no ambiente do laboratório
`AUTOXPERT_JWT_TOKEN` com um JWT **já emitido** e `AUTOXPERT_JWT_SECRET`
com a chave correspondente. Não guarde estes valores no código ou no Git.
O AutoXpert não cria contas nem emite tokens.

O [validador](./src/auth.py) verifica a assinatura `HS256` e a expiração.
O histórico obtém o autor exclusivamente do `sub` validado, tanto nos
registos manuais como nas mudanças de estado ou de técnico. Sem um token
válido, estas escritas são recusadas; a consulta continua disponível.

Ao iniciar, a aplicação acrescenta a coluna `autor` à base existente, se
necessário. Os registos antigos mantêm-se e mostram «Desconhecido».
Esta regra protege a atribuição do autor pela aplicação, não o ficheiro
SQLite contra escrita direta.

Para verificar o Lab 2 sem tocar na base de dados real, execute:

```powershell
.\.venv\Scripts\python.exe -m unittest -v tests.ot_testes.test_ot_service_integracao
```

O teste usa um token com chave temporária e SQLite em memória. Verifica
que um autor enviado pela interface é ignorado, que o `sub` fica gravado
nos registos manuais e automáticos e que um token inválido impede a escrita.

## Testes

Na pasta `autoXpert/`:

```bash
python3 -m unittest discover -v
```

- Os testes ficam em `tests/<entidade>_testes/`, com o nome `test_<entidade>_<camada>.py`.
- **services:** repositório simulado com `MagicMock` (sem base de dados).
- **repositories e `*_integracao`:** base de dados SQLite em memória, criada a partir de `db/schema.sql` (nunca tocam em `autoxpert.db`).
- Os testes das **views** abrem janelas reais, por isso precisam de ecrã. Num computador normal funciona; num servidor sem ecrã usar `xvfb-run -a python3 -m unittest discover`.

## Trabalho em grupo (Git)

- Cada pessoa trabalha no seu branch (`feature/...`) e junta à `main` por **Pull Request**.
- Antes de começar: `git fetch origin` e `git merge origin/main` para trazer o trabalho dos colegas.
- Antes de fazer commit, correr os testes.
- O `.gitignore` já ignora `__pycache__/`, `*.db` e os relatórios Excel: não fazer commit disso.
