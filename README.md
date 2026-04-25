# 📚 La Bibliothèque — v5.0

> Application de gestion de bibliothèque dédiée à la littérature africaine & mondiale, conçue pour la Côte d'Ivoire.

---

## 🌟 Présentation

**La Bibliothèque** est une application de bureau développée en Python avec PySide6. Elle permet à des membres de s'inscrire, de parcourir un catalogue de livres organisé par tranches d'âge, d'emprunter des ouvrages, et de noter les livres lus. L'interface est entièrement personnalisée selon les préférences de genres littéraires de chaque membre.

---

## ✨ Fonctionnalités principales

| Fonctionnalité | Description |
|---|---|
| 👤 Inscription | Création de profil avec nom, prénom, âge et genres préférés |
| ⭐ Accueil personnalisé | Recommandations basées sur l'âge et les genres sélectionnés |
| 📖 Catalogue complet | Accès à tous les livres classés par catégorie |
| 🎨 Page couverture | Affichage de la vraie couverture via Open Library API |
| 🏛️ Emprunts | Système d'emprunt avec suivi en temps réel des exemplaires disponibles |
| ⭐ Notation | Système de notes communautaires de 1 à 10 après chaque retour |
| 👥 Gestion membres | Vue d'ensemble de tous les inscrits avec leurs emprunts |
| 🌙 Thème | Basculement entre mode sombre et mode clair |
| 💾 Persistance | Sauvegarde automatique des données en JSON |

---

## 🗂️ Catalogue des livres

Le catalogue est divisé en **3 catégories** selon l'âge du membre :

| Catégorie | Âge | Exemplaires/livre | Nb de livres |
|---|---|---|---|
| 🌱 Jeunesse | Moins de 18 ans | 5 | 12 |
| 📗 Adultes | 18 – 42 ans | 10 | 19 |
| 📘 Séniors | 42 ans et plus | 10 | 18 |

### Genres disponibles

🎭 Drame · 📝 Nouvelle · 🚀 Science-Fiction · 🍳 Cuisine · ✈️ Voyage · 💪 Développement Personnel · 💼 Entrepreneuriat · 🔬 Science · 🤝 Bénévolat · 📖 Roman / Conte · ⚔️ Épopée / Histoire · 🎨 Arts & Culture

---

## 🛠️ Prérequis

- **Python** 3.9 ou supérieur
- **PySide6** (interface graphique Qt)
- Connexion internet (pour le téléchargement des couvertures via Open Library)

---

## 🚀 Installation et lancement

### 1. Cloner ou télécharger le projet

```bash
git clone https://github.com/votre-repo/la-bibliotheque.git
cd la-bibliotheque
```

### 2. Installer les dépendances

```bash
pip install PySide6
```

### 3. Lancer l'application

```bash
python bibliotheque.py
```

---

## 💾 Persistance des données

Toutes les données sont automatiquement sauvegardées dans :

```
~/.bibliotheque_data.json
```

Les couvertures téléchargées sont mises en cache dans :

```
~/.bibliotheque_covers/
```

Le fichier JSON contient :
- La liste de tous les membres inscrits
- Les emprunts actifs en cours
- Les notes attribuées aux livres par la communauté
- L'historique des notes par membre

---

## 🏗️ Architecture du code

```
bibliotheque.py
│
├── 🔧 Persistance          — Sauvegarde / chargement JSON
├── 🎨 Thème                — Mode sombre / clair (COULEURS_SOMBRE / COULEURS_CLAIR)
├── 📚 Données              — Catalogues LIVRES_JEUNESSE, LIVRES_ADULTES, LIVRES_SENIORS
│
├── 🧩 Composants UI
│   ├── CarteLivre          — Carte visuelle d'un livre (285×370px)
│   ├── BoutonOr            — Bouton principal doré
│   └── BoutonSec           — Bouton secondaire bordure
│
├── 📄 Pages
│   ├── PageInscription     — Formulaire d'accueil avec sélection de genres
│   ├── PageBibliotheque    — Page principale avec navigation par onglets
│   ├── PageCouverture      — Vue immersive d'un livre avec vraie couverture
│   ├── PageLecture         — Résumé détaillé d'un livre
│   └── PageMembres         — Tableau de bord des membres inscrits
│
├── 💬 Dialogues
│   └── DialogNotation      — Notation d'un livre de 1 à 10
│
└── 🌐 Réseau
    └── CoverThread         — Thread asynchrone pour Open Library API
```

---

## 🌐 API utilisée

L'application utilise l'**Open Library API** (gratuite, sans clé) pour récupérer les couvertures réelles des livres :

- Recherche : `https://openlibrary.org/search.json`
- Couverture : `https://covers.openlibrary.org/b/id/{id}-L.jpg`

Les images sont mises en cache localement pour éviter de re-télécharger à chaque ouverture.

---

## 🎨 Thèmes

| | Mode Sombre | Mode Clair |
|---|---|---|
| Fond | `#0D1117` | `#F5F0E8` |
| Accent | `#D4AF37` (or) | `#B8860B` (or foncé) |
| Texte principal | `#E6EDF3` | `#1A120A` |

---

## 📋 Règles métier

- Un membre ne peut emprunter **qu'un seul livre à la fois**
- Un membre ne peut emprunter que les livres de **sa catégorie d'âge**
- La notation (1–10) est proposée automatiquement lors du retour d'un livre
- Un membre ayant des emprunts en cours **ne peut pas être supprimé**
- Les données sont sauvegardées automatiquement après chaque action

---

## 🤝 Contributeurs & crédits

- Développé pour la **Bibliothèque Classique de Côte d'Ivoire**
- Catalogue composé principalement d'œuvres de **littérature africaine & mondiale**
- Couvertures fournies par **[Open Library](https://openlibrary.org)** (Internet Archive)
- Interface graphique : **[PySide6](https://doc.qt.io/qtforpython/)** — Qt for Python

---

## 📄 Licence

Ce projet est distribué à des fins éducatives et culturelles.

---

*« La connaissance est comme un jardin : si elle n'est pas cultivée, elle ne peut être récoltée. » — Proverbe guinéen* 🌿
