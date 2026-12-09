from functools import wraps

from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash

from models import Utilisateur

auth = Blueprint('auth', __name__)


def organisateur_requis(f):
    # pages réservées au profil organisateur
    @wraps(f)
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.role != 'organisateur':
            abort(403)
        return f(*args, **kwargs)
    return wrapper


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        u = Utilisateur.query.filter_by(login=request.form['login']).first()
        if u and check_password_hash(u.mot_de_passe, request.form['mot_de_passe']):
            login_user(u)
            return redirect(url_for('public.index'))
        flash('Identifiant ou mot de passe incorrect', 'danger')
    return render_template('login.html')


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
