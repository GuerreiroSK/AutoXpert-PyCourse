# Testes da API de orçamentos (/api/orcamentos): proteção por sessão e CRUD.
import os
import unittest

os.environ["AUTOXPERT_DB"] = "sqlite:///:memory:"

from app import app, db  # noqa: E402
from models import Cliente, Orcamento, Utilizador  # noqa: E402


class TesteApiOrcamentos(unittest.TestCase):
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
        orcamento = Orcamento(cliente_id=cliente.id, descricao="Revisão",
                              estado="Pendente", total=100.0)
        db.session.add(orcamento)
        db.session.commit()
        self.orcamento_id = orcamento.id
        self.http = app.test_client()
        # Simula uma sessão iniciada (é o que o Flask-Login guarda no cookie)
        with self.http.session_transaction() as sessao:
            sessao["_user_id"] = str(utilizador.id)
            sessao["_fresh"] = True

    def tearDown(self):
        db.session.remove()
        self.ctx.pop()

    def dados_validos(self):
        return {"cliente_id": self.cliente_id, "descricao": "Travões",
                "estado": "Aprovado", "total": 55.5}

    # ── Proteção ─────────────────────────────────────
    def test_sem_sessao_todas_as_rotas_dao_401(self):
        anonimo = app.test_client()
        url = f"/api/orcamentos/{self.orcamento_id}"
        pedidos = [anonimo.get("/api/orcamentos"), anonimo.get(url),
                   anonimo.post("/api/orcamentos", json=self.dados_validos()),
                   anonimo.put(url, json={"estado": "Aprovado"}),
                   anonimo.delete(url)]
        for resposta in pedidos:
            self.assertEqual(resposta.status_code, 401)
            self.assertEqual(resposta.get_json(), {"erro": "Sessão não iniciada"})
        # E nada foi alterado
        self.assertEqual(db.session.get(Orcamento, self.orcamento_id).estado, "Pendente")

    # ── Leitura ──────────────────────────────────────
    def test_listar(self):
        resposta = self.http.get("/api/orcamentos")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual([o["descricao"] for o in resposta.get_json()], ["Revisão"])

    def test_detalhe_e_404(self):
        ok = self.http.get(f"/api/orcamentos/{self.orcamento_id}")
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.get_json()["total"], 100.0)
        self.assertEqual(self.http.get("/api/orcamentos/9999").status_code, 404)

    # ── Criar ────────────────────────────────────────
    def test_criar_devolve_201_e_guarda(self):
        resposta = self.http.post("/api/orcamentos", json=self.dados_validos())
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(resposta.get_json()["descricao"], "Travões")
        self.assertEqual(Orcamento.query.count(), 2)

    def test_criar_com_dados_invalidos(self):
        casos = [
            ({"descricao": "x", "estado": "Pendente", "total": 1}, 422),   # falta cliente_id
            (dict(self.dados_validos(), estado="Inventado"), 422),
            (dict(self.dados_validos(), total="muito"), 422),
            (dict(self.dados_validos(), total=True), 422),
            (dict(self.dados_validos(), cliente_id=9999), 422),
            (dict(self.dados_validos(), data="02-12-2026"), 422),
        ]
        for dados, esperado in casos:
            with self.subTest(dados=dados):
                self.assertEqual(self.http.post("/api/orcamentos", json=dados).status_code,
                                 esperado)
        self.assertEqual(Orcamento.query.count(), 1)

    def test_criar_sem_json_da_400(self):
        resposta = self.http.post("/api/orcamentos", data="isto não é json")
        self.assertEqual(resposta.status_code, 400)

    # ── Atualizar / apagar ───────────────────────────
    def test_atualizar(self):
        url = f"/api/orcamentos/{self.orcamento_id}"
        resposta = self.http.put(url, json={"estado": "Aprovado", "total": 120})
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.get_json()["estado"], "Aprovado")
        self.assertEqual(db.session.get(Orcamento, self.orcamento_id).total, 120)

    def test_atualizar_com_estado_invalido_nao_altera(self):
        url = f"/api/orcamentos/{self.orcamento_id}"
        self.assertEqual(self.http.put(url, json={"estado": "xyz"}).status_code, 422)
        self.assertEqual(db.session.get(Orcamento, self.orcamento_id).estado, "Pendente")

    def test_atualizar_inexistente_da_404(self):
        self.assertEqual(self.http.put("/api/orcamentos/9999", json={}).status_code, 404)

    def test_apagar(self):
        url = f"/api/orcamentos/{self.orcamento_id}"
        self.assertEqual(self.http.delete(url).status_code, 204)
        self.assertEqual(Orcamento.query.count(), 0)
        self.assertEqual(self.http.delete(url).status_code, 404)


if __name__ == "__main__":
    unittest.main()
