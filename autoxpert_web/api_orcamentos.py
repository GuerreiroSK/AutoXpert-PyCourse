from flask import Blueprint, jsonify, request

from extensions import db
from models import Orcamento


orcamentos_api = Blueprint(
    "orcamentos_api", __name__, url_prefix="/api/orcamentos"
)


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

    for campo in ("descricao", "valor", "estado"):
        if campo not in dados:
            return jsonify({"erro": f"Campo '{campo}' obrigatório"}), 422

    item = Orcamento(**{
        campo: dados[campo] for campo in ("descricao", "valor", "estado")
    })
    db.session.add(item)
    db.session.commit()
    return jsonify(item.to_dict()), 201

@orcamentos_api.route("/<int:id>", methods=["PUT"])
def actualizar(id):
    item = Orcamento.query.get_or_404(id)
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({"erro": "JSON inválido"}), 400

    for campo in ("descricao", "valor", "estado"):
        if campo in dados:
            setattr(item, campo, dados[campo])

    db.session.commit()
    return jsonify(item.to_dict()), 200

@orcamentos_api.route("/<int:id>", methods=["DELETE"])
def apagar(id):
    item = Orcamento.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    return "", 204
