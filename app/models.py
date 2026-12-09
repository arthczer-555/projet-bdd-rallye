# Modèles SQLAlchemy : ils reprennent les tables créées par les scripts sql/
# (on n'utilise pas db.create_all, la base est créée par sql/01_tables.sql)

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


# tables d'association sans attribut
traverse = db.Table('traverse',
    db.Column('id_etape', db.Integer, db.ForeignKey('etape.id_etape'), primary_key=True),
    db.Column('code_pays', db.String(2), db.ForeignKey('pays.code'), primary_key=True))

organise = db.Table('organise',
    db.Column('id_personne', db.Integer, db.ForeignKey('organisateur.id_personne'), primary_key=True),
    db.Column('id_rallye', db.Integer, db.ForeignKey('rallye.id_rallye'), primary_key=True))

sponsorise_rallye = db.Table('sponsorise_rallye',
    db.Column('id_sponsor', db.Integer, db.ForeignKey('sponsor.id_sponsor'), primary_key=True),
    db.Column('id_rallye', db.Integer, db.ForeignKey('rallye.id_rallye'), primary_key=True))

fournit = db.Table('fournit',
    db.Column('id_fournisseur', db.Integer, db.ForeignKey('fournisseur.id_fournisseur'), primary_key=True),
    db.Column('id_rallye', db.Integer, db.ForeignKey('rallye.id_rallye'), primary_key=True))

regroupe = db.Table('regroupe',
    db.Column('id_equipe', db.Integer, db.ForeignKey('equipe.id_equipe'), primary_key=True),
    db.Column('id_marque', db.Integer, db.ForeignKey('marque.id_marque'), primary_key=True))

sponsorise_equipe = db.Table('sponsorise_equipe',
    db.Column('id_sponsor', db.Integer, db.ForeignKey('sponsor.id_sponsor'), primary_key=True),
    db.Column('id_equipe', db.Integer, db.ForeignKey('equipe.id_equipe'), primary_key=True))

compose = db.Table('compose',
    db.Column('id_equipage', db.Integer, db.ForeignKey('equipage.id_equipage'), primary_key=True),
    db.Column('id_personne', db.Integer, db.ForeignKey('concurrent.id_personne'), primary_key=True))


class Pays(db.Model):
    __tablename__ = 'pays'
    code = db.Column(db.String(2), primary_key=True)
    nom = db.Column(db.String(60), nullable=False)


class Marque(db.Model):
    __tablename__ = 'marque'
    id_marque = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(50), nullable=False)


class Sponsor(db.Model):
    __tablename__ = 'sponsor'
    id_sponsor = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)


class Fournisseur(db.Model):
    __tablename__ = 'fournisseur'
    id_fournisseur = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    type_fourniture = db.Column(db.String(50), nullable=False)


class Rallye(db.Model):
    __tablename__ = 'rallye'
    id_rallye = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    annee = db.Column(db.Integer, nullable=False)

    # passive_deletes : les suppressions en cascade sont faites par PostgreSQL
    etapes = db.relationship('Etape', back_populates='rallye', order_by='Etape.numero',
                             cascade='all, delete-orphan', passive_deletes=True)
    equipages = db.relationship('Equipage', back_populates='rallye', order_by='Equipage.numero',
                                cascade='all, delete-orphan', passive_deletes=True)
    sponsors = db.relationship('Sponsor', secondary=sponsorise_rallye, order_by='Sponsor.nom')
    fournisseurs = db.relationship('Fournisseur', secondary=fournit, order_by='Fournisseur.nom')
    organisateurs = db.relationship('Organisateur', secondary=organise)


class Etape(db.Model):
    __tablename__ = 'etape'
    id_etape = db.Column(db.Integer, primary_key=True)
    id_rallye = db.Column(db.Integer, db.ForeignKey('rallye.id_rallye'), nullable=False)
    numero = db.Column(db.Integer, nullable=False)
    ville_depart = db.Column(db.String(60), nullable=False)
    ville_arrivee = db.Column(db.String(60), nullable=False)
    distance_km = db.Column(db.Numeric(6, 1), nullable=False)
    type_etape = db.Column(db.String(10), nullable=False)
    heure_ouverture = db.Column(db.Time)
    heure_fermeture = db.Column(db.Time)

    rallye = db.relationship('Rallye', back_populates='etapes')
    pays = db.relationship('Pays', secondary=traverse, order_by='Pays.nom', lazy='selectin')
    resultats = db.relationship('Resultat', back_populates='etape',
                                cascade='all, delete-orphan', passive_deletes=True)


class Personne(db.Model):
    __tablename__ = 'personne'
    id_personne = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(50), nullable=False)
    prenom = db.Column(db.String(50), nullable=False)
    adresse_rue = db.Column(db.String(100), nullable=False)
    adresse_cp = db.Column(db.String(10), nullable=False)
    adresse_ville = db.Column(db.String(60), nullable=False)
    adresse_pays = db.Column(db.String(60), nullable=False)

    concurrent = db.relationship('Concurrent', back_populates='personne', uselist=False,
                                 cascade='all, delete-orphan', passive_deletes=True)
    organisateur = db.relationship('Organisateur', back_populates='personne', uselist=False,
                                   cascade='all, delete-orphan', passive_deletes=True)


class Concurrent(db.Model):
    __tablename__ = 'concurrent'
    id_personne = db.Column(db.Integer, db.ForeignKey('personne.id_personne'), primary_key=True)
    nationalite = db.Column(db.String(50), nullable=False)

    personne = db.relationship('Personne', back_populates='concurrent', lazy='joined')
    equipages = db.relationship('Equipage', secondary=compose, back_populates='concurrents')


class Organisateur(db.Model):
    __tablename__ = 'organisateur'
    id_personne = db.Column(db.Integer, db.ForeignKey('personne.id_personne'), primary_key=True)
    fonction = db.Column(db.String(50), nullable=False)

    personne = db.relationship('Personne', back_populates='organisateur', lazy='joined')


class Equipe(db.Model):
    __tablename__ = 'equipe'
    id_equipe = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    budget = db.Column(db.Numeric(12, 2), nullable=False)
    type_equipe = db.Column(db.String(12), nullable=False)
    id_marque = db.Column(db.Integer, db.ForeignKey('marque.id_marque'))

    marque = db.relationship('Marque')                                    # équipe officielle
    marques = db.relationship('Marque', secondary=regroupe, order_by='Marque.nom')   # association
    sponsors = db.relationship('Sponsor', secondary=sponsorise_equipe, order_by='Sponsor.nom')
    # 'all' : on laisse PostgreSQL refuser la suppression d'une équipe qui a des équipages
    equipages = db.relationship('Equipage', back_populates='equipe', passive_deletes='all')


class Equipage(db.Model):
    __tablename__ = 'equipage'
    id_equipage = db.Column(db.Integer, primary_key=True)
    id_rallye = db.Column(db.Integer, db.ForeignKey('rallye.id_rallye'), nullable=False)
    numero = db.Column(db.Integer, nullable=False)
    id_equipe = db.Column(db.Integer, db.ForeignKey('equipe.id_equipe'), nullable=False)

    rallye = db.relationship('Rallye', back_populates='equipages')
    equipe = db.relationship('Equipe', back_populates='equipages', lazy='joined')
    vehicule = db.relationship('Vehicule', back_populates='equipage', uselist=False, lazy='joined',
                               cascade='all, delete-orphan', passive_deletes=True)
    concurrents = db.relationship('Concurrent', secondary=compose, back_populates='equipages',
                                  lazy='selectin')
    resultats = db.relationship('Resultat', back_populates='equipage',
                                cascade='all, delete-orphan', passive_deletes=True)


class Vehicule(db.Model):
    __tablename__ = 'vehicule'
    id_vehicule = db.Column(db.Integer, primary_key=True)
    num_serie = db.Column(db.String(30), nullable=False)
    num_course = db.Column(db.Integer, nullable=False)
    cylindree = db.Column(db.Integer, nullable=False)
    categorie = db.Column(db.String(10), nullable=False)
    id_marque = db.Column(db.Integer, db.ForeignKey('marque.id_marque'), nullable=False)
    id_equipage = db.Column(db.Integer, db.ForeignKey('equipage.id_equipage'), nullable=False)

    marque = db.relationship('Marque', lazy='joined')
    equipage = db.relationship('Equipage', back_populates='vehicule')


class Resultat(db.Model):
    __tablename__ = 'resultat'
    id_equipage = db.Column(db.Integer, db.ForeignKey('equipage.id_equipage'), primary_key=True)
    id_etape = db.Column(db.Integer, db.ForeignKey('etape.id_etape'), primary_key=True)
    temps = db.Column(db.Interval)
    heure_arrivee = db.Column(db.Time)
    disqualifie = db.Column(db.Boolean, nullable=False, default=False)

    equipage = db.relationship('Equipage', back_populates='resultats')
    etape = db.relationship('Etape', back_populates='resultats')


class Utilisateur(UserMixin, db.Model):
    __tablename__ = 'utilisateur'
    id_utilisateur = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(30), nullable=False)
    mot_de_passe = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(15), nullable=False)

    def get_id(self):
        return str(self.id_utilisateur)
