"""Testes da Pessoa C: estados, totais e proteção da rota de orçamentos."""
import os
import unittest

# Usar uma base de dados em memória, sem alterar instance/autoxpert.db.
os.environ["AUTOXPERT_DB"] = "sqlite:///:memory:"

from app import app, db  # noqa: E402
from models import Cliente, Orcamento, Utilizador  # noqa: E402

PASSWORD = "password-de-teste-123"


class TesteOrcamentos(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.contexto = app.app_context()
        self.contexto.push()
        db.drop_all()
        db.create_all()

        cliente = Cliente(nome="Ana Ferreira", nif="123456789")
        utilizador = Utilizador(nome="Rui", email="rui@exemplo.pt")
        utilizador.set_password(PASSWORD)
        db.session.add_all([cliente, utilizador])
        db.session.commit()

        # Três estados diferentes e valores conhecidos para validar as somas.
        exemplos = (
            ("Revisão", "Aprovado", 100.00),
            ("Travões", "Pendente", 50.50),
            ("Correia", "Rejeitado", 300.00),
        )
        for descricao, estado, total in exemplos:
            db.session.add(Orcamento(
                cliente_id=cliente.id,
                descricao=descricao,
                estado=estado,
                total=total,
            ))
        db.session.commit()
        self.http = app.test_client()

    def tearDown(self):
        db.session.remove()
        self.contexto.pop()

    def iniciar_sessao(self):
        return self.http.post("/login", data={
            "email": "rui@exemplo.pt",
            "password": PASSWORD,
        })

    def test_orcamentos_mostram_os_tres_estados(self):
        self.iniciar_sessao()
        resposta = self.http.get("/orcamentos")
        self.assertEqual(resposta.status_code, 200)
        html = resposta.get_data(as_text=True)
        for descricao in ("Revisão", "Travões", "Correia"):
            self.assertIn(descricao, html)
        for estado in ("Aprovado", "Pendente", "Rejeitado"):
            self.assertIn(estado, html)

    def test_total_individual_e_total_geral_estao_corretos(self):
        self.iniciar_sessao()
        resposta = self.http.get("/orcamentos")
        self.assertEqual(resposta.status_code, 200)
        html = resposta.get_data(as_text=True)

        # Totais individuais dos três orçamentos.
        self.assertIn('<td class="fw-bold text-end">100.00 €</td>', html)
        self.assertIn('<td class="fw-bold text-end">50.50 €</td>', html)
        self.assertIn('<td class="fw-bold text-end">300.00 €</td>', html)

        # 100,00 + 50,50 + 300,00 = 450,50 €.
        self.assertIn('class="display-6"', html)
        self.assertIn('450.50 €', html)
        self.assertIn('<tfoot>', html)

    def test_total_geral_respeita_o_filtro_de_estado(self):
        self.iniciar_sessao()
        resposta = self.http.get("/orcamentos?estado=Pendente")
        html = resposta.get_data(as_text=True)
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Travões", html)
        self.assertIn("50.50 €", html)
        self.assertNotIn("450.50 €", html)
        self.assertNotIn("Correia", html)

    def test_rota_orcamentos_exige_autenticacao(self):
        resposta = self.http.get("/orcamentos")
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/login", resposta.headers["Location"])


if __name__ == "__main__":
    unittest.main()
