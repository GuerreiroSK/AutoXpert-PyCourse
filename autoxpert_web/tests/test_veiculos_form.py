import os
import unittest

os.environ["AUTOXPERT_DB"] = "sqlite:///:memory:"

from app import app, db  # noqa: E402
from models import Cliente, Utilizador, Viatura  # noqa: E402


class TesteFormularioViatura(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        app.config["WTF_CSRF_ENABLED"] = False
        self.http = app.test_client()
        with app.app_context():
            db.drop_all()
            db.create_all()
            utilizador = Utilizador(nome="Teste", email="teste@exemplo.pt")
            utilizador.set_password("password-segura-1")
            cliente = Cliente(nome="Ana Ferreira")
            db.session.add_all([utilizador, cliente])
            db.session.commit()
            self.cliente_id = cliente.id
            self.utilizador_id = utilizador.id
        with self.http.session_transaction() as sessao:
            sessao["_user_id"] = str(self.utilizador_id)
            sessao["_fresh"] = True

    def dados_validos(self):
        return {
            "matricula": "AA-11-BB",
            "marca": "Opel",
            "modelo": "Corsa",
            "ano": "2020",
            "km_entrada": "50000",
            "cliente_id": str(self.cliente_id),
        }

    def test_get_mostra_formulario_com_csrf(self):
        # O setUp desliga o CSRF para os outros testes; aqui liga-se, senão o campo
        # escondido csrf_token nem é gerado.
        app.config["WTF_CSRF_ENABLED"] = True
        self.addCleanup(app.config.update, WTF_CSRF_ENABLED=False)
        resposta = self.http.get("/veiculos/novo")
        self.assertEqual(resposta.status_code, 200)
        self.assertIn('name="csrf_token"', resposta.get_data(as_text=True))
        self.assertIn("Matrícula", resposta.get_data(as_text=True))

    def test_post_valido_guarda_viatura_e_mostra_flash(self):
        resposta = self.http.post("/veiculos/novo", data=self.dados_validos(),
                                  follow_redirects=True)
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("adicionado com sucesso", resposta.get_data(as_text=True))
        with app.app_context():
            viatura = Viatura.query.filter_by(matricula="AA-11-BB").first()
            self.assertIsNotNone(viatura)
            self.assertEqual(viatura.cliente.nome, "Ana Ferreira")
            self.assertEqual(viatura.km_entrada, 50000)

    def test_campos_obrigatorios_sao_validados(self):
        resposta = self.http.post("/veiculos/novo", data={})
        html = resposta.get_data(as_text=True)
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("A matrícula é obrigatória.", html)
        self.assertIn("A marca é obrigatória.", html)
        self.assertIn("O modelo é obrigatório.", html)
        self.assertIn("O ano é obrigatório.", html)

    def test_marca_e_modelo_exigem_comprimento_minimo(self):
        dados = self.dados_validos()
        dados.update(marca="O", modelo="X")
        resposta = self.http.post("/veiculos/novo", data=dados)
        html = resposta.get_data(as_text=True)
        self.assertIn("A marca deve ter pelo menos 2 caracteres.", html)
        self.assertIn("O modelo deve ter pelo menos 2 caracteres.", html)
        with app.app_context():
            self.assertEqual(Viatura.query.count(), 0)

    def test_matricula_duplicada_nao_e_guardada(self):
        self.http.post("/veiculos/novo", data=self.dados_validos())
        resposta = self.http.post("/veiculos/novo", data=self.dados_validos())
        self.assertIn("Já existe uma viatura com esta matrícula.",
                      resposta.get_data(as_text=True))
        with app.app_context():
            self.assertEqual(Viatura.query.count(), 1)

    def test_ano_invalido_e_recusado(self):
        dados = self.dados_validos()
        dados["ano"] = "1500"
        resposta = self.http.post("/veiculos/novo", data=dados)
        self.assertIn("Introduza um ano válido.", resposta.get_data(as_text=True))

    def test_post_sem_token_csrf_e_rejeitado(self):
        app.config["WTF_CSRF_ENABLED"] = True
        self.addCleanup(app.config.update, WTF_CSRF_ENABLED=False)
        resposta = self.http.post("/veiculos/novo", data=self.dados_validos())
        # Com FlaskForm (sem CSRFProtect global) um token em falta não dá erro 400:
        # o formulário fica inválido, a página volta a abrir e NADA é guardado.
        self.assertEqual(resposta.status_code, 200)
        with app.app_context():
            self.assertEqual(Viatura.query.count(), 0)

    def test_zero_quilometros_e_aceite(self):
        dados = self.dados_validos()
        dados["km_entrada"] = "0"

        resposta = self.http.post(
            "/veiculos/novo",
            data=dados,
            follow_redirects=True
        )

        self.assertEqual(resposta.status_code, 200)

        with app.app_context():
            viatura = Viatura.query.filter_by(matricula="AA-11-BB").first()
            self.assertIsNotNone(viatura)
            self.assertEqual(viatura.km_entrada, 0)

    def test_quilometros_negativos_sao_rejeitados(self):
        dados = self.dados_validos()
        dados["km_entrada"] = "-100"

        resposta = self.http.post("/veiculos/novo", data=dados)
        html = resposta.get_data(as_text=True)

        self.assertEqual(resposta.status_code, 200)
        self.assertIn(
            "Os quilómetros não podem ser negativos.",
            html
        )

        with app.app_context():
            self.assertEqual(Viatura.query.count(), 0)


if __name__ == "__main__":
    unittest.main()
