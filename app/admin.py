# Pages d'administration (profil organisateur) : ajout, modification, suppression

from datetime import datetime, timedelta

from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from models import (db, Rallye, Etape, Pays, Personne, Concurrent, Organisateur, Equipe, Marque,
                    Equipage, Vehicule, Resultat, Sponsor, Fournisseur)
from auth import organisateur_requis

admin = Blueprint('admin', __name__)

# messages en français pour les contraintes les plus courantes
MESSAGES = {
    'rallye_nom_annee_key': 'Ce rallye existe déjà pour cette année.',
    'etape_id_rallye_numero_key': "Ce numéro d'étape existe déjà dans ce rallye.",
    'ck_etape_tranche': "Une spéciale doit avoir une tranche horaire (ouverture avant fermeture), une liaison non.",
    'equipe_nom_key': 'Une équipe porte déjà ce nom.',
    'ck_equipe_marque': "Une équipe officielle doit avoir une marque, une association non.",
    'equipage_id_rallye_numero_key': "Ce numéro d'équipage existe déjà dans ce rallye.",
    'equipage_id_equipe_fkey': 'Impossible de supprimer cette équipe : elle a des équipages.',
    'vehicule_num_serie_key': 'Ce numéro de série est déjà utilisé.',
    'vehicule_id_marque_fkey': 'Impossible de supprimer cette marque : elle est utilisée.',
    'equipe_id_marque_fkey': 'Impossible de supprimer cette marque : elle est utilisée.',
    'regroupe_id_marque_fkey': 'Impossible de supprimer cette marque : elle est utilisée.',
    'sponsor_nom_key': 'Ce sponsor existe déjà.',
    'fournisseur_nom_key': 'Ce fournisseur existe déjà.',
    'marque_nom_key': 'Cette marque existe déjà.',
}


def erreur_bdd(e):
    # annule la transaction et affiche le message de PostgreSQL (contrainte ou trigger)
    db.session.rollback()
    diag = e.orig.diag
    flash(MESSAGES.get(diag.constraint_name, diag.message_primary), 'danger')


def lire_heure(texte):
    if not texte:
        return None
    return datetime.strptime(texte[:5], '%H:%M').time()


def lire_duree(texte):
    # "h:mm:ss" -> timedelta
    h, m, s = (int(x) for x in texte.split(':'))
    return timedelta(hours=h, minutes=m, seconds=s)


def liste_ids(champ):
    return request.form.getlist(champ, type=int)


@admin.route('/')
@organisateur_requis
def accueil():
    return redirect(url_for('admin.rallyes'))


# Rallyes

@admin.route('/rallyes')
@organisateur_requis
def rallyes():
    liste = Rallye.query.order_by(Rallye.nom, Rallye.annee.desc()).all()
    return render_template('admin/rallyes.html', rallyes=liste)


@admin.route('/rallye/<int:id_rallye>')
@organisateur_requis
def rallye(id_rallye):
    return render_template('admin/rallye.html', rallye=db.get_or_404(Rallye, id_rallye))


@admin.route('/rallye/nouveau', methods=['GET', 'POST'])
@admin.route('/rallye/<int:id_rallye>/modifier', methods=['GET', 'POST'])
@organisateur_requis
def rallye_form(id_rallye=None):
    r = db.get_or_404(Rallye, id_rallye) if id_rallye else Rallye()

    if request.method == 'POST':
        try:
            r.nom = request.form['nom'].strip()
            r.annee = request.form.get('annee', type=int)
            r.sponsors = Sponsor.query.filter(Sponsor.id_sponsor.in_(liste_ids('sponsors'))).all()
            r.fournisseurs = Fournisseur.query.filter(
                Fournisseur.id_fournisseur.in_(liste_ids('fournisseurs'))).all()
            r.organisateurs = Organisateur.query.filter(
                Organisateur.id_personne.in_(liste_ids('organisateurs'))).all()
            db.session.add(r)
            db.session.commit()
            flash('Rallye enregistré.', 'success')
            return redirect(url_for('admin.rallye', id_rallye=r.id_rallye))
        except DBAPIError as e:
            erreur_bdd(e)

    return render_template('admin/rallye_form.html', rallye=r, nouveau=id_rallye is None,
                           sponsors=Sponsor.query.order_by(Sponsor.nom).all(),
                           fournisseurs=Fournisseur.query.order_by(Fournisseur.nom).all(),
                           organisateurs=Organisateur.query.join(Personne).order_by(Personne.nom).all())


@admin.route('/rallye/<int:id_rallye>/supprimer', methods=['POST'])
@organisateur_requis
def rallye_supprimer(id_rallye):
    r = db.get_or_404(Rallye, id_rallye)
    try:
        db.session.delete(r)
        db.session.commit()
        flash('Rallye supprimé.', 'success')
    except DBAPIError as e:
        erreur_bdd(e)
    return redirect(url_for('admin.rallyes'))


# Étapes

@admin.route('/rallye/<int:id_rallye>/etape/nouvelle', methods=['GET', 'POST'])
@admin.route('/etape/<int:id_etape>/modifier', methods=['GET', 'POST'])
@organisateur_requis
def etape_form(id_rallye=None, id_etape=None):
    if id_etape:
        et = db.get_or_404(Etape, id_etape)
        r = et.rallye
    else:
        r = db.get_or_404(Rallye, id_rallye)
        et = Etape(id_rallye=r.id_rallye, numero=len(r.etapes) + 1, type_etape='speciale')

    if request.method == 'POST':
        try:
            et.numero = request.form.get('numero', type=int)
            et.ville_depart = request.form['ville_depart'].strip()
            et.ville_arrivee = request.form['ville_arrivee'].strip()
            et.distance_km = request.form.get('distance_km', type=float)
            et.type_etape = request.form['type_etape']
            if et.type_etape == 'speciale':
                et.heure_ouverture = lire_heure(request.form.get('heure_ouverture'))
                et.heure_fermeture = lire_heure(request.form.get('heure_fermeture'))
            else:
                et.heure_ouverture = et.heure_fermeture = None
            et.pays = Pays.query.filter(Pays.code.in_(request.form.getlist('pays'))).all()

            if not et.pays:
                db.session.rollback()
                flash('Une étape traverse au moins un pays.', 'danger')
            else:
                db.session.add(et)
                db.session.commit()
                flash('Étape enregistrée.', 'success')
                return redirect(url_for('admin.rallye', id_rallye=r.id_rallye))
        except DBAPIError as e:
            erreur_bdd(e)

    return render_template('admin/etape_form.html', etape=et, rallye=r, nouveau=id_etape is None,
                           pays=Pays.query.order_by(Pays.nom).all())


@admin.route('/etape/<int:id_etape>/supprimer', methods=['POST'])
@organisateur_requis
def etape_supprimer(id_etape):
    et = db.get_or_404(Etape, id_etape)
    id_rallye = et.id_rallye
    try:
        db.session.delete(et)
        db.session.commit()
        flash('Étape supprimée.', 'success')
    except DBAPIError as e:
        erreur_bdd(e)
    return redirect(url_for('admin.rallye', id_rallye=id_rallye))


@admin.route('/etape/<int:id_etape>/resultats', methods=['GET', 'POST'])
@organisateur_requis
def resultats(id_etape):
    et = db.get_or_404(Etape, id_etape)
    existants = {res.id_equipage: res for res in et.resultats}

    if request.method == 'POST':
        try:
            for eq in et.rallye.equipages:
                i = eq.id_equipage
                temps = request.form.get(f'temps_{i}', '').strip()
                abandon = f'abandon_{i}' in request.form
                res = existants.get(i)

                # rien de saisi : on supprime l'éventuel résultat
                if not temps and not abandon:
                    if res:
                        db.session.delete(res)
                    continue

                if res is None:
                    res = Resultat(id_equipage=i, id_etape=et.id_etape)
                    db.session.add(res)
                res.temps = None if abandon else lire_duree(temps)
                res.heure_arrivee = None if abandon else lire_heure(request.form.get(f'arrivee_{i}'))
                # le trigger met disqualifie à true si l'arrivée est hors délai
                res.disqualifie = f'disqualifie_{i}' in request.form

            db.session.commit()
            flash('Résultats enregistrés.', 'success')
            return redirect(url_for('admin.resultats', id_etape=id_etape))
        except ValueError:
            db.session.rollback()
            flash('Temps invalide : utiliser le format h:mm:ss.', 'danger')
        except DBAPIError as e:
            erreur_bdd(e)

    return render_template('admin/resultats.html', etape=et, resultats=existants)


# Équipages

@admin.route('/rallye/<int:id_rallye>/equipage/nouveau', methods=['GET', 'POST'])
@admin.route('/equipage/<int:id_equipage>/modifier', methods=['GET', 'POST'])
@organisateur_requis
def equipage_form(id_rallye=None, id_equipage=None):
    if id_equipage:
        eq = db.get_or_404(Equipage, id_equipage)
        r = eq.rallye
        v = eq.vehicule
    else:
        r = db.get_or_404(Rallye, id_rallye)
        eq = Equipage(id_rallye=r.id_rallye, numero=len(r.equipages) + 1)
        v = Vehicule()

    if request.method == 'POST':
        try:
            ids = [request.form.get('concurrent1', type=int), request.form.get('concurrent2', type=int)]
            if None in ids or ids[0] == ids[1]:
                raise ValueError

            eq.numero = request.form.get('numero', type=int)
            eq.id_equipe = request.form.get('id_equipe', type=int)
            v.num_serie = request.form['num_serie'].strip()
            v.num_course = request.form.get('num_course', type=int)
            v.cylindree = request.form.get('cylindree', type=int)
            v.categorie = request.form['categorie']
            v.id_marque = request.form.get('id_marque', type=int)

            db.session.add(eq)
            eq.vehicule = v
            eq.concurrents = Concurrent.query.filter(Concurrent.id_personne.in_(ids)).all()
            db.session.commit()
            flash('Équipage enregistré.', 'success')
            return redirect(url_for('admin.rallye', id_rallye=r.id_rallye))
        except ValueError:
            db.session.rollback()
            flash('Il faut choisir deux concurrents différents.', 'danger')
        except DBAPIError as e:
            erreur_bdd(e)

    concurrents = db.session.execute(text("""
        SELECT c.id_personne, p.nom, p.prenom FROM concurrent c
        JOIN personne p ON p.id_personne = c.id_personne
        ORDER BY p.nom, p.prenom""")).all()
    return render_template('admin/equipage_form.html', equipage=eq, vehicule=v, rallye=r,
                           nouveau=id_equipage is None,
                           ids_concurrents=[c.id_personne for c in eq.concurrents],
                           concurrents=concurrents,
                           equipes=Equipe.query.order_by(Equipe.nom).all(),
                           marques=Marque.query.order_by(Marque.nom).all())


@admin.route('/equipage/<int:id_equipage>/supprimer', methods=['POST'])
@organisateur_requis
def equipage_supprimer(id_equipage):
    eq = db.get_or_404(Equipage, id_equipage)
    id_rallye = eq.id_rallye
    try:
        db.session.delete(eq)
        db.session.commit()
        flash('Équipage supprimé.', 'success')
    except DBAPIError as e:
        erreur_bdd(e)
    return redirect(url_for('admin.rallye', id_rallye=id_rallye))


# Équipes

@admin.route('/equipes')
@organisateur_requis
def equipes():
    return render_template('admin/equipes.html', equipes=Equipe.query.order_by(Equipe.nom).all())


@admin.route('/equipe/nouvelle', methods=['GET', 'POST'])
@admin.route('/equipe/<int:id_equipe>/modifier', methods=['GET', 'POST'])
@organisateur_requis
def equipe_form(id_equipe=None):
    e = db.get_or_404(Equipe, id_equipe) if id_equipe else Equipe(type_equipe='officielle')

    if request.method == 'POST':
        try:
            e.nom = request.form['nom'].strip()
            e.budget = request.form.get('budget', type=float)
            e.type_equipe = request.form['type_equipe']
            if e.type_equipe == 'officielle':
                e.id_marque = request.form.get('id_marque', type=int)
                e.marques = []
            else:
                e.id_marque = None
                e.marques = Marque.query.filter(Marque.id_marque.in_(liste_ids('marques'))).all()
            e.sponsors = Sponsor.query.filter(Sponsor.id_sponsor.in_(liste_ids('sponsors'))).all()

            if e.type_equipe == 'association' and len(e.marques) < 2:
                db.session.rollback()
                flash('Une association regroupe au moins 2 marques.', 'danger')
            else:
                db.session.add(e)
                db.session.commit()
                flash('Équipe enregistrée.', 'success')
                return redirect(url_for('admin.equipes'))
        except DBAPIError as err:
            erreur_bdd(err)

    return render_template('admin/equipe_form.html', equipe=e, nouveau=id_equipe is None,
                           marques=Marque.query.order_by(Marque.nom).all(),
                           sponsors=Sponsor.query.order_by(Sponsor.nom).all())


@admin.route('/equipe/<int:id_equipe>/supprimer', methods=['POST'])
@organisateur_requis
def equipe_supprimer(id_equipe):
    e = db.get_or_404(Equipe, id_equipe)
    try:
        db.session.delete(e)
        db.session.commit()
        flash('Équipe supprimée.', 'success')
    except DBAPIError as err:
        erreur_bdd(err)
    return redirect(url_for('admin.equipes'))


# Concurrents

@admin.route('/concurrents')
@organisateur_requis
def concurrents():
    q = request.args.get('q', '').strip()
    query = Concurrent.query.join(Personne)
    if q:
        query = query.filter(Personne.nom.ilike(f'%{q}%'))
    liste = query.order_by(Personne.nom, Personne.prenom).limit(50).all()
    return render_template('admin/concurrents.html', concurrents=liste, q=q)


@admin.route('/concurrent/nouveau', methods=['GET', 'POST'])
@admin.route('/concurrent/<int:id_personne>/modifier', methods=['GET', 'POST'])
@organisateur_requis
def concurrent_form(id_personne=None):
    c = db.get_or_404(Concurrent, id_personne) if id_personne else Concurrent(personne=Personne())

    if request.method == 'POST':
        try:
            p = c.personne
            p.nom = request.form['nom'].strip()
            p.prenom = request.form['prenom'].strip()
            p.adresse_rue = request.form['adresse_rue'].strip()
            p.adresse_cp = request.form['adresse_cp'].strip()
            p.adresse_ville = request.form['adresse_ville'].strip()
            p.adresse_pays = request.form['adresse_pays'].strip()
            c.nationalite = request.form['nationalite'].strip()
            db.session.add(c)
            db.session.commit()
            flash('Concurrent enregistré.', 'success')
            return redirect(url_for('admin.concurrents', q=p.nom))
        except DBAPIError as e:
            erreur_bdd(e)

    return render_template('admin/concurrent_form.html', concurrent=c, nouveau=id_personne is None)


@admin.route('/concurrent/<int:id_personne>/supprimer', methods=['POST'])
@organisateur_requis
def concurrent_supprimer(id_personne):
    c = db.get_or_404(Concurrent, id_personne)
    if c.equipages:
        flash('Impossible de supprimer un concurrent qui a déjà participé à un rallye.', 'danger')
        return redirect(url_for('admin.concurrents'))

    # si la personne est aussi organisateur, on ne supprime que la partie concurrent
    if c.personne.organisateur:
        db.session.delete(c)
    else:
        db.session.delete(c.personne)
    db.session.commit()
    flash('Concurrent supprimé.', 'success')
    return redirect(url_for('admin.concurrents'))


# Sponsors, fournisseurs et marques

MODELES = {'sponsor': Sponsor, 'fournisseur': Fournisseur, 'marque': Marque}


@admin.route('/autres', methods=['GET', 'POST'])
@organisateur_requis
def autres():
    if request.method == 'POST':
        quoi = request.form['quoi']
        nom = request.form['nom'].strip()
        try:
            if quoi == 'sponsor':
                db.session.add(Sponsor(nom=nom))
            elif quoi == 'fournisseur':
                db.session.add(Fournisseur(nom=nom, type_fourniture=request.form['type_fourniture'].strip()))
            elif quoi == 'marque':
                db.session.add(Marque(nom=nom))
            db.session.commit()
            flash(f'{nom} ajouté.', 'success')
        except DBAPIError as e:
            erreur_bdd(e)
        return redirect(url_for('admin.autres'))

    return render_template('admin/autres.html',
                           sponsors=Sponsor.query.order_by(Sponsor.nom).all(),
                           fournisseurs=Fournisseur.query.order_by(Fournisseur.nom).all(),
                           marques=Marque.query.order_by(Marque.nom).all())


@admin.route('/autres/<quoi>/<int:id_objet>/supprimer', methods=['POST'])
@organisateur_requis
def autre_supprimer(quoi, id_objet):
    if quoi not in MODELES:
        abort(404)
    obj = db.get_or_404(MODELES[quoi], id_objet)
    try:
        db.session.delete(obj)
        db.session.commit()
        flash('Supprimé.', 'success')
    except DBAPIError as e:
        erreur_bdd(e)
    return redirect(url_for('admin.autres'))
