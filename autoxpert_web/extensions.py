from flask_sqlalchemy import SQLAlchemy

# Instância única do SQLAlchemy, partilhada por app.py e models.py
# (evita a importação circular app <-> models)
db = SQLAlchemy()
