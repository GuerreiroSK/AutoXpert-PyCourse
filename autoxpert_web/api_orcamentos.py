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
