# Ajuda para os testes: cria tokens JWT válidos (ou expirados) sem passar pelo login.
#
# Porquê: os serviços e controllers recebem o token da sessão e tiram dele o autor e o
# perfil (ver src/auth.py e src/rbac.py). Nos testes não há ninguém a iniciar sessão,
# por isso criamos aqui o token, assinado com a mesma chave que o código real usa.
import datetime

import jwt

from src.auth import SECRET_KEY

# O "autor" que fica gravado no log de alterações quando se usa o token de teste
AUTOR_TESTE = "utilizador_teste"


def criar_token_teste(teste=None, validade=8, perfil="administrador"):
    """Devolve um token de sessão para os testes.

    teste: o próprio teste (self); aceita-se só para os testes poderem passá-lo.
    validade: duração em horas. Um valor negativo (ex.: -1) dá um token já expirado,
        útil para testar que uma sessão caducada é recusada.
    perfil: perfil do utilizador de teste (por defeito, administrador, que pode tudo).
    """
    agora = datetime.datetime.now(datetime.timezone.utc)
    conteudo = {
        "sub": AUTOR_TESTE,
        "perfil": perfil,
        "iat": agora,
        "exp": agora + datetime.timedelta(hours=validade),
        "iss": "autoxpert",
    }
    return jwt.encode(conteudo, SECRET_KEY, algorithm="HS256")
