"""Formulários WTForms da aplicação web AutoXpert."""

from datetime import date

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import FloatField, IntegerField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange


def limpar_espacos(valor):
    """Remove espaços no início e no fim dos campos de texto."""
    return valor.strip() if valor else valor


class VeiculoForm(FlaskForm):
    """Formulário para registar uma viatura associada a um cliente existente."""

    matricula = StringField(
        "Matrícula", filters=[limpar_espacos],
        validators=[
            DataRequired(message="A matrícula é obrigatória."),
            Length(min=6, max=10, message="A matrícula deve ter entre 6 e 10 caracteres."),
        ],
    )
    marca = StringField(
        "Marca", filters=[limpar_espacos],
        validators=[
            DataRequired(message="A marca é obrigatória."),
            Length(min=2, max=50, message="A marca deve ter pelo menos 2 caracteres."),
        ],
    )
    modelo = StringField(
        "Modelo", filters=[limpar_espacos],
        validators=[
            DataRequired(message="O modelo é obrigatório."),
            Length(min=2, max=50, message="O modelo deve ter pelo menos 2 caracteres."),
        ],
    )
    ano = IntegerField(
        "Ano", validators=[
            DataRequired(message="O ano é obrigatório."),
            NumberRange(min=1886, max=date.today().year + 1,
                        message="Introduza um ano válido."),
        ],
    )
    km_entrada = IntegerField(
        "Quilómetros atuais",
        default=0,
        validators=[
            InputRequired(message="Os quilómetros são obrigatórios."),
            NumberRange(min=0, message="Os quilómetros não podem ser negativos."),
        ],
    )
    cliente_id = SelectField(
        "Cliente", coerce=int,
        validators=[DataRequired(message="Selecione o cliente da viatura.")],
    )
    foto = FileField(
        "Fotografia antes da reparação",
        validators=[
            FileAllowed(
                ["jpg", "jpeg", "png", "webp"],
                "A fotografia deve estar em formato JPG, JPEG, PNG ou WEBP.",
                ),
            ],
    )
    foto_depois = FileField(
        "Fotografia depois da reparação",
        validators=[
            FileAllowed(
                ["jpg", "jpeg", "png", "webp"],
                "A fotografia deve estar em formato JPG, JPEG, PNG ou WEBP.",
            ),
        ],
    )
    submit = SubmitField("Guardar")


class OrcamentoForm(FlaskForm):
    """Formulário para criar um orçamento para um cliente existente."""

    cliente_id = SelectField(
        "Cliente", coerce=int,
        validators=[DataRequired(message="Selecione o cliente do orçamento.")],
    )
    descricao = StringField(
        "Descrição", filters=[limpar_espacos],
        validators=[
            DataRequired(message="A descrição é obrigatória."),
            Length(max=250, message="A descrição pode ter no máximo 250 caracteres."),
        ],
    )
    estado = SelectField(
        "Estado", default="Pendente",
        choices=[("Pendente", "Pendente"), ("Aprovado", "Aprovado"),
                 ("Rejeitado", "Rejeitado")],
    )
    total = FloatField(
        "Total (€)", validators=[
            InputRequired(message="O total é obrigatório."),
            NumberRange(min=0, message="O total não pode ser negativo."),
        ],
    )
    submit = SubmitField("Guardar")
