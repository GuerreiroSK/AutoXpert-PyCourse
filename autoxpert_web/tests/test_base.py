import os
import unittest

# A base de dados dos testes é em memória: nunca toca em instance/autoxpert.db.
# Tem de ser definida ANTES de importar a app.
os.environ["AUTOXPERT_DB"] = "sqlite:///:memory:"

from app import app, db  # noqa: E402
from models import Cliente, Viatura, Utilizador  # noqa: E402


class TesteBase(unittest.TestCase):
    # Testa a app base (páginas e modelos). Cada teste começa com tabelas vazias.

    def setUp(self):
        app.config["TESTING"] = True
        self.cliente_http = app.test_client()
        with app.app_context():
            db.drop_all()
            db.create_all()
            utilizador = Utilizador(nome="Teste", email="teste@exemplo.pt")
            utilizador.set_password("password-de-teste")
            db.session.add(utilizador)
            db.session.commit()
            id_utilizador = utilizador.id
            ana = Cliente(nome="Ana Ferreira", nif="123456789")
            db.session.add(ana)
            db.session.flush()
            db.session.add(Viatura(matricula="AA-11-BB", marca="Renault",
                                   modelo="Clio", cliente_id=ana.id))
            db.session.commit()
        # As páginas são protegidas: simulamos um utilizador com a sessão já iniciada
        # (o fluxo de login em si é testado em test_auth.py)
        with self.cliente_http.session_transaction() as sessao:
            sessao["_user_id"] = str(id_utilizador)
            sessao["_fresh"] = True

    def test_painel_mostra_contagens(self):
        resposta = self.cliente_http.get("/")
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Painel", resposta.get_data(as_text=True))

    def test_lista_de_clientes(self):
        html = self.cliente_http.get("/clientes").get_data(as_text=True)
        self.assertIn("Ana Ferreira", html)

    def test_lista_de_viaturas_mostra_o_dono(self):
        html = self.cliente_http.get("/viaturas").get_data(as_text=True)
        self.assertIn("AA-11-BB", html)
        self.assertIn("Ana Ferreira", html)

    def test_pagina_inexistente_da_404(self):
        self.assertEqual(self.cliente_http.get("/nao-existe").status_code, 404)

    def test_matricula_repetida_e_recusada_pela_bd(self):
        from sqlalchemy.exc import IntegrityError
        with app.app_context():
            db.session.add(Viatura(matricula="AA-11-BB", marca="Opel",
                                   modelo="Corsa", cliente_id=1))
            with self.assertRaises(IntegrityError):
                db.session.commit()
            db.session.rollback()


if __name__ == "__main__":
    unittest.main()
