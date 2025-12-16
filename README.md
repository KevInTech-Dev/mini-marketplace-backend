#  Mini Marketplace de Services Étudiants — Backend

Backend de l’application **Mini Marketplace de Services Étudiants**, une plateforme permettant aux étudiants d’un même établissement de publier des services (cours particuliers, aide informatique, impression de documents, etc.) et de communiquer entre eux via une messagerie interne.

Ce backend est développé avec **FastAPI** et expose une API REST sécurisée, documentée automatiquement via **Swagger**.

---

##  Objectifs du Backend

- Gestion des utilisateurs étudiants (authentification & profil)
- Publication et gestion des services
- Gestion des catégories de services
- Messagerie interne étudiant ↔ étudiant
- Authentification sécurisée via JWT
- Persistance des données avec PostgreSQL

---

##  Stack Technique

| Élément | Technologie |
|------|-----------|
| Langage | Python 3.12.6 |
| Framework | FastAPI |
| Base de données | PostgreSQL |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Authentification | JWT |
| Serveur | Uvicorn |
| Architecture | FastAPI + PostgreSQL |

---

##  Structure du Projet

```

backend/
│
├── app/
│   ├── core/                 # Configuration & sécurité
│   │   ├── config.py         # Variables d'environnement
│   │   ├── database.py       # Connexion PostgreSQL
│   │   ├── email.py          # Gestion emails (reset password)
│   │   ├── security.py       # JWT, hash des mots de passe
│   │   └── validators.py     # Validations personnalisées
│   │
│   ├── models/               # Modèles SQLAlchemy
│   │   ├── user.py
│   │   ├── service.py
│   │   ├── message.py
│   │   └── password_reset.py
│   │
│   ├── schemas/              # Schémas Pydantic
│   │   ├── user.py
│   │   ├── service.py
│   │   ├── category.py
│   │   └── message.py
│   │
│   ├── routers/              # Routes API
│   │   ├── auth.py           # Authentification
│   │   ├── users.py          # Utilisateurs & profils
│   │   ├── services.py       # Services
│   │   ├── categories.py     # Catégories
│   │   └── messages.py       # Messagerie
│   │
│   ├── deps.py               # Dépendances FastAPI
│   ├── main.py               # Point d'entrée de l'application
│   └── static/              # Fichiers statiques 
│
├── uploads/                  # Images/services uploadés
├── scripts/                  # Scripts utilitaires
├── .env.example              # Variables d'environnement (exemple)
├── .env                      # Variables locales (non versionné)
├── requirements.txt          # Dépendances Python
├── .gitignore
└── README.md

````

---

##  Authentification

- Authentification basée sur **JWT**
- Hash des mots de passe avec **bcrypt**
- Accès protégé aux routes sensibles
- Support :
  - Inscription
  - Connexion
  - Déconnexion
  - Mot de passe oublié / réinitialisation

---

##  Modèles Principaux

- **User** : étudiants (profil, contacts, authentification)
- **Service** : services publiés par les étudiants
- **Category** : catégories de services
- **Message** : messagerie interne liée aux services
- **PasswordReset** : gestion des tokens de réinitialisation

---

##  Installation & Lancement

### 1 Cloner le projet

```bash
git clone https://github.com/KevInTech-Dev/mini-marketplace-backend.git
cd mini-marketplace-backend
````

---

### 2️ Créer un environnement virtuel

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
.venv\Scripts\activate      # Windows
```

---

### 3️ Installer les dépendances

```bash
pip install -r requirements.txt
```

---

### 4️ Configurer les variables d’environnement

Copier le fichier exemple :

```bash
cp .env.example .env
```

Puis modifier `.env` avec vos informations :

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/student_marketplace
SECRET_KEY=supersecretkey
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-mail
SMTP_PASSWORD=your-password
FRONTEND_URL=http://localhost:3000
RESET_PASSWORD_EXPIRE_HOURS=24
```

---

### 5️ Lancer le serveur

```bash
uvicorn app.main:app --reload
```

---

##  Documentation API (Swagger)

Une fois le serveur lancé :

* Swagger UI :
   [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

* ReDoc :
   [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

