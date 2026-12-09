# Application web du projet Rallye
# Lancement : python app/app.py  (puis http://127.0.0.1:8000)

import os
from datetime import time, timedelta

from flask import Flask
from flask_login import LoginManager

from models import db, Utilisateur
from auth import auth
from public import public
from admin import admin

app = Flask(__name__)
# même variable que le notebook ; on précise le pilote psycopg2 pour SQLAlchemy
url = os.environ.get('DATABASE_URL', 'postgresql://localhost/rallye')
app.config['SQLALCHEMY_DATABASE_URI'] = url.replace('postgresql://', 'postgresql+psycopg2://', 1)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'cle-de-dev')
# SQL_ECHO=1 pour afficher dans le terminal les requêtes générées par l'ORM
app.config['SQLALCHEMY_ECHO'] = os.environ.get('SQL_ECHO') == '1'

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Connectez-vous pour accéder au site.'
login_manager.login_message_category = 'warning'


@login_manager.user_loader
def charger_utilisateur(id_utilisateur):
    return db.session.get(Utilisateur, int(id_utilisateur))


app.register_blueprint(auth)
app.register_blueprint(public)
app.register_blueprint(admin, url_prefix='/admin')


# filtres pour l'affichage dans les templates

@app.template_filter('duree')
def duree(valeur):
    if valeur is None:
        return ''
    s = int(valeur.total_seconds())
    return f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}'


@app.template_filter('heure')
def heure(valeur):
    return valeur.strftime('%H:%M') if valeur else ''


@app.template_filter('type_etape')
def type_etape(valeur):
    return 'spéciale' if valeur == 'speciale' else valeur


@app.template_filter('cellule')
def cellule(valeur):
    if valeur is None:
        return '-'
    if isinstance(valeur, bool):
        return 'oui' if valeur else 'non'
    if isinstance(valeur, timedelta):
        return duree(valeur)
    if isinstance(valeur, time):
        return heure(valeur)
    return valeur


if __name__ == '__main__':
    # port 8000 : sur macOS le port 5000 est pris par AirPlay
    app.run(debug=True, port=8000)
