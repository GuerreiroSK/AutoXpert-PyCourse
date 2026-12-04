# models.py — tabelas da app AutoXpert (versão web).
# São as mesmas entidades da versão Tkinter (autoXpert/db/schema.sql), para o grupo
# trabalhar com os mesmos nomes. Cada elemento acrescenta aqui o que precisar.
from datetime import date, datetime

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db


# UserMixin dá ao modelo os métodos que o Flask-Login precisa:
# is_authenticated, is_active, is_anonymous e get_id().
class Utilizador(UserMixin, db.Model):
    __tablename__ = "utilizadores"
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(254), unique=True, nullable=False)
    # Nunca se guarda a password: só o hash (com "sal" aleatório incluído)
    password_hash = db.Column(db.String(256), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<Utilizador {self.email}>"


class Cliente(db.Model):
    __tablename__ = "clientes"
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    nif = db.Column(db.String(9), unique=True)
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(254))
    morada = db.Column(db.String(250))
    data_registo = db.Column(db.Date, default=date.today, nullable=False)

    # Um cliente tem várias viaturas. "cliente" fica disponível em cada Viatura.
    viaturas = db.relationship("Viatura", backref="cliente", lazy=True)

    def __repr__(self):
        return f"<Cliente {self.id}: {self.nome}>"


class Viatura(db.Model):
    __tablename__ = "viaturas"
    id = db.Column(db.Integer, primary_key=True)
    matricula = db.Column(db.String(10), unique=True, nullable=False)
    marca = db.Column(db.String(50), nullable=False)
    modelo = db.Column(db.String(50), nullable=False)
    ano = db.Column(db.Integer)
    cor = db.Column(db.String(30))
    km_entrada = db.Column(db.Integer, default=0, nullable=False)
    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=False)
    # Nome do ficheiro da foto (ex.: "3f2a...c1.jpg") dentro de UPLOAD_FOLDER.
    # Guarda-se só o nome, não o caminho completo, para a pasta poder mudar de sítio.
    foto_viatura = db.Column(db.String(255), nullable=True)
    # Nome do ficheiro da fotografia depois da reparação.
    foto_depois = db.Column(db.String(255), nullable=True)

    ordens = db.relationship("OrdemTrabalho", backref="viatura", lazy=True)

    def __repr__(self):
        return f"<Viatura {self.matricula}>"


class Tecnico(db.Model):
    __tablename__ = "tecnicos"
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    especialidade = db.Column(db.String(100))
    custo_hora = db.Column(db.Float, default=0, nullable=False)
    ativo = db.Column(db.Boolean, default=True, nullable=False)

    ordens = db.relationship("OrdemTrabalho", backref="tecnico", lazy=True)

    def __repr__(self):
        return f"<Tecnico {self.id}: {self.nome}>"


class Peca(db.Model):
    __tablename__ = "pecas"
    id = db.Column(db.Integer, primary_key=True)
    referencia = db.Column(db.String(50), unique=True, nullable=False)
    nome = db.Column(db.String(150), nullable=False)
    stock_atual = db.Column(db.Integer, default=0, nullable=False)
    stock_minimo = db.Column(db.Integer, default=0, nullable=False)
    preco_compra = db.Column(db.Float, nullable=False)
    preco_venda = db.Column(db.Float, nullable=False)
    fornecedor = db.Column(db.String(150))

    def __repr__(self):
        return f"<Peca {self.referencia}>"


class OrdemTrabalho(db.Model):
    __tablename__ = "ordens_trabalho"
    id = db.Column(db.Integer, primary_key=True)
    viatura_id = db.Column(db.Integer, db.ForeignKey("viaturas.id"), nullable=False)
    tecnico_id = db.Column(db.Integer, db.ForeignKey("tecnicos.id"), nullable=False)
    data_entrada = db.Column(db.Date, default=date.today, nullable=False)
    data_prev_saida = db.Column(db.Date, nullable=False)
    data_saida_real = db.Column(db.Date)
    estado = db.Column(db.String(30), default="Pendente", nullable=False)
    descricao_avaria = db.Column(db.Text, nullable=False)
    custo_total = db.Column(db.Float, default=0, nullable=False)

    linhas = db.relationship("LinhaOT", backref="ordem", lazy=True,
                             cascade="all, delete-orphan")
    fatura = db.relationship("Fatura", backref="ordem", uselist=False)

    def __repr__(self):
        return f"<OrdemTrabalho {self.id} [{self.estado}]>"


class LinhaOT(db.Model):
    __tablename__ = "linhas_ot"
    id = db.Column(db.Integer, primary_key=True)
    ot_id = db.Column(db.Integer, db.ForeignKey("ordens_trabalho.id"), nullable=False)
    tipo = db.Column(db.String(10), nullable=False)  # "mao_obra" ou "peca"
    descricao = db.Column(db.String(250), nullable=False)
    quantidade = db.Column(db.Float, nullable=False)
    horas_trabalhadas = db.Column(db.Float)
    preco_unitario = db.Column(db.Float, nullable=False)
    peca_id = db.Column(db.Integer, db.ForeignKey("pecas.id"))


class Fatura(db.Model):
    __tablename__ = "faturas"
    id = db.Column(db.Integer, primary_key=True)
    ot_id = db.Column(db.Integer, db.ForeignKey("ordens_trabalho.id"),
                      unique=True, nullable=False)
    data_emissao = db.Column(db.Date, default=date.today, nullable=False)
    valor_total = db.Column(db.Float, nullable=False)
    pago = db.Column(db.Boolean, default=False, nullable=False)
    data_pagamento = db.Column(db.Date)
    metodo_pagamento = db.Column(db.String(30))

class Servico(db.Model):
    __tablename__ = "servicos"

    id = db.Column(db.Integer, primary_key=True)
    descricao = db.Column(db.String(300), nullable=False)
    custo = db.Column(db.Float, default=0.0, nullable=False)
    estado = db.Column(db.String(50), default="pendente", nullable=False)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Servico {self.id}: {self.descricao}>"


class Orcamento(db.Model):
    __tablename__ = "orcamentos"
    # Estados possíveis (o enunciado da Sessão 6 usa estes três)
    ESTADOS = ("Aprovado", "Pendente", "Rejeitado")

    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=False)
    descricao = db.Column(db.String(250), nullable=False)
    data = db.Column(db.Date, default=date.today, nullable=False)
    estado = db.Column(db.String(20), default="Pendente", nullable=False)
    total = db.Column(db.Float, default=0, nullable=False)

    # Um cliente tem vários orçamentos. "cliente" fica disponível em cada Orcamento.
    cliente = db.relationship("Cliente", backref="orcamentos")

    def __repr__(self):
        return f"<Orcamento {self.id} [{self.estado}] {self.total}>"

    def to_dict(self):
        return {
            "id": self.id,
            "cliente_id": self.cliente_id,
            "descricao": self.descricao,
            "data": self.data.isoformat() if self.data else None,
            "estado": self.estado,
            "total": self.total,
        }
