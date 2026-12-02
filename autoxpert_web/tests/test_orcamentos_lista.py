# Testes da base dos orçamentos (rota protegida, 3 estados, filtro).
# Cada pessoa acrescenta os seus em ficheiros próprios (ex.: test_orcamentos.py).
import os
import unittest

os.environ["AUTOXPERT_DB"] = "sqlite:///:memory:"

from app import app, db  # noqa: E402
from models import Cliente, Orcamento, Utilizador  # noqa: E402


class TesteListaOrcamentos(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.ctx = app.app_context()
        self.ctx.push()
        db.drop_all()
        db.create_all()
        cliente = Cliente(nome="Ana Ferreira", nif="123456789")
        utilizador = Utilizador(nome="Rui", email="rui@exemplo.pt")
        utilizador.set_password("password123")
        db.session.add_all([cliente, utilizador])
        db.session.commit()
        for descricao, estado, total in [("Revisão", "Aprovado", 100.0),
                                         ("Travões", "Pendente", 50.5),
                                         ("Correia", "Rejeitado", 300.0)]:
            db.session.add(Orcamento(cliente_id=cliente.id, descricao=descricao,
                                     estado=estado, total=total))
        db.session.commit()
        self.cliente = app.test_client()

    def tearDown(self):
        db.session.remove()
        self.ctx.pop()

    def entrar(self):
        self.cliente.post("/login", data={"email": "rui@exemplo.pt",
                                          "password": "password123"})

    def test_sem_sessao_vai_para_o_login(self):
        resposta = self.cliente.get("/orcamentos")
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/login", resposta.headers["Location"])

    def test_mostra_os_tres_estados(self):
        self.entrar()
        html = self.cliente.get("/orcamentos").get_data(as_text=True)
        for texto in ("Revisão", "Travões", "Correia", "Aprovado", "Pendente", "Rejeitado"):
            self.assertIn(texto, html)

    def test_usa_bootstrap_card_e_table_responsive(self):
        self.entrar()
        html = self.cliente.get("/orcamentos").get_data(as_text=True)
        self.assertIn("bootstrap.min.css", html)
        self.assertIn("card-header", html)
        self.assertIn("table-responsive", html)

    def test_filtro_por_estado(self):
        self.entrar()
        html = self.cliente.get("/orcamentos?estado=Pendente").get_data(as_text=True)
        self.assertIn("Travões", html)
        self.assertNotIn("Correia", html)
        self.assertNotIn("Revisão", html)

    def test_estado_desconhecido_mostra_todos(self):
        self.entrar()
        html = self.cliente.get("/orcamentos?estado=xyz").get_data(as_text=True)
        self.assertIn("Correia", html)
        self.assertIn("Revisão", html)


if __name__ == "__main__":
    unittest.main()
