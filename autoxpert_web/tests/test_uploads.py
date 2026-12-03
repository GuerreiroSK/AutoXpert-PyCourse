# Testes da base dos uploads: guardar_foto() e o limite de tamanho (Sessão 7).
import io
import os
import tempfile
import unittest

os.environ["AUTOXPERT_DB"] = "sqlite:///:memory:"

from werkzeug.datastructures import FileStorage  # noqa: E402

from app import app, db  # noqa: E402
from models import Cliente, Utilizador, Viatura  # noqa: E402
from uploads import guardar_foto  # noqa: E402


def ficheiro(nome, conteudo=b"conteudo-de-teste"):
    return FileStorage(stream=io.BytesIO(conteudo), filename=nome)


class TesteGuardarFoto(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        # As fotos de teste vão para uma pasta temporária, nunca para static/uploads
        self.pasta = tempfile.TemporaryDirectory()
        self.pasta_original = app.config["UPLOAD_FOLDER"]
        app.config["UPLOAD_FOLDER"] = self.pasta.name
        self.ctx = app.app_context()
        self.ctx.push()

    def tearDown(self):
        app.config["UPLOAD_FOLDER"] = self.pasta_original
        self.ctx.pop()
        self.pasta.cleanup()

    def test_guarda_com_nome_uuid_e_mantem_a_extensao_em_minusculas(self):
        nome = guardar_foto(ficheiro("Minha Foto.JPG"))
        self.assertRegex(nome, r"^[0-9a-f]{32}\.jpg$")
        self.assertNotIn("Minha", nome)
        with open(os.path.join(self.pasta.name, nome), "rb") as f:
            self.assertEqual(f.read(), b"conteudo-de-teste")

    def test_mesmo_nome_nao_se_sobrepoe(self):
        a = guardar_foto(ficheiro("foto.png"))
        b = guardar_foto(ficheiro("foto.png"))
        self.assertNotEqual(a, b)
        self.assertEqual(len(os.listdir(self.pasta.name)), 2)

    def test_nome_perigoso_fica_dentro_da_pasta(self):
        nome = guardar_foto(ficheiro("../../etc/passwd.png"))
        self.assertEqual(os.listdir(self.pasta.name), [nome])
        self.assertNotIn("/", nome)
        self.assertNotIn("..", nome)

    def test_extensoes_permitidas(self):
        for extensao in ("jpg", "jpeg", "png", "webp"):
            with self.subTest(extensao=extensao):
                self.assertTrue(guardar_foto(ficheiro(f"f.{extensao}")).endswith(extensao))

    def test_tipos_nao_permitidos_sao_recusados_e_nao_guardam_nada(self):
        for nome in ("virus.exe", "pagina.php", "foto.png.exe", "semextensao", "script.html"):
            with self.subTest(nome=nome):
                with self.assertRaises(ValueError):
                    guardar_foto(ficheiro(nome))
        self.assertEqual(os.listdir(self.pasta.name), [])

    def test_sem_ficheiro_devolve_none(self):
        self.assertIsNone(guardar_foto(None))
        self.assertIsNone(guardar_foto(ficheiro("")))
        self.assertEqual(os.listdir(self.pasta.name), [])

    def test_cria_a_pasta_se_nao_existir(self):
        app.config["UPLOAD_FOLDER"] = os.path.join(self.pasta.name, "nova", "viaturas")
        nome = guardar_foto(ficheiro("a.webp"))
        self.assertTrue(os.path.exists(os.path.join(app.config["UPLOAD_FOLDER"], nome)))


class TesteModeloELimite(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.ctx = app.app_context()
        self.ctx.push()
        db.drop_all()
        db.create_all()
        self.cliente = Cliente(nome="Ana Ferreira", nif="123456789")
        utilizador = Utilizador(nome="Rui", email="rui@exemplo.pt")
        utilizador.set_password("password123")
        db.session.add_all([self.cliente, utilizador])
        db.session.commit()
        self.http = app.test_client()
        with self.http.session_transaction() as sessao:
            sessao["_user_id"] = str(utilizador.id)
            sessao["_fresh"] = True

    def tearDown(self):
        db.session.remove()
        self.ctx.pop()

    def test_foto_e_opcional_e_guarda_so_o_nome(self):
        sem_foto = Viatura(matricula="AA-11-BB", marca="Opel", modelo="Corsa",
                           cliente_id=self.cliente.id)
        com_foto = Viatura(matricula="CC-22-DD", marca="Seat", modelo="Ibiza",
                           cliente_id=self.cliente.id, foto_viatura="abc123.jpg")
        db.session.add_all([sem_foto, com_foto])
        db.session.commit()
        self.assertIsNone(sem_foto.foto_viatura)
        self.assertEqual(db.session.get(Viatura, com_foto.id).foto_viatura, "abc123.jpg")

    def test_pedido_com_mais_de_2_mb_e_recusado_com_mensagem(self):
        grande = io.BytesIO(b"0" * (2 * 1024 * 1024 + 1024))
        resposta = self.http.post(
            "/veiculos/novo", data={"foto": (grande, "grande.jpg")},
            content_type="multipart/form-data", headers={"Referer": "/viaturas"})
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/viaturas", resposta.headers["Location"])
        pagina = self.http.get("/viaturas").get_data(as_text=True)
        self.assertIn("demasiado grande", pagina)

    def test_a_pasta_de_uploads_esta_dentro_de_static(self):
        self.assertTrue(app.config["UPLOAD_FOLDER"].endswith(
            os.path.join("static", "uploads", "viaturas")))


if __name__ == "__main__":
    unittest.main()
