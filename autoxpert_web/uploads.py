# uploads.py — guardar fotos enviadas pelos utilizadores (Sessão 7).
# Uso (numa rota):  nome = guardar_foto(form.foto.data)
import os
import uuid

from flask import current_app
from werkzeug.utils import secure_filename

# Só imagens. O FileAllowed do formulário já recusa o resto, mas a validação do
# formulário pode ser contornada (ex.: um pedido feito à mão), por isso repetimos
# a verificação aqui, que é o último passo antes de escrever no disco.
EXTENSOES_PERMITIDAS = ("jpg", "jpeg", "png", "webp")


def guardar_foto(ficheiro):
    """Guarda a foto na pasta UPLOAD_FOLDER e devolve o nome com que ficou guardada.

    - Sem ficheiro (campo vazio) devolve None: a foto é opcional.
    - Ficheiro que não seja uma imagem permitida levanta ValueError (e não guarda nada).
    """
    if ficheiro is None or not getattr(ficheiro, "filename", ""):
        return None

    # secure_filename tira barras, ".." e caracteres perigosos ("../../etc/x.png"
    # passaria a "etc_x.png"), para o nome nunca apontar para fora da pasta.
    nome_limpo = secure_filename(ficheiro.filename)
    extensao = nome_limpo.rsplit(".", 1)[1].lower() if "." in nome_limpo else ""
    if extensao not in EXTENSOES_PERMITIDAS:
        raise ValueError("Tipo de ficheiro não permitido. Use JPG, PNG ou WEBP.")

    # O nome final é um UUID aleatório: duas fotos com o mesmo nome ("foto.jpg")
    # não se sobrepõem, o nome não pode ser adivinhado e não guardamos o nome original
    # (que pode ter dados pessoais). Só a extensão, para o browser saber o tipo.
    nome_final = f"{uuid.uuid4().hex}.{extensao}"

    pasta = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(pasta, exist_ok=True)
    ficheiro.save(os.path.join(pasta, nome_final))
    return nome_final
