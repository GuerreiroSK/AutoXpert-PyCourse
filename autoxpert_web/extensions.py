from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# Instância única do SQLAlchemy, partilhada por app.py e models.py
# (evita a importação circular app <-> models)
db = SQLAlchemy()
migrate = Migrate()
