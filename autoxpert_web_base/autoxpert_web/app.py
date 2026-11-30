# app.py — aplicação Flask do AutoXpert (gestão de oficina).
# Arrancar (na pasta autoxpert_web/):  python3 app.py   ->  http://127.0.0.1:5000
import os
import secrets

from flask import Flask, render_template

from extensions import db

app = Flask(__name__)

# Chave que assina os cookies de sessão. Vem da variável de ambiente AUTOXPERT_SECRET.
# Se não existir geramos uma aleatória em cada arranque, em vez de escrever uma chave
# no código (o repositório é público no GitHub e qualquer pessoa a podia usar para
# forjar uma sessão). Consequência: ao reiniciar a app as sessões terminam.
app.config["SECRET_KEY"] = os.environ.get("AUTOXPERT_SECRET") or secrets.token_hex(32)

# SQLite: o ficheiro fica em instance/autoxpert.db (não vai para o Git).
# AUTOXPERT_DB permite trocar a base de dados (os testes usam uma em memória).
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("AUTOXPERT_DB",
                                                       "sqlite:///autoxpert.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# Os modelos são importados DEPOIS de db.init_app (como nas aulas)
from models import Cliente, Viatura, Tecnico, Peca, OrdemTrabalho  # noqa: E402


# ── Rotas ──────────────────────────────────────────────
@app.route("/")
def index():
    """Painel: resumo da oficina."""
    resumo = {
        "clientes": Cliente.query.count(),
        "viaturas": Viatura.query.count(),
        "tecnicos": Tecnico.query.count(),
        "pecas": Peca.query.count(),
        "ots_abertas": OrdemTrabalho.query.filter(
            OrdemTrabalho.estado != "Concluída").count(),
    }
    return render_template("index.html", resumo=resumo)


@app.route("/clientes")
def clientes_lista():
    clientes = Cliente.query.order_by(Cliente.nome).all()
    return render_template("clientes/lista.html", clientes=clientes)


@app.route("/viaturas")
def viaturas_lista():
    viaturas = Viatura.query.order_by(Viatura.matricula).all()
    return render_template("viaturas/lista.html", viaturas=viaturas)


# ── Páginas de erro ────────────────────────────────────
@app.errorhandler(403)
def proibido(erro):
    return render_template("403.html"), 403


@app.errorhandler(404)
def nao_encontrado(erro):
    return render_template("404.html"), 404


# Cria as tabelas que ainda não existem (não apaga nada). Se mudares as colunas de
# um modelo, apaga instance/autoxpert.db para ser criado outra vez com o formato novo.
with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)
