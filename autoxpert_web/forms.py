"""Formulários WTForms da aplicação web AutoXpert."""

from datetime import date

from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange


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
    cliente_id = SelectField(
        "Cliente", coerce=int,
        validators=[DataRequired(message="Selecione o cliente da viatura.")],
    )
    submit = SubmitField("Guardar")
