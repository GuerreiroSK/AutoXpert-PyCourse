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
