from datetime import date

from flask import Blueprint, jsonify, request
from flask_login import current_user

from extensions import db
from models import Cliente, Orcamento


orcamentos_api = Blueprint(
    "orcamentos_api", __name__, url_prefix="/api/orcamentos"
)

@orcamentos_api.before_request
def exigir_sessao():
    # Corre antes de TODAS as rotas deste blueprint, por isso a proteção fica num só
    # sítio (e uma rota nova, acrescentada depois, já nasce protegida).
    # Numa API devolvemos 401 em JSON, em vez de redirecionar para a página de login
    # como o @login_required faria (quem chama a API não é um browser a navegar).
    if not current_user.is_authenticated:
        return jsonify({"erro": "Sessão não iniciada"}), 401


CAMPOS = ("cliente_id", "descricao", "estado", "total", "data")
OBRIGATORIOS = ("cliente_id", "descricao", "estado", "total")


def validar(dados):
    if "cliente_id" in dados and db.session.get(Cliente, dados["cliente_id"]) is None:
        return "Cliente não encontrado"
    if "estado" in dados and dados["estado"] not in Orcamento.ESTADOS:
        return "Estado inválido"
    if "total" in dados:
        total = dados["total"]
        if isinstance(total, bool) or not isinstance(total, (int, float)):
            return "Total inválido"
    if "data" in dados:
        try:
            dados["data"] = date.fromisoformat(dados["data"])
        except (TypeError, ValueError):
            return "Data inválida (use AAAA-MM-DD)"
    return None


@orcamentos_api.route("", methods=["GET"])
def listar():
    items = Orcamento.query.all()
    return jsonify([item.to_dict() for item in items]), 200


@orcamentos_api.route("/<int:id>", methods=["GET"])
def detalhe(id):
    item = Orcamento.query.get_or_404(id)
    return jsonify(item.to_dict()), 200

@orcamentos_api.route("", methods=["POST"])
def criar():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "JSON inválido"}), 400

    for campo in OBRIGATORIOS:
        if campo not in dados:
            return jsonify({"erro": f"Campo '{campo}' obrigatório"}), 422

    campos = {campo: dados[campo] for campo in CAMPOS if campo in dados}
    erro = validar(campos)
    if erro:
        return jsonify({"erro": erro}), 422

    item = Orcamento(**campos)
    db.session.add(item)
    db.session.commit()
    return jsonify(item.to_dict()), 201

@orcamentos_api.route("/<int:id>", methods=["PUT"])
def actualizar(id):
    item = Orcamento.query.get_or_404(id)
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({"erro": "JSON inválido"}), 400

    campos = {campo: dados[campo] for campo in CAMPOS if campo in dados}
    erro = validar(campos)
    if erro:
        return jsonify({"erro": erro}), 422

    for campo, valor in campos.items():
        setattr(item, campo, valor)

    db.session.commit()
    return jsonify(item.to_dict()), 200

@orcamentos_api.route("/<int:id>", methods=["DELETE"])
def apagar(id):
    item = Orcamento.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    return "", 204
