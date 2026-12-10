
"""Cria utilizadores de teste para os três perfis do AutoXpert."""

from contextlib import closing

from db.connection import get_connection, inicializar_bd
from src.auth import registar_utilizador


UTILIZADORES_TESTE = [
    ("admin", "Admin123!", "administrador"),
    ("tecnico", "Tecnico123!", "tecnico"),
    ("rececionista", "Rececionista123!", "rececionista"),
]


def criar_utilizadores_teste():
    inicializar_bd()

    with closing(get_connection()) as conn:
        for login, senha, perfil in UTILIZADORES_TESTE:
            existente = conn.execute(
                "SELECT 1 FROM utilizadores WHERE login = ? COLLATE NOCASE",
                (login,)
            ).fetchone()

            if existente:
                continue

            registar_utilizador(conn, login, senha, perfil)
            print(f"Criado: {login} ({perfil}).")


if __name__ == "__main__":
    criar_utilizadores_teste()
