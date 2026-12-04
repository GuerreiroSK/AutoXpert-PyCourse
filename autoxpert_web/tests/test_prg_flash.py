"""Testes de Flash Messages e do padrão Post/Redirect/Get (PRG)."""
import os
import unittest

# A variável tem de ser definida antes de importar a aplicação.
os.environ["AUTOXPERT_DB"] = "sqlite:///:memory:"

from app import app, db  # noqa: E402
from models import Cliente, Orcamento, Servico, Utilizador, Viatura  # noqa: E402


class TestePRGFlash(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False,
                          SQLALCHEMY_DATABASE_URI="sqlite:///:memory:")
        self.ctx = app.app_context()
        self.ctx.push()
        db.drop_all()
        db.create_all()

        self.cliente = Cliente(nome="Ana Ferreira", nif="123456789")
        self.utilizador = Utilizador(nome="Rui", email="rui@exemplo.pt")
        self.utilizador.set_password("password123")
        db.session.add_all([self.cliente, self.utilizador])
        db.session.commit()
        self.cliente_id = self.cliente.id
        self.utilizador_id = self.utilizador.id

        self.http = app.test_client()
        self.iniciar_sessao()

    def tearDown(self):
        db.session.remove()
        self.ctx.pop()

    def iniciar_sessao(self):
        with self.http.session_transaction() as sessao:
            sessao["_user_id"] = str(self.utilizador_id)
            sessao["_fresh"] = True

    def test_base_mapeia_todas_as_categorias_e_alertas_sao_fechaveis(self):
        with self.http.session_transaction() as sessao:
            sessao.setdefault("_flashes", []).extend([
                ("success", "Mensagem sucesso"),
                ("error", "Mensagem erro"),
                ("warn", "Mensagem aviso"),
                ("info", "Mensagem informação"),
                ("danger", "Mensagem perigo"),
            ])
        html = self.http.get("/").get_data(as_text=True)
        for classe in ("alert-success", "alert-danger", "alert-warning", "alert-info"):
            self.assertIn(classe, html)
        self.assertIn('data-bs-dismiss="alert"', html)
        self.assertIn('aria-label="Fechar"', html)

    def test_registo_faz_redirect_e_flash_so_aparece_no_get_seguinte(self):
        # Quem já tem sessão iniciada é mandado para o painel sem registar nada;
        # por isso termina-se a sessão do setUp antes de testar o registo.
        self.http.get("/logout")
        resposta = self.http.post("/registo", data={
            "nome": "Maria", "email": "maria@exemplo.pt",
            "password": "password123", "confirmar": "password123",
        })
        self.assertEqual(resposta.status_code, 302)
        self.assertTrue(resposta.headers["Location"].endswith("/"))
        self.assertEqual(Utilizador.query.filter_by(email="maria@exemplo.pt").count(), 1)

        primeiro_get = self.http.get(resposta.headers["Location"])
        self.assertIn("Bem-vindo, Maria!", primeiro_get.get_data(as_text=True))
        contagem = Utilizador.query.count()
        segundo_get = self.http.get("/")
        self.assertNotIn("Bem-vindo, Maria!", segundo_get.get_data(as_text=True))
        self.assertEqual(Utilizador.query.count(), contagem)

    def test_login_invalido_faz_redirect_e_mostra_flash_no_get(self):
        # Termina a sessão criada no setUp para testar o formulário de autenticação.
        self.http.get("/logout")
        resposta = self.http.post("/login", data={
            "email": "rui@exemplo.pt", "password": "errada123",
        })
        self.assertEqual(resposta.status_code, 302)
        get_seguinte = self.http.get(resposta.headers["Location"])
        self.assertIn("Email ou password incorretos.", get_seguinte.get_data(as_text=True))
        self.assertEqual(Utilizador.query.count(), 1)

    def test_login_valido_faz_redirect_e_flash(self):
        self.http.get("/logout")
        resposta = self.http.post("/login", data={
            "email": "rui@exemplo.pt", "password": "password123",
        })
        self.assertEqual(resposta.status_code, 302)
        html = self.http.get(resposta.headers["Location"]).get_data(as_text=True)
        self.assertIn("Bem-vindo de volta, Rui!", html)
        self.assertEqual(Utilizador.query.count(), 1)

    def test_criacao_de_servico_nao_duplica_ao_repetir_get(self):
        resposta = self.http.post("/servicos/novo", data={
            "descricao": "Mudança de óleo", "custo": "45.00", "estado": "pendente",
        })
        self.assertEqual(resposta.status_code, 302)
        destino = resposta.headers["Location"]
        self.assertEqual(Servico.query.count(), 1)
        self.assertEqual(self.http.get(destino).status_code, 200)
        self.assertEqual(self.http.get(destino).status_code, 200)
        self.assertEqual(Servico.query.count(), 1)

    def test_criacao_de_orcamento_nao_duplica_ao_repetir_get(self):
        resposta = self.http.post("/orcamentos/novo", data={
            "cliente_id": str(self.cliente_id), "descricao": "Revisão",
            "estado": "Pendente", "total": "150.00",
        })
        self.assertEqual(resposta.status_code, 302)
        destino = resposta.headers["Location"]
        self.assertEqual(Orcamento.query.count(), 1)
        self.http.get(destino)
        self.http.get(destino)
        self.assertEqual(Orcamento.query.count(), 1)

    def test_criacao_de_viatura_nao_duplica_ao_repetir_get(self):
        self.assertEqual(Viatura.query.count(), 0)
        resposta = self.http.post("/veiculos/novo", data={
            "matricula": "AA-11-BB", "marca": "Opel", "modelo": "Corsa",
            "ano": "2020", "km_entrada": "50000", "cliente_id": str(self.cliente_id),
        })
        self.assertEqual(resposta.status_code, 302)
        destino = resposta.headers["Location"]
        # A viatura é criada pelo POST (uma só vez) e repetir o GET não cria outra
        self.assertEqual(Viatura.query.filter_by(matricula="AA-11-BB").count(), 1)
        self.http.get(destino)
        self.http.get(destino)
        self.assertEqual(Viatura.query.count(), 1)


if __name__ == "__main__":
    unittest.main()
