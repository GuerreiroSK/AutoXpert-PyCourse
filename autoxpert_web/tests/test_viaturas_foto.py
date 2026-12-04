
import io
import os
import tempfile
import unittest

os.environ["AUTOXPERT_DB"] = "sqlite:///:memory:"

from app import app, db  # noqa: E402
from models import Cliente, Utilizador, Viatura  # noqa: E402


class TesteFotografiaViatura(unittest.TestCase):

    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)

        # Usamos uma pasta temporária para não misturar fotos de teste
        # com as fotografias reais da aplicação.
        self.pasta = tempfile.TemporaryDirectory()
        self.pasta_original = app.config["UPLOAD_FOLDER"]
        app.config["UPLOAD_FOLDER"] = self.pasta.name

        self.ctx = app.app_context()
        self.ctx.push()

        db.drop_all()
        db.create_all()

        utilizador = Utilizador(nome="Teste", email="teste@exemplo.pt")
        utilizador.set_password("password-segura-1")
        cliente = Cliente(nome="Ana Ferreira")

        db.session.add_all([utilizador, cliente])
        db.session.commit()

        self.cliente_id = cliente.id
        self.http = app.test_client()

        # Simula uma sessão autenticada.
        with self.http.session_transaction() as sessao:
            sessao["_user_id"] = str(utilizador.id)
            sessao["_fresh"] = True

    def tearDown(self):
        db.session.remove()
        self.ctx.pop()
        app.config["UPLOAD_FOLDER"] = self.pasta_original
        self.pasta.cleanup()

    def dados_validos(self):
        return {
            "matricula": "AA-11-BB",
            "marca": "Opel",
            "modelo": "Corsa",
            "ano": "2020",
            "km_entrada": "50000",
            "cliente_id": str(self.cliente_id),
        }

    def test_upload_valido_guarda_duas_fotografias(self):
        dados = self.dados_validos()
        dados["foto"] = (io.BytesIO(b"imagem-antes"), "antes.jpg")
        dados["foto_depois"] = (io.BytesIO(b"imagem-depois"), "depois.png")

        resposta = self.http.post(
            "/veiculos/novo",
            data=dados,
            content_type="multipart/form-data",
            follow_redirects=True,
        )

        self.assertEqual(resposta.status_code, 200)

        viatura = Viatura.query.filter_by(matricula="AA-11-BB").first()
        self.assertIsNotNone(viatura)

        self.assertIsNotNone(viatura.foto_viatura)
        self.assertIsNotNone(viatura.foto_depois)

        caminho_antes = os.path.join(self.pasta.name, viatura.foto_viatura)
        caminho_depois = os.path.join(self.pasta.name, viatura.foto_depois)

        self.assertTrue(os.path.isfile(caminho_antes))
        self.assertTrue(os.path.isfile(caminho_depois))

        self.assertNotEqual(viatura.foto_viatura, viatura.foto_depois)

        self.assertEqual(resposta.status_code, 200)

        viatura = Viatura.query.filter_by(matricula="AA-11-BB").first()
        self.assertIsNotNone(viatura)
        self.assertIsNotNone(viatura.foto_viatura)

        caminho = os.path.join(self.pasta.name, viatura.foto_viatura)
        self.assertTrue(os.path.isfile(caminho))

    def test_upload_com_formato_invalido_e_rejeitado(self):
        dados = self.dados_validos()
        dados["foto"] = (io.BytesIO(b"ficheiro-invalido"), "virus.exe")

        resposta = self.http.post(
            "/veiculos/novo",
            data=dados,
            content_type="multipart/form-data",
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertIn(
            "A fotografia deve estar em formato JPG, JPEG, PNG ou WEBP.",
            resposta.get_data(as_text=True),
        )
        self.assertEqual(Viatura.query.count(), 0)
        self.assertEqual(os.listdir(self.pasta.name), [])

    def test_upload_fotografia_depois_com_formato_invalido_e_rejeitado(self):
        dados = self.dados_validos()
        dados["foto_depois"] = (
            io.BytesIO(b"ficheiro-invalido"),
            "virus.exe",
        )

        resposta = self.http.post(
            "/veiculos/novo",
            data=dados,
            content_type="multipart/form-data",
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertIn(
            "A fotografia deve estar em formato JPG, JPEG, PNG ou WEBP.",
            resposta.get_data(as_text=True),
        )
        self.assertEqual(Viatura.query.count(), 0)
        self.assertEqual(os.listdir(self.pasta.name), [])

    def test_viatura_pode_ser_criada_sem_fotografias(self):
        resposta = self.http.post(
            "/veiculos/novo",
            data=self.dados_validos(),
            follow_redirects=True,
        )

        self.assertEqual(resposta.status_code, 200)

        viatura = Viatura.query.filter_by(matricula="AA-11-BB").first()
        self.assertIsNotNone(viatura)
        self.assertIsNone(viatura.foto_viatura)
        self.assertIsNone(viatura.foto_depois)
        self.assertEqual(os.listdir(self.pasta.name), [])


if __name__ == "__main__":
    unittest.main()
