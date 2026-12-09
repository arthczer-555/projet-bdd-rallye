# Pages de consultation (profils visiteur et organisateur)

from flask import Blueprint, render_template, request, abort
from flask_login import login_required
from sqlalchemy import text, or_

from models import db, Rallye, Etape, Personne, Concurrent
import requetes

public = Blueprint('public', __name__)


@public.route('/')
@login_required
def index():
    nom = request.args.get('nom', '')
    query = Rallye.query.order_by(Rallye.nom, Rallye.annee.desc())
    if nom:
        query = query.filter_by(nom=nom)
    noms = db.session.execute(text("SELECT DISTINCT nom FROM rallye ORDER BY nom")).scalars().all()
    return render_template('index.html', rallyes=query.all(), noms=noms, nom=nom)


@public.route('/rallye/<int:id_rallye>')
@login_required
def rallye(id_rallye):
    r = db.get_or_404(Rallye, id_rallye)
    return render_template('rallye.html', rallye=r)


@public.route('/etape/<int:id_etape>')
@login_required
def etape(id_etape):
    et = db.get_or_404(Etape, id_etape)
    classement = db.session.execute(
        text("SELECT * FROM v_resultat_etape WHERE id_etape = :id ORDER BY disqualifie, temps"),
        {'id': id_etape}).mappings().all()
    return render_template('etape.html', etape=et, classement=classement)


@public.route('/concurrents')
@login_required
def concurrents():
    q = request.args.get('q', '').strip()
    query = Concurrent.query.join(Personne)
    if q:
        query = query.filter(or_(Personne.nom.ilike(f'%{q}%'), Personne.prenom.ilike(f'%{q}%')))
    liste = query.order_by(Personne.nom, Personne.prenom).limit(100).all()
    return render_template('concurrents.html', concurrents=liste, q=q)


@public.route('/concurrent/<int:id_personne>')
@login_required
def concurrent(id_personne):
    c = db.get_or_404(Concurrent, id_personne)
    participations = db.session.execute(
        text("SELECT * FROM v_participant WHERE id_personne = :id ORDER BY annee DESC, rallye"),
        {'id': id_personne}).mappings().all()
    nb = db.session.execute(text("SELECT nb_participations(:id)"), {'id': id_personne}).scalar()
    return render_template('concurrent.html', concurrent=c, participations=participations, nb=nb)


@public.route('/requetes')
@login_required
def liste_requetes():
    return render_template('requetes.html', requetes=requetes.REQUETES)


@public.route('/requetes/<int:num>')
@login_required
def requete(num):
    if num not in requetes.REQUETES:
        abort(404)
    titre, defauts, sql = requetes.REQUETES[num]

    # valeurs du formulaire, sinon valeurs par défaut
    params = {}
    for cle, defaut in defauts.items():
        params[cle] = request.args.get(cle, defaut, type=type(defaut))

    colonnes, lignes = requetes.executer(num, params)
    return render_template('requete.html', num=num, titre=titre, sql=sql, params=params,
                           colonnes=colonnes, lignes=lignes, libelles=requetes.LIBELLES,
                           choix=requetes.choix_parametres())
