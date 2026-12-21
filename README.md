# DivPortal API

Nous avons développé DivPortal API en Python avec Flask pour fournir les services HTTP de notre plateforme de distribution de logiciels : inscription, connexion, consultation du catalogue et affichage des détails d'un logiciel.

Nous utilisons SQLite pour le stockage relationnel et renvoyons les données au format JSON. CORS est configuré pour notre client web local, exécuté sur `http://localhost:3000`.

> Dans cette version, nous exposons les fonctionnalités décrites dans les routes ci-dessous. Certaines tables et certains scripts préparent des fonctionnalités que nous n'avons pas encore reliées à l'API HTTP.

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Architecture](#architecture)
- [Technologies](#technologies)
- [Structure du dépôt](#structure-du-dépôt)
- [Modèle de données](#modèle-de-données)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Configuration](#configuration)
- [Démarrage](#démarrage)
- [API HTTP](#api-http)
- [Initialisation et administration de la base](#initialisation-et-administration-de-la-base)
- [Intégration Stripe](#intégration-stripe)
- [Tests](#tests)
- [Points à renforcer](#points-à-renforcer)
- [Déploiement](#déploiement)
- [Dépannage](#dépannage)
- [Licence](#licence)

## Fonctionnalités

- Inscription d'un utilisateur avec contrôle de l'e-mail et du nom d'utilisateur.
- Stockage du mot de passe sous forme d'empreinte SHA-256.
- Connexion par e-mail et mot de passe.
- Émission d'un jeton JWT pour les opérations authentifiées.
- Catalogue de logiciels regroupé par catégorie.
- Chargement détaillé d'un logiciel, avec description, prix, évaluations, logo et images encodées en Base64.
- Stockage local dans SQLite.
- Limitation du débit globale.
- Protection CSRF fournie par Flask-WTF.
- Headers de sécurité CSP sur chaque réponse.
- Assistance CORS limitée à l'origine locale du frontend.

## Architecture

```text
Client HTTP / navigateur
          |
          v
      Flask app
          |
          +--> Flask-RESTful : routes /register, /login, /load
          |
          +--> JWT : jeton d'authentification
          |
          +--> CSRFProtect : protection des formulaires
          |
          +--> Flask-Limiter : limitation des requêtes
          |
          v
      SQLite
 db_DivPortal.db
```

Nous regroupons dans `app.py` l'initialisation de l'application, les ressources REST et l'accès à SQLite. Nous utilisons `db_creator.py` pour créer le schéma, `db_init.py` pour insérer les données initiales et `addSoftware.py` pour ajouter un logiciel de manière interactive.

## Technologies

| Technologie | Usage |
|---|---|
| Python | Langage principal |
| Flask | Serveur HTTP et application WSGI |
| Flask-RESTful | Organisation des ressources REST |
| Flask-Cors | Gestion CORS |
| Flask-WTF | CSRF |
| Flask-Limiter | Limitation du nombre de requêtes |
| python-decouple | Chargement des variables d'environnement |
| PyJWT | Création et validation des jetons JWT |
| SQLite | Base de données locale |
| Stripe Python SDK | Scripts expérimentaux de création et consultation de produits |

Nous n'avons pas encore ajouté de manifeste de dépendances (`requirements.txt` ou `pyproject.toml`). Pour installer les bibliothèques nécessaires, utilisez les paquets suivants :

```text
Flask
Flask-RESTful
Flask-Cors
python-decouple
Flask-Limiter
Flask-WTF
PyJWT
Stripe
```

## Structure du dépôt

```text
.
├── app.py                  Application Flask et ressources REST
├── db_creator.py           Création des tables SQLite
├── db_init.py              Données initiales de démonstration
├── addSoftware.py          Assistant interactif d'ajout de logiciel
├── db_DivPortal.db         Base SQLite du projet
├── launch                  Commande de lancement Flask
├── Tests/
│   ├── Test_encoding_base64.py
│   ├── test_add_product.py
│   └── tests_stripe.py
├── env/                    Environnement virtuel Windows déjà présent
├── .env                    Configuration locale
└── README.md
```

Nous conservons `env/` et `.idea/` comme artefacts locaux de développement ; ils ne sont pas nécessaires pour installer ou exécuter l'application.

## Modèle de données

### `Users`

| Colonne | Type | Description |
|---|---|---|
| `id` | INTEGER PK | Identifiant utilisateur |
| `Username` | VARCHAR(50) | Nom d'utilisateur |
| `Email` | VARCHAR(50) | Adresse e-mail |
| `Password` | VARCHAR(256) | Empreinte SHA-256 du mot de passe |
| `DateCreation` | DATETIME | Date de création |
| `LastConnexion` | DATETIME | Dernière connexion |
| `LastIp` | VARCHAR(50) | Adresse IP de connexion |

### `Category`

| Colonne | Type | Description |
|---|---|---|
| `id` | INTEGER PK | Identifiant de catégorie |
| `Name` | TEXT | Nom affiché |

### `Software`

| Colonne | Type | Description |
|---|---|---|
| `IdSoftware` | INTEGER PK | Identifiant logiciel |
| `SoftwarePath` | TEXT | Chemin vers le binaire ou l'archive |
| `ImagesPath` | TEXT | Dossier contenant les images |
| `ImageCard` | TEXT | Chemin de l'image de carte |
| `Logo` | TEXT | Chemin du logo |
| `Name` | VARCHAR(50) | Nom |
| `Version` | VARCHAR(20) | Version |
| `Description` | TEXT | Description |
| `Price` | FLOAT | Prix |
| `IdCategory` | INTEGER FK | Catégorie |
| `IdSoftwareStripe` | VARCHAR(50) | Identifiant Stripe prévu |
| `IdUser` | INTEGER FK | Utilisateur propriétaire prévu |

### `DownloadedSoftwares`

| Colonne | Type | Description |
|---|---|---|
| `idDownloadedSoftware` | INTEGER PK | Identifiant de la ligne |
| `idDownloaded` | INTEGER FK | Logiciel téléchargé |
| `idUser` | INTEGER FK | Utilisateur |
| `Rating` | FLOAT | Note |
| `Comment` | TEXT | Commentaire |

### `Rating`

Table indépendante créée pour stocker un utilisateur, un commentaire et une note.

### `Images`

Table indépendante destinée à référencer des chemins d'image.

Nous déclarons certaines clés étrangères dans le schéma. Pour que SQLite les applique, chaque connexion doit activer `PRAGMA foreign_keys` ; nous ne l'activons pas encore dans l'application.

## Prérequis

- Python 3.8 ou supérieur recommandé.
- `pip`.
- Accès en écriture au dossier du projet.
- Navigateur ou outil HTTP tel que `curl`.
- Une clé Stripe uniquement pour exécuter les scripts Stripe.

## Installation

Depuis la racine du dépôt :

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install Flask Flask-RESTful Flask-Cors python-decouple Flask-Limiter Flask-WTF PyJWT stripe
```

Sous Windows PowerShell :

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install Flask Flask-RESTful Flask-Cors python-decouple Flask-Limiter Flask-WTF PyJWT stripe
```

L'enregistrement d'un environnement virtuel non suivi est recommandé. En particulier, ne réutilisez pas directement l'ancien dossier `env/`, car il contient des exécutables Windows et des bibliothèques liées à cette plateforme.

## Configuration

Nous configurons l'application avec les variables suivantes :

| Variable | Défaut | Description |
|---|---|---|
| `SECRET_KEY` | Clé de développement encodée dans `app.py` | Secret utilisé par Flask et PyJWT |
| `DATABASE_URI` | `db_DivPortal.db` | Chemin vers la base SQLite |

Fichier `.env` minimal :

```dotenv
SECRET_KEY=<cle-aleatoire-longue>
DATABASE_URI=db_DivPortal.db
```

Générer une clé en environnement Python :

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Nous ne devons jamais commiter `SECRET_KEY`, une clé Stripe ou toute autre donnée sensible. Avant un déploiement, nous remplaçons les secrets de développement et nettoyons l'historique Git si nécessaire.

## Démarrage

### Avec Flask

```bash
export FLASK_APP=app.py
export FLASK_ENV=development
flask run --host=127.0.0.1 --port=5000
```

Sous Windows PowerShell :

```powershell
$env:FLASK_APP = "app.py"
flask run --host=127.0.0.1 --port=5000
```

### Avec Python

```bash
python app.py
```

Avec cette commande, nous lançons le serveur de développement Flask sur `http://127.0.0.1:5000`, avec le débogueur activé.

Nous avons configuré le fichier `launch` pour exécuter :

```text
flask run --host=127.0.0.1 --port=5000
```

## API HTTP

Nous n'avons pas encore intégré Swagger/OpenAPI à l'API.

Toutes les routes sont retournées en JSON. Les méthodes d'inscription et de chargement détaillé utilisent une lecture JSON du corps.

### Inscription

```http
PUT /register
Content-Type: application/json
```

Corps :

```json
{
  "email": "utilisateur@example.com",
  "password": "mot-de-passe",
  "username": "utilisateur"
}
```

Exemple `curl` :

```bash
curl -i -X PUT http://127.0.0.1:5000/register \
  -H "Content-Type: application/json" \
  -d '{"email":"utilisateur@example.com","password":"mot-de-passe","username":"utilisateur"}'
```

Comportement :

- `200` : compte créé.
- `400` : données invalides.
- `404` : adresse e-mail ou nom d'utilisateur déjà utilisé.

La réponse contient un message, un jeton JWT et un jeton CSRF.

### Connexion

```http
POST /login
Content-Type: application/json
```

Corps :

```json
{
  "email": "utilisateur@example.com",
  "password": "mot-de-passe"
}
```

Exemple :

```bash
curl -i -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"utilisateur@example.com","password":"mot-de-passe"}'
```

Comportement :

- `200` : connexion réussie.
- `400` : données invalides.
- `401` : mot de passe incorrect.
- `404` : utilisateur absent.

La réponse contient un message, un jeton JWT et un jeton CSRF.

### Liste du catalogue

```http
GET /load
```

Exemple :

```bash
curl -i http://127.0.0.1:5000/load
```

Cette route joint les tables `Software` et `Category`, puis produit les données sous forme de catégories contenant leurs cartes logicielles :

```json
[
  {
    "id": 0,
    "data": {
      "Category": "Recommended For you",
      "cards": [
        {
          "id": 0,
          "imageCard": "chemin-vers-image",
          "Name": "Nom",
          "Price": 0,
          "Stars": 5,
          "category": "Recommended For you"
        }
      ]
    }
  }
]
```

Le champ `Stars` est actuellement fixé à `5` dans le code.

### Détail d'un logiciel

```http
POST /load
Content-Type: application/json
```

Le corps doit être un entier représentant l'index demandé :

```json
0
```

Exemple :

```bash
curl -i -X POST http://127.0.0.1:5000/load \
  -H "Content-Type: application/json" \
  -d '0'
```

L'implémentation interroge actuellement `IdSoftware = data + 1`. L'index `0` correspond donc au logiciel dont l'identifiant SQLite est `1`.

Réponse attendue :

```json
{
  "id": 1,
  "images": ["<base64>", "<base64>"],
  "logo": "<base64>",
  "name": "Nom",
  "description": "Description",
  "price": 0,
  "moyenne": 0,
  "total": 0
}
```

- `moyenne` : moyenne des notes présentes dans `DownloadedSoftwares`.
- `total` : nombre de lignes de notation.
- `404` : logiciel absent.
- `400` : corps JSON invalide.

Les images de galerie sont encodées dynamiquement en Base64. Les chemins référencés doivent exister sur le système de fichiers exécutant l'API.

### Authentification JWT

Le décorateur `token_required` attend le paramètre de requête `token` :

```text
GET /route-protegee?token=<jwt>
```

Notre décorateur recherche le paramètre dans `request.args`, puis tente de décoder le jeton avec `SECRET_KEY`. Nous incluons actuellement les claims suivants dans le JWT :

- `user` : nom d'utilisateur ;
- `expiration` : date d'expiration sous forme de chaîne, personnalisée.

Nous n'avons pas encore associé ce décorateur à une autre route de l'API.

### Limitation du débit

Deux limites globales sont configurées :

- 200 requêtes par jour ;
- 50 requêtes par heure.

Le stockage est en mémoire. Il est donc réinitialisé lorsque le processus Flask redémarre.

### CORS

Seule cette origine est autorisée :

```text
http://localhost:3000
```

Pour autoriser un autre domaine, nous devons modifier explicitement la configuration CORS.

## Initialisation et administration de la base

### Création du schéma

```bash
python db_creator.py
```

Ce script crée les tables :

- `Users`
- `Software`
- `DownloadedSoftwares`
- `Images`
- `Rating`
- `Category`

Les opérations sont idempotentes grâce à `CREATE TABLE IF NOT EXISTS`.

### Initialisation des données

```bash
python db_init.py
```

Nous utilisons ce script pour insérer :

- un utilisateur de démonstration ;
- une catégorie `Recommended For you`.

Nous ne vérifions pas l'unicité avant l'insertion ; relancer le script peut donc créer des doublons.

### Ajout interactif d'un logiciel

```bash
python addSoftware.py
```

Le script demande successivement :

1. le nom du logiciel ;
2. le chemin du logiciel ;
3. le dossier des images ;
4. le chemin de l'image de carte ;
5. le chemin du logo ;
6. la version ;
7. la description ;
8. le prix ;
9. la catégorie existante.

Le logiciel n'est inséré que si la catégorie demandée existe déjà.

## Intégration Stripe

Nous avons deux scripts autonomes pour explorer l'intégration Stripe :

- `Tests/test_add_product.py` crée un produit avec un prix de démonstration.
- `Tests/tests_stripe.py` liste les produits du compte Stripe configuré.

Nous ne les avons pas intégrés à une suite pytest automatisée.

Avant de les utiliser, nous devons remplacer toute clé codée en dur par une variable d'environnement :

```python
import os
import stripe

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
```

Configurez ensuite :

```dotenv
STRIPE_SECRET_KEY=<cle-secrete-test-stripe>
```

Utilisez toujours une clé test pour le développement.

## Tests

Nous avons placé trois scripts dans `Tests/`. Nous n'avons pas encore configuré de framework de test ni de commande standard :

| Script | Fonction |
|---|---|
| `Test_encoding_base64.py` | Lit des images et affiche leur contenu Base64 |
| `test_add_product.py` | Crée un produit réel sur Stripe |
| `tests_stripe.py` | Liste les produits Stripe |

Nos scripts Stripe peuvent créer des ressources ou consulter un compte Stripe. Nous les exécutons uniquement avec un compte de test et ne les lançons pas en CI sans avoir prévu ces effets.

Lors de la mise en place de notre suite de tests, nous devrons notamment couvrir :

- la création de compte ;
- les doublons d'e-mail et de nom d'utilisateur ;
- les mots de passe incorrects ;
- les dates d'expiration JWT ;
- les limites de débit ;
- les réponses du catalogue ;
- les index logiciels invalides ;
- les chemins d'images absents ;
- l'intégrité des clés étrangères ;
- l'intégration Stripe avec des mocks.

## Points à renforcer

Voici les principaux chantiers que nous avons identifiés pour faire évoluer l'application :

- Remplacer le serveur de développement Flask par un serveur WSGI en production.
- Ajouter un `requirements.txt` verrouillé ou migrer vers `pyproject.toml`.
- Remplacer SHA-256 seul par un hachage de mot de passe adapté, comme Argon2, scrypt ou bcrypt avec un sel unique.
- Vérifier le nom d'utilisateur utilisé dans le JWT émis après inscription.
- Utiliser le claim JWT standard `exp` et vérifier son expiration.
- Lire le jeton depuis l'en-tête `Authorization: Bearer` plutôt que depuis les paramètres de requête.
- Éviter de déduire l'identifiant SQLite à partir de `id + 1`, car les identifiants peuvent comporter des trous.
- Valider et gérer les chemins de fichiers utilisés pour les images.
- Uniformiser la fermeture des connexions SQLite et importer `g` si nous conservons `close_db`.
- Ajouter les contraintes `NOT NULL` et `UNIQUE` nécessaires au schéma.
- Activer explicitement les clés étrangères SQLite.
- Ajouter une route dédiée pour les notes et commentaires.
- Développer les routes de téléchargement de logiciels et de paiement Stripe.
- Centraliser les accès aux données si nous faisons évoluer l'application vers un ORM.
- Gérer proprement les fichiers manquants et les corps JSON mal formés.
- Exclure les environnements virtuels locaux et les secrets du dépôt.
- Sauvegarder la base SQLite avant toute opération de maintenance.

## Déploiement

Pour préparer notre application à la production, nous devons :

1. Générer une nouvelle `SECRET_KEY` aléatoire.
2. Utiliser une variable `DATABASE_URI` isolée par environnement.
3. Ajouter un `requirements.txt` verrouillé ou migrer vers `pyproject.toml`.
4. Remplacer le serveur Flask par Gunicorn, Waitress ou un autre serveur WSGI.
5. Stocker les secrets dans un gestionnaire externe.
6. Activer HTTPS et des cookies sécurisés.
7. Restreindre CORS aux domaines réels.
8. Configurer les clés étrangères SQLite et les contraintes d'unicité.
9. Remplacer SHA-256 par un hachage de mot de passe moderne.
10. Employer des claims JWT standard avec vérification explicite.
11. Externaliser la limitation du débit dans Redis.
12. Ajouter une supervision, des logs structurés et des sauvegardes.

Exemple d'environnement production :

```dotenv
SECRET_KEY=<secret-de-production>
DATABASE_URI=/srv/divportal/db_DivPortal.db
STRIPE_SECRET_KEY=<secret-stripe-de-production>
```

Nous stockons les fichiers utilisateur hors du dossier du code et configurons explicitement leurs chemins.

## Dépannage

### Module Python introuvable

Nous vérifions que l'environnement virtuel est activé :

```bash
python -c "import sys; print(sys.executable)"
python -m pip install Flask Flask-RESTful Flask-Cors python-decouple Flask-Limiter Flask-WTF PyJWT stripe
```

### Port déjà utilisé

Pour utiliser un autre port, nous lançons :

```bash
flask run --host=127.0.0.1 --port=5001
```

### Base inexistante

Nous créons le schéma et les données de départ avec :

```bash
python db_creator.py
python db_init.py
```

### Chemin d'image ou logo introuvable

Nous vérifions que `ImagesPath`, `ImageCard` et `Logo` pointent vers des fichiers et dossiers accessibles depuis le répertoire de lancement de Flask.

### Erreur CORS

Nous vérifions que le frontend utilise `http://localhost:3000` ou ajoutons son domaine à la configuration CORS de `app.py`.

### Erreur Stripe

Nous vérifions que `STRIPE_SECRET_KEY` est valide, accessible à l'application et correspond au bon environnement Stripe.

## Licence

Nous distribuons DivPortal API sous la licence **PolyForm Noncommercial License 1.0.0**. Le texte complet est disponible dans [`LICENSE`](LICENSE).

L'utilisation est autorisée pour les usages non commerciaux et personnels. Toute utilisation commerciale nécessite une autorisation distincte du titulaire du droit d'auteur.
