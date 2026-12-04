# app.py — aplicação Flask do AutoXpert (gestão de oficina).
# Arrancar (na pasta autoxpert_web/):  python3 app.py   ->  http://127.0.0.1:5000
import os
import secrets

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import (LoginManager, login_user, logout_user,
                         login_required, current_user)
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo

from extensions import db, migrate
from forms import OrcamentoForm, VeiculoForm
from uploads import guardar_foto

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

# Fotos das viaturas: ficam em static/uploads/viaturas/ (a pasta existe no Git só com
# um .gitkeep; as fotos em si estão no .gitignore). MAX_CONTENT_LENGTH faz o Flask
# recusar (erro 413) qualquer pedido com mais de 2 MB, antes de o ficheiro ser lido.
app.config["UPLOAD_FOLDER"] = os.path.join(app.static_folder, "uploads", "viaturas")
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

db.init_app(app)
migrate.init_app(app, db)

# Os modelos são importados DEPOIS de db.init_app (como nas aulas)
from models import (Cliente, Viatura, Tecnico, Peca,  # noqa: E402
                    OrdemTrabalho, Utilizador, Servico, Orcamento)
from api_orcamentos import orcamentos_api  # noqa: E402

app.register_blueprint(orcamentos_api)

# ── Flask-Login ────────────────────────────────────────
login_manager = LoginManager(app)
# Para onde vai quem tenta abrir uma página protegida sem ter sessão iniciada
login_manager.login_view = "auth_login"
login_manager.login_message = "Por favor inicie sessão."
login_manager.login_message_category = "warn"


@login_manager.user_loader
def load_user(user_id):
    # O Flask-Login guarda só o id na sessão e chama esta função a cada pedido
    return db.session.get(Utilizador, int(user_id))


# ── Formulários ────────────────────────────────────────
def limpar_espacos(valor):
    # Filtro dos campos de texto: tira os espaços do início e do fim ANTES de validar
    # (quem copia o email de outro sítio traz muitas vezes um espaço a mais)
    if valor is None:
        return valor
    return valor.strip()


# FlaskForm acrescenta proteção CSRF a cada formulário (campo escondido com token)
class RegistoForm(FlaskForm):
    nome = StringField("Nome", filters=[limpar_espacos],
                       validators=[DataRequired(message="O nome é obrigatório."),
                                   Length(min=2, max=150)])
    email = StringField("Email", filters=[limpar_espacos],
                        validators=[DataRequired(message="O email é obrigatório."),
                                    Email(message="Formato de email inválido."),
                                    Length(max=254)])
    password = PasswordField("Password", validators=[
        DataRequired(message="A password é obrigatória."),
        Length(min=8, max=128, message="A password deve ter entre 8 e 128 caracteres.")])
    confirmar = PasswordField("Confirmar password", validators=[
        DataRequired(message="Confirme a password."),
        EqualTo("password", message="As passwords não coincidem.")])
    submit = SubmitField("Registar")


class LoginForm(FlaskForm):
    email = StringField("Email", filters=[limpar_espacos],
                        validators=[DataRequired(message="O email é obrigatório."),
                                    Email(message="Formato de email inválido.")])
    password = PasswordField("Password", validators=[DataRequired(message="A password é obrigatória.")])
    lembrar = BooleanField("Manter sessão")
    submit = SubmitField("Entrar")


def destino_seguro(destino):
    """Só aceita caminhos desta própria app (ex.: /clientes).

    Porquê: o login pode voltar à página que o utilizador queria (?next=...). Sem esta
    verificação, alguém podia enviar um link /login?next=https://site-falso.pt e o
    utilizador, depois de entrar, era levado para um site falso."""
    if destino and destino.startswith("/") and not destino.startswith("//") \
            and "\\" not in destino:
        return destino
    return None


# ── Rotas de autenticação ──────────────────────────────
@app.route("/registo", methods=["GET", "POST"])
def auth_registo():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    form = RegistoForm()
    if form.validate_on_submit():
        # O email é guardado em minúsculas: "Ana@x.pt" e "ana@x.pt" são a mesma conta
        email = form.email.data.lower()
        if Utilizador.query.filter_by(email=email).first():
            flash("Email já registado.", "error")
            return redirect(url_for("auth_registo"))
        u = Utilizador(nome=form.nome.data, email=email)
        u.set_password(form.password.data)
        db.session.add(u)
        db.session.commit()
        login_user(u)
        flash(f"Bem-vindo, {u.nome}!", "success")
        return redirect(url_for("index"))
    return render_template("auth/registo.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def auth_login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    form = LoginForm()
    if form.validate_on_submit():
        u = Utilizador.query.filter_by(email=form.email.data.lower()).first()
        # A mesma mensagem para "email não existe" e "password errada", para não
        # revelar a quem tenta entrar que emails têm conta.
        if u is None or not u.check_password(form.password.data):
            flash("Email ou password incorretos.", "error")
            # PRG: o POST termina sempre num redirect; a mensagem aparece no GET seguinte.
            destino = destino_seguro(request.args.get("next"))
            return redirect(url_for("auth_login", next=destino) if destino
                            else url_for("auth_login"))
        login_user(u, remember=form.lembrar.data)
        flash(f"Bem-vindo de volta, {u.nome}!", "success")
        # Extra: depois do login vai para o painel (ou para a página que queria abrir)
        destino = destino_seguro(request.args.get("next"))
        return redirect(destino or url_for("index"))
    return render_template("auth/login.html", form=form)


@app.route("/logout")
@login_required
def auth_logout():
    logout_user()
    flash("Sessão terminada.", "info")
    return redirect(url_for("auth_login"))


# ── Rotas da aplicação (protegidas: só com sessão iniciada) ──
@app.route("/")
@login_required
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
@login_required
def clientes_lista():
    clientes = Cliente.query.order_by(Cliente.nome).all()
    return render_template("clientes/lista.html", clientes=clientes)


@app.route("/viaturas")
@login_required
def viaturas_lista():
    viaturas = Viatura.query.order_by(Viatura.matricula).all()
    return render_template("viaturas/lista.html", viaturas=viaturas)

@app.route("/viaturas/<int:viatura_id>")
@login_required
def viaturas_detalhe(viatura_id):
    viatura = db.get_or_404(Viatura, viatura_id)
    return render_template("viaturas/detalhe.html", viatura=viatura)

@app.route("/veiculos/novo", methods=["GET", "POST"])
@login_required
def veiculos_novo():
    """Mostra e processa o formulário de registo de uma viatura de cliente."""
    form = VeiculoForm()
    clientes = Cliente.query.order_by(Cliente.nome).all()
    form.cliente_id.choices = [(cliente.id, cliente.nome) for cliente in clientes]

    if form.validate_on_submit():
        # A matrícula é única na base de dados; verificamos antes de tentar guardar.
        matricula = form.matricula.data.upper()
        if Viatura.query.filter_by(matricula=matricula).first():
            form.matricula.errors.append("Já existe uma viatura com esta matrícula.")
            return render_template("veiculos/novo.html", form=form)

        nome_foto_antes = guardar_foto(form.foto.data)
        nome_foto_depois = guardar_foto(form.foto_depois.data)

        nova_viatura = Viatura(
            matricula=matricula,
            marca=form.marca.data,
            modelo=form.modelo.data,
            ano=form.ano.data,
            km_entrada=form.km_entrada.data,
            cliente_id=form.cliente_id.data,
            foto_viatura=nome_foto_antes,
            foto_depois=nome_foto_depois,
        )

        db.session.add(nova_viatura)
        db.session.commit()
        flash("Registo de veículo de cliente adicionado com sucesso!", "success")
        return redirect(url_for("viaturas_lista"))

    return render_template("veiculos/novo.html", form=form)


@app.route("/servicos")
@login_required
def servicos_lista():
    servicos = Servico.query.order_by(Servico.criado_em.desc()).all()
    return render_template("servicos/lista.html", servicos=servicos)

@app.route("/servicos/novo", methods=["GET", "POST"])
@login_required
def servico_novo():
    if request.method == "POST":
        descricao = request.form.get("descricao", "").strip()
        custo = request.form.get("custo", type=float)
        estado = request.form.get("estado", "pendente").strip()

        if not descricao:
            flash("A descrição é obrigatória.", "error")
            return redirect(url_for("servico_novo"))

        if custo is None or custo < 0:
            flash("O custo deve ser um valor igual ou superior a zero.", "error")
            return redirect(url_for("servico_novo"))

        servico = Servico(
            descricao=descricao,
            custo=custo,
            estado=estado or "pendente"
        )

        db.session.add(servico)
        db.session.commit()

        flash("Serviço adicionado com sucesso.", "success")
        return redirect(url_for("servicos_lista"))

    return render_template("servicos/novo.html")


@app.route("/orcamentos")
@login_required
def orcamentos_lista():
    # Filtro por estado: /orcamentos?estado=Pendente. Qualquer valor que não seja um
    # estado conhecido é ignorado (mostra todos), em vez de dar erro.
    estado = request.args.get("estado", "")
    if estado not in Orcamento.ESTADOS:
        estado = None
    consulta = Orcamento.query
    if estado:
        consulta = consulta.filter_by(estado=estado)
    pagina = request.args.get("pagina", 1, type=int)
    paginacao = consulta.order_by(
        Orcamento.data.desc(), Orcamento.id.desc()
    ).paginate(page=pagina, per_page=8, error_out=False)
    orcamentos = paginacao.items
    # Soma dos orçamentos que estão a ser mostrados (respeita o filtro)
    total_geral = consulta.with_entities(
        db.func.coalesce(db.func.sum(Orcamento.total), 0)
    ).scalar()
    return render_template("orcamentos/lista.html", orcamentos=orcamentos,
                           paginacao=paginacao,
                           total_geral=total_geral, estados=Orcamento.ESTADOS,
                           estado_filtro=estado)

@app.route("/orcamentos/novo", methods=["GET", "POST"])
@login_required
def orcamentos_novo():
    """Mostra e processa o formulário de criação de um orçamento."""
    form = OrcamentoForm()
    clientes = Cliente.query.order_by(Cliente.nome).all()
    form.cliente_id.choices = [(cliente.id, cliente.nome) for cliente in clientes]

    if form.validate_on_submit():
        orcamento = Orcamento(
            cliente_id=form.cliente_id.data,
            descricao=form.descricao.data,
            estado=form.estado.data,
            total=form.total.data,
        )
        db.session.add(orcamento)
        db.session.commit()
        flash("Orçamento criado com sucesso!", "success")
        return redirect(url_for("orcamentos_lista"))

    return render_template("orcamentos/novo.html", form=form)


# ── Páginas de erro ────────────────────────────────────
@app.errorhandler(403)
def proibido(erro):
    return render_template("403.html"), 403


@app.errorhandler(413)
def ficheiro_grande_demais(erro):
    # Em vez de uma página de erro seca, volta à página anterior com uma mensagem
    flash("O ficheiro é demasiado grande (máximo 2 MB).", "error")
    return redirect(request.referrer or url_for("index"))


@app.errorhandler(404)
def nao_encontrado(erro):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
