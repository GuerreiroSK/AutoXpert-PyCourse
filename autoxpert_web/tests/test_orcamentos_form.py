# Testes do formulário de criação de orçamentos (/orcamentos/novo).
import os
import unittest

os.environ["AUTOXPERT_DB"] = "sqlite:///:memory:"

from app import app, db  # noqa: E402
from models import Cliente, Orcamento, Utilizador  # noqa: E402


class TesteFormularioOrcamento(unittest.TestCase):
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
        self.cliente_id = cliente.id
        self.http = app.test_client()
        with self.http.session_transaction() as sessao:
            sessao["_user_id"] = str(utilizador.id)
            sessao["_fresh"] = True

    def tearDown(self):
        db.session.remove()
        self.ctx.pop()

    def dados_validos(self):
        return {"cliente_id": str(self.cliente_id), "descricao": "Revisão completa",
                "estado": "Pendente", "total": "125.50"}

    def test_sem_sessao_vai_para_o_login(self):
        resposta = app.test_client().get("/orcamentos/novo")
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/login", resposta.headers["Location"])

    def test_get_mostra_os_campos_pela_macro(self):
        html = self.http.get("/orcamentos/novo").get_data(as_text=True)
        for texto in ("Cliente", "Descrição", "Estado", "Total (€)", "Ana Ferreira"):
            self.assertIn(texto, html)

    def test_post_valido_guarda_e_mostra_flash(self):
        resposta = self.http.post("/orcamentos/novo", data=self.dados_validos(),
                                  follow_redirects=True)
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Orçamento criado com sucesso!", resposta.get_data(as_text=True))
        orcamento = Orcamento.query.one()
        self.assertEqual(orcamento.total, 125.5)
        self.assertEqual(orcamento.cliente.nome, "Ana Ferreira")

    def test_campos_obrigatorios(self):
        html = self.http.post("/orcamentos/novo", data={}).get_data(as_text=True)
        self.assertIn("A descrição é obrigatória.", html)
        self.assertIn("O total é obrigatório.", html)
        self.assertEqual(Orcamento.query.count(), 0)

    def test_total_negativo_e_recusado(self):
        dados = dict(self.dados_validos(), total="-5")
        html = self.http.post("/orcamentos/novo", data=dados).get_data(as_text=True)
        self.assertIn("O total não pode ser negativo.", html)
        self.assertEqual(Orcamento.query.count(), 0)

    def test_descricao_com_espacos_e_limpa(self):
        dados = dict(self.dados_validos(), descricao="   Travões   ")
        self.http.post("/orcamentos/novo", data=dados)
        self.assertEqual(Orcamento.query.one().descricao, "Travões")


if __name__ == "__main__":
    unittest.main()
