import os
import unittest

os.environ["AUTOXPERT_DB"] = "sqlite:///:memory:"

from app import app, db
from models import Cliente, Orcamento, Utilizador


class TestePaginacaoOrcamentos(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.contexto = app.app_context()
        self.contexto.push()
        db.drop_all()
        db.create_all()

        cliente = Cliente(nome="Ana", nif="123456789")
        utilizador = Utilizador(nome="Rui", email="rui@exemplo.pt")
        utilizador.set_password("password123")
        db.session.add_all([cliente, utilizador])
        db.session.commit()

        for numero in range(1, 11):
            db.session.add(Orcamento(
                cliente_id=cliente.id,
                descricao=f"Orçamento {numero:02}",
                estado="Pendente",
                total=10.0,
            ))
        db.session.add(Orcamento(
            cliente_id=cliente.id,
            descricao="Orçamento aprovado",
            estado="Aprovado",
            total=75.0,
        ))
        db.session.commit()

        self.http = app.test_client()
        self.http.post("/login", data={
            "email": "rui@exemplo.pt",
            "password": "password123",
        })

    def tearDown(self):
        db.session.remove()
        self.contexto.pop()

    def test_primeira_pagina_mostra_oito_orcamentos(self):
        resposta = self.http.get("/orcamentos?estado=Pendente")
        html = resposta.get_data(as_text=True)

        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Orçamento 10", html)
        self.assertNotIn("Orçamento 01", html)
        self.assertIn("100.00 €", html)
        self.assertNotIn("Orçamento aprovado", html)
        self.assertEqual(
            sum(f"Orçamento {n:02}" in html for n in range(1, 11)), 8
        )
    def test_segunda_pagina_mantem_filtro_e_total(self):
        resposta = self.http.get("/orcamentos?estado=Pendente&pagina=2")
        html = resposta.get_data(as_text=True)

        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Orçamento 01", html)
        self.assertNotIn("Orçamento 10", html)
        self.assertIn("100.00 €", html)
        self.assertIn("estado=Pendente&amp;pagina=1", html)