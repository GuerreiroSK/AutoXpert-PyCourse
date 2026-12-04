import os
import unittest

# Base de dados em memória, definida ANTES de importar a app
os.environ["AUTOXPERT_DB"] = "sqlite:///:memory:"

from app import app, db  # noqa: E402
from models import Utilizador  # noqa: E402

PASSWORD = "password-segura-1"


class TesteAutenticacao(unittest.TestCase):
    # Testa registo, login, logout e as rotas protegidas com o cliente de testes do Flask.
    # O CSRF fica desligado, exceto no teste que o verifica de propósito.

    def setUp(self):
        app.config["TESTING"] = True
        app.config["WTF_CSRF_ENABLED"] = False
        self.http = app.test_client()
        with app.app_context():
            db.drop_all()
            db.create_all()

    def registar(self, email="ana@exemplo.pt", nome="Ana", password=PASSWORD,
                 confirmar=None, seguir=False):
        if confirmar is None:
            confirmar = password
        return self.http.post("/registo", follow_redirects=seguir, data={
            "nome": nome, "email": email, "password": password, "confirmar": confirmar})

    def entrar(self, email="ana@exemplo.pt", password=PASSWORD, url="/login",
               seguir=False, **extra):
        dados = {"email": email, "password": password}
        dados.update(extra)
        return self.http.post(url, data=dados, follow_redirects=seguir)

    def criar_utilizador(self, email="ana@exemplo.pt", password=PASSWORD):
        with app.app_context():
            u = Utilizador(nome="Ana", email=email)
            u.set_password(password)
            db.session.add(u)
            db.session.commit()

    def total_utilizadores(self):
        with app.app_context():
            return Utilizador.query.count()

    # ----- Rotas protegidas -----

    def test_rotas_protegidas_redirecionam_para_o_login(self):
        for caminho in ("/", "/clientes", "/viaturas"):
            with self.subTest(caminho=caminho):
                resposta = self.http.get(caminho)
                self.assertEqual(resposta.status_code, 302)
                self.assertIn("/login", resposta.headers["Location"])

    def test_login_guarda_a_pagina_pedida(self):
        resposta = self.http.get("/clientes")
        self.assertIn("next=%2Fclientes", resposta.headers["Location"])

    def test_paginas_de_login_e_registo_sao_publicas(self):
        self.assertEqual(self.http.get("/login").status_code, 200)
        self.assertEqual(self.http.get("/registo").status_code, 200)

    # ----- Registo -----

    def test_registo_cria_conta_e_inicia_sessao(self):
        resposta = self.registar()
        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(self.total_utilizadores(), 1)
        self.assertEqual(self.http.get("/").status_code, 200)

    def test_registo_guarda_hash_e_nao_a_password(self):
        self.registar()
        with app.app_context():
            u = Utilizador.query.first()
            self.assertNotIn(PASSWORD, u.password_hash)
            self.assertTrue(u.check_password(PASSWORD))
            self.assertFalse(u.check_password("outra-password"))

    def test_registo_com_email_repetido_e_recusado(self):
        self.criar_utilizador()
        resposta = self.registar(seguir=True)
        self.assertIn("Email já registado.", resposta.get_data(as_text=True))
        self.assertEqual(self.total_utilizadores(), 1)

    def test_email_repetido_com_maiusculas_tambem_e_recusado(self):
        self.criar_utilizador()
        self.registar(email="ANA@Exemplo.pt")
        self.assertEqual(self.total_utilizadores(), 1)

    def test_registo_recusa_dados_invalidos(self):
        casos = {
            "password curta": dict(password="curta", confirmar="curta"),
            "passwords diferentes": dict(password=PASSWORD, confirmar="diferente-123"),
            "email inválido": dict(email="isto-nao-e-email"),
            "nome vazio": dict(nome=""),
        }
        for descricao, argumentos in casos.items():
            with self.subTest(caso=descricao):
                resposta = self.registar(**argumentos)
                self.assertEqual(resposta.status_code, 200)  # volta ao formulário
        self.assertEqual(self.total_utilizadores(), 0)

    # ----- Login -----

    def test_login_certo_vai_para_o_painel(self):
        self.criar_utilizador()
        resposta = self.entrar()
        self.assertEqual(resposta.status_code, 302)
        self.assertTrue(resposta.headers["Location"].endswith("/"))
        self.assertEqual(self.http.get("/clientes").status_code, 200)

    def test_login_nao_distingue_maiusculas_no_email(self):
        self.criar_utilizador()
        resposta = self.entrar(email="  ANA@exemplo.pt ")
        self.assertEqual(resposta.status_code, 302)

    def test_password_errada_e_email_inexistente_dao_a_mesma_mensagem(self):
        self.criar_utilizador()
        # Um pedido de cada vez: a mensagem flash só aparece no GET seguinte ao POST
        # e é consumida aí, por isso cada tentativa tem de ser seguida do seu GET.
        for tentativa in ({"password": "password-errada-1"},
                          {"email": "ninguem@exemplo.pt"}):
            resposta = self.entrar(**tentativa)
            self.assertEqual(resposta.status_code, 302)
            html = self.http.get(resposta.headers["Location"]).get_data(as_text=True)
            self.assertIn("Email ou password incorretos.", html)
        self.assertEqual(self.http.get("/clientes").status_code, 302)

    def test_login_volta_a_pagina_que_se_queria(self):
        self.criar_utilizador()
        resposta = self.entrar(url="/login?next=/viaturas")
        self.assertTrue(resposta.headers["Location"].endswith("/viaturas"))

    def test_login_ignora_destinos_fora_da_app(self):
        self.criar_utilizador()
        for destino in ("https://site-falso.pt", "//site-falso.pt", "/\\site-falso.pt"):
            with self.subTest(destino=destino):
                self.http.get("/logout")
                resposta = self.entrar(url="/login?next=" + destino)
                self.assertTrue(resposta.headers["Location"].endswith("/"))
                self.assertNotIn("site-falso", resposta.headers["Location"])

    def test_quem_ja_tem_sessao_nao_ve_login_nem_registo(self):
        self.criar_utilizador()
        self.entrar()
        for caminho in ("/login", "/registo"):
            with self.subTest(caminho=caminho):
                self.assertEqual(self.http.get(caminho).status_code, 302)

    def test_manter_sessao_cria_cookie_persistente(self):
        self.criar_utilizador()
        resposta = self.entrar(lembrar="y")
        cookies = " ".join(resposta.headers.getlist("Set-Cookie"))
        self.assertIn("remember_token", cookies)

    # ----- Logout -----

    def test_logout_termina_a_sessao(self):
        self.criar_utilizador()
        self.entrar()
        resposta = self.http.get("/logout")
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/login", resposta.headers["Location"])
        self.assertEqual(self.http.get("/clientes").status_code, 302)

    def test_logout_sem_sessao_vai_para_o_login(self):
        resposta = self.http.get("/logout")
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/login", resposta.headers["Location"])

    # ----- CSRF -----

    def test_post_sem_token_csrf_e_recusado(self):
        app.config["WTF_CSRF_ENABLED"] = True
        self.criar_utilizador()
        resposta = self.entrar()
        self.assertEqual(resposta.status_code, 200)  # formulário inválido, volta a mostrar
        self.assertEqual(self.http.get("/clientes").status_code, 302)

    # ----- Fluxo completo (o que o enunciado pede para testar) -----

    def test_fluxo_completo_registo_login_rota_protegida_logout(self):
        # 1. criar conta
        self.registar(seguir=True)
        # 2. terminar a sessão que o registo abriu
        self.http.get("/logout")
        # 3. rota protegida sem sessão -> login
        self.assertEqual(self.http.get("/clientes").status_code, 302)
        # 4. login
        self.assertEqual(self.entrar().status_code, 302)
        # 5. rota protegida com sessão
        html = self.http.get("/clientes", follow_redirects=True).get_data(as_text=True)
        self.assertIn("Clientes", html)
        # 6. navbar mostra o nome e o botão Sair
        self.assertIn("Sair", html)
        # 7. logout e a rota volta a estar protegida
        self.http.get("/logout")
        self.assertEqual(self.http.get("/clientes").status_code, 302)


if __name__ == "__main__":
    unittest.main()
