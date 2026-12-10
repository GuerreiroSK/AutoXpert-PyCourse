# AutoXpert-PyCourse

Projeto de grupo (IEFP, Grupo 2) para a gestão de uma oficina automóvel, feito em **Python**.
O repositório tem duas versões independentes da mesma aplicação, mais a documentação UML.

## Estrutura

| Pasta | O que contém |
|---|---|
| [autoXpert/](./autoXpert/) | Versão **desktop** (Tkinter + SQLite), organizada em camadas view → controller → service → repository. |
| [autoxpert_web/](./autoxpert_web/) | Versão **web** (Flask + SQLAlchemy), com autenticação, orçamentos, viaturas com foto e API. |
| [docs/uml/](./docs/uml/) | Diagramas UML do projeto. |

Cada versão tem o seu próprio `README.md` com as instruções de instalação, arranque e testes:

- [README da versão desktop](./autoXpert/README.md)
- [README da versão web](./autoxpert_web/README.md)

## Diagramas UML

- [Diagrama de casos de uso](./docs/uml/diagrama_caso_uso.png)
- [Diagrama de atividade da OT](./docs/uml/diagrama_actividade_ot.png)
- [Diagrama de sequência — Criar OT](./docs/uml/diagrama_sequencia_ot.png)

## Arranque rápido

Versão desktop (na pasta `autoXpert/`):

```bash
python3 main.py
```

Versão web (na pasta `autoxpert_web/`):

```bash
pip install -r requirements.txt
python -m flask --app app db upgrade
python3 app.py                      # abre em http://127.0.0.1:5000
```

## Testes

Em cada versão, na respetiva pasta:

```bash
python3 -m unittest discover
```

## Trabalho em grupo (Git)

- Cada pessoa trabalha na sua branch (`feature/...`) criada a partir da `main`.
- Nunca se faz push direto para a `main`: junta-se por **Pull Request**.
- Antes de fazer commit, correr os testes.
- Não fazer commit de bases de dados (`*.db`), `__pycache__/` nem de relatórios gerados.
