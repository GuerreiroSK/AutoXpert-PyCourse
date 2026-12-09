
import runpy
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

CAMINHO_MAIN = Path(__file__).resolve().parents[2] / "main.py"


class TesteLoginNoMain(unittest.TestCase):

    def correr_main(self, submissao, respostas_autenticacao):
        raiz = MagicMock()
        janela_autenticacao = MagicMock()
        ligacao = MagicMock()

        ligacao.execute.return_value.fetchone.return_value = [1]

        autenticacao = MagicMock()
        aplicacao = MagicMock()

        def criar_autenticacao(janela, primeiro_acesso, ao_submeter):
            autenticacao.ao_submeter = ao_submeter
            autenticacao.primeiro_acesso = primeiro_acesso
            return autenticacao

        def criar_janela_autenticacao(parent):
            return janela_autenticacao

        # Simula o preenchimento e envio do formulário.
        raiz.mainloop.side_effect = lambda: submissao(
            autenticacao.ao_submeter
        )

        with patch("tkinter.Tk", return_value=raiz), \
                patch("tkinter.Toplevel",
                      side_effect=criar_janela_autenticacao) as toplevel, \
                patch("db.connection.inicializar_bd"), \
                patch("db.connection.get_connection", return_value=ligacao), \
                patch("src.views.tema.aplicar_tema"), \
                patch("src.views.autenticacao_view.ajustar_janela"), \
                patch(
                    "src.views.autenticacao_view.AutenticacaoView",
                    side_effect=criar_autenticacao
                ), \
                patch(
                    "src.auth.autenticar",
                    side_effect=respostas_autenticacao
                ) as aut, \
                patch("tkinter.messagebox.showerror") as erro:

            namespace = runpy.run_path(
                str(CAMINHO_MAIN),
                run_name="autoxpert_test"
            )

            namespace["main"].__globals__["AplicacaoAutoXpert"] = aplicacao

            namespace["main"]()

        return raiz, janela_autenticacao, erro, aut, aplicacao, autenticacao, toplevel

    def test_login_certo_abre_a_aplicacao(self):
        utilizador = {"login": "ana", "perfil": "tecnico"}

        raiz, janela, erro, aut, aplicacao, autenticacao, toplevel = (
            self.correr_main(
                lambda submeter: submeter("ana", "segredo", None),
                [utilizador]
            )
        )

        aut.assert_called_once()
        aplicacao.assert_called_once()
        raiz.withdraw.assert_called_once()
        raiz.deiconify.assert_called_once()
        janela.destroy.assert_called_once()
        toplevel.assert_called_once_with(raiz)
        erro.assert_not_called()

    def test_campos_vazios_nao_tentam_autenticar(self):
        raiz, janela, erro, aut, aplicacao, autenticacao, toplevel = (
            self.correr_main(
                lambda submeter: submeter("", "", None),
                []
            )
        )

        aut.assert_not_called()
        aplicacao.assert_not_called()
        autenticacao.mostrar_mensagem.assert_called_once_with(
            "Preencha todos os campos."
        )
        raiz.withdraw.assert_called_once()
        raiz.deiconify.assert_not_called()
        erro.assert_not_called()

    def test_erro_uma_vez_permite_tentar_outra(self):
        utilizador = {"login": "ana", "perfil": "tecnico"}

        def submissoes(submeter):
            submeter("ana", "errada", None)
            submeter("ana", "certa", None)

        raiz, janela, erro, aut, aplicacao, autenticacao, toplevel = (
            self.correr_main(
                submissoes,
                [None, utilizador]
            )
        )

        self.assertEqual(aut.call_count, 2)
        self.assertEqual(autenticacao.mostrar_mensagem.call_count, 1)
        autenticacao.limpar_campos.assert_called_once()
        aplicacao.assert_called_once()
        janela.destroy.assert_called_once()
        raiz.deiconify.assert_called_once()
        erro.assert_not_called()

    def test_tres_falhas_fecham_a_aplicacao(self):
        def submissoes(submeter):
            submeter("ana", "errada", None)
            submeter("ana", "errada", None)
            submeter("ana", "errada", None)

        raiz, janela, erro, aut, aplicacao, autenticacao, toplevel = (
            self.correr_main(
                submissoes,
                [None, None, None]
            )
        )

        self.assertEqual(aut.call_count, 3)
        erro.assert_called_once()
        raiz.destroy.assert_called_once()
        raiz.deiconify.assert_not_called()
        aplicacao.assert_not_called()


if __name__ == "__main__":
    unittest.main()
