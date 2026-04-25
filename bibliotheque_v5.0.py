"""
╔══════════════════════════════════════════════════════════════════════╗
║   LA BIBLIOTHÈQUE — v5.0                                             ║
║  ★ Nouveaux genres : drame, nouvelle, SF, cuisine, voyage, science…  ║
║  ★ Page de couverture visuelle & captivante pour chaque livre        ║
║  ★ Système de notation 1 – 10 après emprunt (persisté sur disque)    ║
║  ★ Préférences de genres à l'inscription → Accueil personnalisé      ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import sys
import json
import os
import random
import urllib.request
import urllib.parse
from datetime import datetime
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QStackedWidget, QScrollArea,
    QFrame, QGridLayout, QMessageBox, QTextEdit, QDialog, QSizePolicy,
)
from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtGui import QFont, QCursor, QPixmap

# ══════════════════════════════════════════════════════════════════
#  PERSISTANCE
# ══════════════════════════════════════════════════════════════════
FICHIER_DATA = os.path.join(os.path.expanduser("~"), ".bibliotheque_data.json")

def sauvegarder_donnees():
    data = {
        "membres": TOUS_MEMBRES,
        "emprunts_actifs": [
            {"cle_membre": e["cle_membre"], "nom_affiche": e["nom_affiche"],
             "titre_livre": e["livre"]["titre"], "categorie_livre": e["livre"]["categorie"],
             "date": e["date"]}
            for e in EMPRUNTS_ACTIFS
        ],
        "notes_livres":  NOTES_LIVRES,
        "notes_membres": NOTES_MEMBRES,
    }
    try:
        with open(FICHIER_DATA, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as ex:
        print(f"[Bibliothèque] Impossible de sauvegarder : {ex}")

def charger_donnees():
    if not os.path.exists(FICHIER_DATA):
        return
    try:
        with open(FICHIER_DATA, "r", encoding="utf-8") as f:
            data = json.load(f)
        TOUS_MEMBRES.clear(); TOUS_MEMBRES.extend(data.get("membres", []))
        for l in LIVRES_JEUNESSE + LIVRES_ADULTES + LIVRES_SENIORS:
            l["empruntes"] = 0
        EMPRUNTS_ACTIFS.clear()
        all_livres = LIVRES_JEUNESSE + LIVRES_ADULTES + LIVRES_SENIORS
        for e in data.get("emprunts_actifs", []):
            livre = next((l for l in all_livres if l["titre"] == e["titre_livre"]), None)
            if livre:
                livre["empruntes"] += 1
                EMPRUNTS_ACTIFS.append({"cle_membre": e["cle_membre"],
                                        "nom_affiche": e["nom_affiche"],
                                        "livre": livre, "date": e["date"]})
        NOTES_LIVRES.update(data.get("notes_livres", {}))
        NOTES_MEMBRES.update(data.get("notes_membres", {}))
    except Exception as ex:
        print(f"[Bibliothèque] Impossible de charger les données : {ex}")

# ══════════════════════════════════════════════════════════════════
#  THÈME
# ══════════════════════════════════════════════════════════════════
THEME = ["sombre"]
COULEURS_SOMBRE = {
    "fond_primaire": "#0D1117", "fond_secondaire": "#161B22",
    "fond_left": "#111827",    "fond_carte": "#1C2333",
    "fond_carte_hover": "#242D40", "accent": "#D4AF37",
    "accent_clair": "#F5D76E",     "accent_sombre": "#A08020",
    "texte_p": "#E6EDF3",  "texte_s": "#8B949E",
    "texte_m": "#484F58",  "vert": "#3FB950",
    "rouge": "#F85149",    "bleu": "#58A6FF",
    "bordure": "#30363D",  "fond_input": "#161B22",
    "fond_navbar": "#161B22",   "fond_tableau": "#1C2333",
    "fond_tableau_alt": "#171E2D", "fond_hero": "#111827",
    "fond_vide": "#161B22",  "orange": "#E6823A",
}
COULEURS_CLAIR = {
    "fond_primaire": "#F5F0E8", "fond_secondaire": "#EBE5D8",
    "fond_left": "#1A1F35",    "fond_carte": "#FFFFFF",
    "fond_carte_hover": "#FDF7EC", "accent": "#B8860B",
    "accent_clair": "#DAA520",     "accent_sombre": "#8B6405",
    "texte_p": "#1A120A",  "texte_s": "#4A3F2A",
    "texte_m": "#8A7A65",  "vert": "#1E7A30",
    "rouge": "#CC2200",    "bleu": "#1A5FAF",
    "bordure": "#CFC5AF",  "fond_input": "#FFFFFF",
    "fond_navbar": "#EBE5D8",   "fond_tableau": "#FFFFFF",
    "fond_tableau_alt": "#F8F3EA", "fond_hero": "#E8E0CF",
    "fond_vide": "#EBE5D8",  "orange": "#C05A10",
}
def C(k): return (COULEURS_SOMBRE if THEME[0] == "sombre" else COULEURS_CLAIR)[k]

# ══════════════════════════════════════════════════════════════════
#  GENRES DE PRÉFÉRENCE
# ══════════════════════════════════════════════════════════════════
TOUS_GENRES = [
    ("🎭", "Drame",               "drame"),
    ("📝", "Nouvelle",            "nouvelle"),
    ("🚀", "Science-Fiction",     "science-fiction"),
    ("🍳", "Cuisine",             "cuisine"),
    ("✈️",  "Voyage",              "voyage"),
    ("💪", "Développement Perso", "dev-perso"),
    ("💼", "Entrepreneuriat",     "entrepreneuriat"),
    ("🔬", "Science",             "science"),
    ("🤝", "Bénévolat",          "benevolat"),
    ("📖", "Roman / Conte",       "roman"),
    ("⚔️",  "Épopée / Histoire",   "epopee"),
    ("🎨", "Arts & Culture",      "arts"),
]

# ══════════════════════════════════════════════════════════════════
#  DONNÉES GLOBALES
# ══════════════════════════════════════════════════════════════════
TOUS_MEMBRES    = []
EMPRUNTS_ACTIFS = []
NOTES_LIVRES    = {}   # {titre: [note1, note2, ...]}
NOTES_MEMBRES   = {}   # {f"{cle}|{titre}": note}

def _livre(cat, ex, **kw):
    return {"categorie": cat, "exemplaires": ex, "empruntes": 0, **kw}

# ── JEUNESSE (5 exemplaires) ────────────────────────────────────
LIVRES_JEUNESSE = [
    _livre("jeunesse", 5, titre="Le Petit Prince", auteur="Antoine de Saint-Exupéry",
           annee=1943, genre="Conte philosophique", genre_tag="roman", emoji="🌹", pages=96, note=4.9,
           resume="Un aviateur perdu dans le désert rencontre un petit prince venu d'une autre planète. Un conte poétique et universel sur l'amitié, l'amour et la quête du sens de la vie. Un joyau de la littérature mondiale, traduit en 300 langues."),

    _livre("jeunesse", 5, titre="L'Enfant Noir", auteur="Camara Laye",
           annee=1953, genre="Autobiographie", genre_tag="roman", emoji="🌿", pages=223, note=4.7,
           resume="L'histoire d'un jeune garçon de Guinée qui grandit dans un village africain traditionnel avant de partir étudier en France. Un classique incontournable de la littérature africaine, plein de nostalgie et de tendresse."),

    _livre("jeunesse", 5, titre="Kirikou et la Sorcière", auteur="Michel Ocelot",
           annee=1998, genre="Conte africain", genre_tag="roman", emoji="✨", pages=48, note=4.8,
           resume="Kirikou, un petit garçon africain d'une intelligence exceptionnelle, part à la conquête de Karaba la sorcière pour libérer son village. Un conte africain magnifique plein de courage et de sagesse ancestrale."),

    _livre("jeunesse", 5, titre="Soundjata, l'Épopée Mandingue", auteur="Djibril Tamsir Niane",
           annee=1960, genre="Épopée historique", genre_tag="epopee", emoji="⚔️", pages=155, note=4.6,
           resume="La grande épopée du fondateur de l'Empire du Mali, Soundjata Keïta. Un récit monumental tiré de la tradition orale africaine. Une œuvre incontournable pour comprendre l'histoire et la grandeur mandingue."),

    _livre("jeunesse", 5, titre="Les Contes d'Amadou Koumba", auteur="Birago Diop",
           annee=1947, genre="Contes africains", genre_tag="roman", emoji="🌙", pages=188, note=4.5,
           resume="Collection de contes traditionnels sénégalais retranscrits avec talent. Des histoires pleines de sagesse, d'humour et de poésie africaine. Birago Diop capture l'essence de la tradition orale africaine."),

    _livre("jeunesse", 5, titre="Rebelle", auteur="Fatou Keïta",
           annee=1998, genre="Roman jeunesse / Drame", genre_tag="drame", emoji="💫", pages=186, note=4.6,
           resume="L'histoire de Malimouna, une jeune africaine qui refuse l'excision et se bat pour ses droits. Un roman courageux et essentiel sur l'émancipation féminine en Afrique. Un drame humain qui éveille les consciences."),

    _livre("jeunesse", 5, titre="Sous l'Orage", auteur="Seydou Badian Kouyaté",
           annee=1957, genre="Roman / Drame", genre_tag="drame", emoji="⛈️", pages=142, note=4.4,
           resume="Le conflit entre tradition et modernité dans l'Afrique coloniale à travers l'histoire d'amour de Kany et Famagan. Un roman pionnier sur les tensions entre générations et les bouleversements sociaux."),

    _livre("jeunesse", 5, titre="Tour du Monde en 80 Jours", auteur="Jules Verne",
           annee=1872, genre="Aventure / Voyage", genre_tag="voyage", emoji="🌍", pages=296, note=4.7,
           resume="Phileas Fogg parie qu'il peut faire le tour du monde en 80 jours avec son fidèle Passepartout. Une aventure palpitante à travers continents et océans. Le roman d'aventure et de voyage par excellence, intemporel et captivant."),

    _livre("jeunesse", 5, titre="Les Contes de la Brousse", auteur="Olympe Bhêly-Quenum",
           annee=1963, genre="Nouvelles africaines", genre_tag="nouvelle", emoji="🐾", pages=184, note=4.5,
           resume="Un recueil de nouvelles captivantes de l'auteur béninois, plongeant le lecteur dans la magie et les mystères de la brousse africaine. Des récits entre tradition et modernité, peur et émerveillement."),

    _livre("jeunesse", 5, titre="C'est quoi l'Intelligence ?", auteur="Albert Jacquard",
           annee=1989, genre="Science / Philosophie", genre_tag="science", emoji="🧪", pages=168, note=4.3,
           resume="Une exploration ludique et rigoureuse de la science et de l'intelligence pour les jeunes esprits curieux. Des expériences fascinantes, des questions profondes, pour comprendre comment fonctionne notre monde."),

    _livre("jeunesse", 5, titre="Une si Longue Lettre", auteur="Mariama Bâ",
           annee=1979, genre="Roman épistolaire / Drame", genre_tag="drame", emoji="✉️", pages=131, note=4.7,
           resume="À travers une longue lettre, Ramatoulaye raconte sa vie après le remariage de son mari. Prix Noma 1980. Une œuvre majeure sur la condition féminine en Afrique. Un drame touchant d'une rare profondeur."),

    _livre("jeunesse", 5, titre="Le Voyage de Khadidja", auteur="Fatou Diome",
           annee=2019, genre="Nouvelle / Voyage", genre_tag="nouvelle", emoji="⛵", pages=124, note=4.4,
           resume="La nouvelle émouvante d'une jeune fille sénégalaise qui rêve de traverser la mer pour découvrir un monde nouveau. Un récit d'espoir et de résilience, entre poésie et réalité cruelle de l'immigration."),
]

# ── ADULTES (10 exemplaires) ─────────────────────────────────────
LIVRES_ADULTES = [
    _livre("adulte", 10, titre="Allah n'est pas Obligé", auteur="Ahmadou Kourouma",
           annee=2000, genre="Roman / Drame", genre_tag="drame", emoji="🔥", pages=232, note=4.8,
           resume="Birahima, enfant-soldat de 10 ans, raconte sans filtre les guerres civiles africaines. Prix Renaudot et Prix du Livre Inter 2000. L'œuvre maîtresse d'un génie ivoirien. Un drame bouleversant et cathartique."),

    _livre("adulte", 10, titre="Les Soleils des Indépendances", auteur="Ahmadou Kourouma",
           annee=1968, genre="Roman", genre_tag="roman", emoji="☀️", pages=195, note=4.9,
           resume="Fama Dumbuya, prince malinké déchu, erre dans une Afrique post-coloniale qui l'a trahi. Premier roman de Kourouma, fondateur de la littérature ivoirienne moderne. Une langue inventive et un regard incisif."),

    _livre("adulte", 10, titre="En Attendant le Vote des Bêtes Sauvages", auteur="Ahmadou Kourouma",
           annee=1998, genre="Roman satirique", genre_tag="roman", emoji="🐆", pages=358, note=4.7,
           resume="À travers le récit initiatique d'un dictateur africain fictif, Kourouma dresse un portrait satirique du pouvoir post-colonial. Un roman-fleuve implacable et visionnaire sur la tyrannie africaine."),

    _livre("adulte", 10, titre="L'Étrange Destin de Wangrin", auteur="Amadou Hampâté Bâ",
           annee=1973, genre="Roman biographique", genre_tag="roman", emoji="🎭", pages=394, note=4.8,
           resume="Les aventures extraordinaires de Wangrin, interprète africain qui joua de malice avec l'administration coloniale française. Prix littéraire de l'Afrique noire 1974. Un portrait truculent d'un Africain libre."),

    _livre("adulte", 10, titre="Le Ventre de l'Atlantique", auteur="Fatou Diome",
           annee=2003, genre="Roman / Drame", genre_tag="drame", emoji="🌊", pages=295, note=4.6,
           resume="Entre le Sénégal et l'Europe, Salie raconte le déchirement de l'exil et le mirage de l'immigration. Un roman fort sur l'identité africaine face au rêve européen. Un drame intime et universel."),

    _livre("adulte", 10, titre="Aya de Yopougon", auteur="Marguerite Abouet & Clément Oubrerie",
           annee=2005, genre="Bande dessinée / Arts", genre_tag="arts", emoji="🎨", pages=96, note=4.8,
           resume="La vie quotidienne dans le quartier populaire de Yopougon à Abidjan dans les années 70. Une BD ivoirienne qui dépeint la Côte d'Ivoire avec chaleur et humour. Un bijou culturel africain incontournable."),

    _livre("adulte", 10, titre="Notre Pain de Chaque Nuit", auteur="Isaïe Biton Koulibaly",
           annee=2004, genre="Roman / Drame", genre_tag="drame", emoji="🌃", pages=198, note=4.3,
           resume="Un roman ivoirien captivant sur la vie nocturne d'Abidjan, ses contradictions sociales et les espoirs de la jeunesse urbaine africaine. Un tableau vivant de la société abidjanaise."),

    _livre("adulte", 10, titre="Quand on Refuse on Dit Non", auteur="Ahmadou Kourouma",
           annee=2004, genre="Roman", genre_tag="roman", emoji="✊", pages=176, note=4.5,
           resume="Dernier roman inachevé de Kourouma, publié posthume. Birahima revient pour raconter la guerre civile en Côte d'Ivoire avec sa verve unique et son regard d'enfant dévastateur."),

    _livre("adulte", 10, titre="Le Pauvre Christ de Bomba", auteur="Mongo Beti",
           annee=1956, genre="Roman satirique", genre_tag="roman", emoji="⛪", pages=253, note=4.6,
           resume="La mission christianisatrice d'un père blanc au Cameroun racontée avec ironie par son boy Denis. Un chef-d'œuvre de la littérature anticoloniale africaine. Une satire magistrale et toujours actuelle."),

    _livre("adulte", 10, titre="La Nuit de ma Vie", auteur="Véronique Tadjo",
           annee=2000, genre="Roman", genre_tag="roman", emoji="🦁", pages=131, note=4.5,
           resume="La romancière ivoirienne Véronique Tadjo livre un roman bouleversant sur la mémoire, la violence et la réconciliation. Une plume poétique au service de l'identité africaine."),

    # ── Nouveaux genres adultes ──────────────────────────────────
    _livre("adulte", 10, titre="Who Fears Death", auteur="Nnedi Okofor",
           annee=2010, genre="Science-Fiction africaine", genre_tag="science-fiction", emoji="🚀", pages=386, note=4.7,
           resume="Dans une Afrique post-apocalyptique, Onyesonwu, née d'un viol de guerre, découvre ses pouvoirs magiques et part accomplir sa destinée. Chef-d'œuvre de l'afrofuturisme de la romancière nigériane, lauréate du World Fantasy Award."),

    _livre("adulte", 10, titre="La Tragédie du Roi Christophe", auteur="Aimé Césaire",
           annee=1963, genre="Drame / Théâtre", genre_tag="drame", emoji="👑", pages=131, note=4.8,
           resume="La pièce maîtresse de Césaire retrace le destin tragique du roi Henri Christophe d'Haïti. Un drame puissant sur le pouvoir, la liberté et la dignité des peuples noirs après la colonisation. Un monument du théâtre africain."),

    _livre("adulte", 10, titre="Saveurs d'Afrique de l'Ouest", auteur="Fatou Kiné Sow",
           annee=2017, genre="Cuisine africaine", genre_tag="cuisine", emoji="🍳", pages=224, note=4.6,
           resume="Un voyage culinaire exceptionnel à travers les saveurs authentiques de l'Afrique de l'Ouest. Recettes traditionnelles ivoiriennes, sénégalaises, maliennes et ghanéennes. La cuisine africaine comme art de vivre et patrimoine culturel."),

    _livre("adulte", 10, titre="L'Homme le Plus Riche de Babylone", auteur="George S. Clason",
           annee=1926, genre="Développement personnel", genre_tag="dev-perso", emoji="💰", pages=186, note=4.8,
           resume="À travers des paraboles situées dans la Babylone antique, Clason livre les secrets intemporels de la richesse et de la prospérité. Un classique absolu du développement personnel financier, lu par des millions de personnes dans le monde entier."),

    _livre("adulte", 10, titre="Père Riche, Père Pauvre", auteur="Robert T. Kiyosaki",
           annee=1997, genre="Entrepreneuriat", genre_tag="entrepreneuriat", emoji="💼", pages=272, note=4.7,
           resume="Kiyosaki révèle ce que les riches enseignent à leurs enfants sur l'argent, en opposition aux croyances de la classe moyenne. Un manifeste percutant pour l'indépendance financière par l'entrepreneuriat. Un des livres les plus influents du XXe siècle."),

    _livre("adulte", 10, titre="L'Afrique, l'Art de la Débrouille", auteur="Jean-Pierre Bekolo",
           annee=2015, genre="Voyage / Essai", genre_tag="voyage", emoji="🌍", pages=248, note=4.4,
           resume="Un voyage intellectuel et géographique fascinant à travers le continent africain. Bekolo explore les réalités de l'Afrique contemporaine avec humour, lucidité et amour. Un portrait vibrant d'un continent en pleine mutation."),

    _livre("adulte", 10, titre="Cosmos", auteur="Carl Sagan",
           annee=1980, genre="Science populaire", genre_tag="science", emoji="🔭", pages=365, note=4.9,
           resume="Carl Sagan nous emmène dans un voyage extraordinaire à travers l'univers, des origines du cosmos à l'avenir de l'humanité. Le livre de vulgarisation scientifique le plus lu et le plus aimé de l'histoire. Un chef-d'œuvre absolu."),

    _livre("adulte", 10, titre="Les Fourmis", auteur="Bernard Werber",
           annee=1991, genre="Science-Fiction", genre_tag="science-fiction", emoji="🐜", pages=357, note=4.5,
           resume="Dans les sous-sols de Paris, une civilisation de fourmis aussi complexe que la nôtre. Werber explore avec génie les frontières entre espèces dans ce roman de SF devenu un phénomène mondial. Un livre qui change le regard sur la vie."),

    _livre("adulte", 10, titre="La Parole aux Négresses", auteur="Awa Thiam",
           annee=1978, genre="Essai / Bénévolat", genre_tag="benevolat", emoji="🕊️", pages=178, note=4.6,
           resume="Un témoignage bouleversant sur la condition des femmes africaines. Awa Thiam leur donne la parole pour qu'elles racontent leur vie, leurs luttes et leurs espoirs. Un appel à l'engagement humaniste et au service des autres."),
]

# ── SÉNIORS (10 exemplaires) ─────────────────────────────────────
LIVRES_SENIORS = [
    _livre("senior", 10, titre="Les Misérables", auteur="Victor Hugo",
           annee=1862, genre="Roman historique / Drame", genre_tag="drame", emoji="🏛️", pages=1900, note=4.9,
           resume="Jean Valjean, ancien forçat poursuivi par l'inspecteur Javert, cherche sa rédemption dans la France du XIXe siècle. Le monument absolu de la littérature française. Un drame universel sur la justice, l'amour et la rédemption."),

    _livre("senior", 10, titre="L'Aventure Ambiguë", auteur="Cheikh Hamidou Kane",
           annee=1961, genre="Roman philosophique", genre_tag="roman", emoji="🕌", pages=191, note=4.8,
           resume="Samba Diallo, jeune Sénégalais tiraillé entre la culture islamique de ses ancêtres et la philosophie occidentale. Un classique absolu de la littérature africaine. Un questionnement profond sur l'identité et l'appartenance."),

    _livre("senior", 10, titre="Discours sur le Colonialisme", auteur="Aimé Césaire",
           annee=1950, genre="Essai politique", genre_tag="epopee", emoji="🗣️", pages=62, note=4.9,
           resume="Le manifeste antidote au discours colonial. Césaire dénonce avec une puissance rare la violence et l'hypocrisie de la colonisation européenne. Un texte fondateur de la pensée postcoloniale, toujours d'une brûlante actualité."),

    _livre("senior", 10, titre="Cent Ans de Solitude", auteur="Gabriel García Márquez",
           annee=1967, genre="Réalisme magique", genre_tag="roman", emoji="🌺", pages=471, note=4.9,
           resume="L'épopée de la famille Buendía sur sept générations à Macondo. Chef-d'œuvre absolu du réalisme magique, Prix Nobel de littérature 1982. Une fresque humaine éblouissante qui transcende le temps et l'espace."),

    _livre("senior", 10, titre="Peau Noire, Masques Blancs", auteur="Frantz Fanon",
           annee=1952, genre="Essai psychologique", genre_tag="science", emoji="🧠", pages=188, note=4.7,
           resume="Analyse psychanalytique des effets de la colonisation sur la psyché des Noirs. Un texte pionnier qui continue d'influencer les études postcoloniales et les luttes pour l'émancipation dans le monde entier."),

    _livre("senior", 10, titre="Monnè, Outrages et Défis", auteur="Ahmadou Kourouma",
           annee=1990, genre="Roman historique", genre_tag="epopee", emoji="📜", pages=308, note=4.7,
           resume="La résistance du roi malinké Djigui Keïta face à la colonisation française. Kourouma retrace un siècle d'histoire africaine avec une langue inventive et une puissance épique exceptionnelle."),

    _livre("senior", 10, titre="Amkoullel, l'Enfant Peul", auteur="Amadou Hampâté Bâ",
           annee=1991, genre="Autobiographie", genre_tag="roman", emoji="📚", pages=424, note=4.9,
           resume="Les mémoires du grand sage malien, gardien de la tradition orale africaine. Une fresque historique et humaine de l'Afrique de l'Ouest au début du XXe siècle. Un trésor littéraire et culturel inestimable."),

    _livre("senior", 10, titre="La Condition Humaine", auteur="André Malraux",
           annee=1933, genre="Roman / Drame", genre_tag="drame", emoji="🎖️", pages=404, note=4.6,
           resume="La révolution communiste à Shanghai en 1927 à travers le destin de révolutionnaires idéalistes. Prix Goncourt 1933. Un roman sur la fraternité face à la violence politique. Un grand drame humain et philosophique."),

    _livre("senior", 10, titre="Le Devoir de Violence", auteur="Yambo Ouologuem",
           annee=1968, genre="Roman", genre_tag="epopee", emoji="⚖️", pages=238, note=4.4,
           resume="Une fresque épique et dérangeante de l'empire fictif de Nakem depuis le XIIIe siècle jusqu'à l'indépendance. Prix Renaudot 1968. Une œuvre controversée et majeure de la littérature africaine."),

    _livre("senior", 10, titre="Guerre et Paix", auteur="Léon Tolstoï",
           annee=1869, genre="Roman historique / Drame", genre_tag="drame", emoji="🦅", pages=1440, note=4.8,
           resume="La grande fresque de la Russie napoléonienne à travers les destins de cinq familles aristocratiques. Le sommet absolu du roman mondial. Un drame humain d'une ampleur et d'une profondeur sans égal dans l'histoire de la littérature."),

    # ── Nouveaux genres séniors ──────────────────────────────────
    _livre("senior", 10, titre="Une Brève Histoire du Temps", auteur="Stephen Hawking",
           annee=1988, genre="Science / Cosmologie", genre_tag="science", emoji="🌌", pages=212, note=4.8,
           resume="De la théorie du Big Bang aux trous noirs, Hawking explique l'univers avec une clarté remarquable. Le livre de science le plus vendu de l'histoire. Une fenêtre éblouissante sur notre cosmos. La vulgarisation scientifique à son sommet."),

    _livre("senior", 10, titre="Les 7 Habitudes des Gens Très Efficaces", auteur="Stephen R. Covey",
           annee=1989, genre="Développement personnel", genre_tag="dev-perso", emoji="🎯", pages=358, note=4.7,
           resume="Un guide transformateur pour développer son efficacité personnelle et professionnelle à travers sept habitudes fondamentales. Le bestseller mondial du développement personnel avec plus de 30 millions d'exemplaires vendus."),

    _livre("senior", 10, titre="De Zéro à Un", auteur="Peter Thiel & Blake Masters",
           annee=2014, genre="Entrepreneuriat", genre_tag="entrepreneuriat", emoji="🏆", pages=224, note=4.6,
           resume="Le co-fondateur de PayPal livre sa vision radicale de l'innovation : créer quelque chose de totalement nouveau vaut mieux que copier. Un manifeste essentiel et provocateur pour les entrepreneurs visionnaires du XXIe siècle."),

    _livre("senior", 10, titre="En Attendant le Bonheur", auteur="Maryse Condé",
           annee=1988, genre="Drame / Roman", genre_tag="drame", emoji="🌸", pages=298, note=4.7,
           resume="Une Guadeloupéenne traverse l'Afrique à la recherche de ses racines et de son identité. Un roman bouleversant sur le déracinement et la quête de soi. Maryse Condé, Prix Nobel de Littérature 2018, à son meilleur."),

    _livre("senior", 10, titre="Carnets d'Afrique", auteur="Albert Camus",
           annee=1978, genre="Voyage / Journal intime", genre_tag="voyage", emoji="✈️", pages=168, note=4.5,
           resume="Les carnets de voyage d'Albert Camus à travers l'Afrique, entre réflexions intimes et observations poétiques sur les paysages et les peuples. Une œuvre posthume qui révèle le lien profond de l'auteur avec le continent africain."),

    _livre("senior", 10, titre="Construire la Paix", auteur="Desmond Tutu",
           annee=2004, genre="Bénévolat / Humanisme", genre_tag="benevolat", emoji="🕊️", pages=276, note=4.8,
           resume="L'archevêque Desmond Tutu, Prix Nobel de la Paix, partage sa vision de la réconciliation et du pardon dans un monde déchiré. Un témoignage bouleversant sur l'engagement humanitaire, la paix et le service désintéressé aux autres."),

    _livre("senior", 10, titre="Les Nouvelles d'Afrique", auteur="Ngugi wa Thiong'o",
           annee=1975, genre="Nouvelles / Drame", genre_tag="nouvelle", emoji="📝", pages=192, note=4.6,
           resume="Le grand écrivain kenyan rassemble ses plus belles nouvelles sur la vie africaine : amour, trahison, colonialisme et résistance. Un portrait intime et saisissant du continent africain. Des nouvelles ciselées comme des joyaux."),

    _livre("senior", 10, titre="Saveurs et Traditions d'Afrique", auteur="Christiane Attia-Koffi",
           annee=2010, genre="Cuisine & Culture", genre_tag="cuisine", emoji="🫕", pages=312, note=4.5,
           resume="Un voyage gastronomique au cœur des traditions culinaires africaines, de la Côte d'Ivoire au Maroc en passant par l'Éthiopie. Recettes ancestrales, épices rares et histoires de femmes cuisinières. La mémoire d'un continent dans chaque plat."),
]

# ── Helpers ──────────────────────────────────────────────────────
def cat_membre(age: int) -> str:
    if   age < 18:  return "jeunesse"
    elif age <= 42: return "adulte"
    else:           return "senior"

def label_cat(age: int) -> str:
    return {"jeunesse": "Jeunesse", "adulte": "Adultes", "senior": "Séniors"}[cat_membre(age)]

def nb_dispo(l: dict) -> int:   return l["exemplaires"] - l["empruntes"]
def est_dispo(l: dict) -> bool: return nb_dispo(l) > 0

def note_moyenne(titre: str):
    notes = NOTES_LIVRES.get(titre, [])
    if not notes: return None
    return sum(notes) / len(notes), len(notes)

# ══════════════════════════════════════════════════════════════════
#  STYLES
# ══════════════════════════════════════════════════════════════════
def btn_or():
    return f"""
        QPushButton{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 {C('accent')},stop:1 {C('accent_clair')});
            color:#0D0A00;border:none;border-radius:10px;font-weight:bold;padding:0 24px;}}
        QPushButton:hover{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 {C('accent_clair')},stop:1 {C('accent')});}}
        QPushButton:pressed{{background:{C('accent_sombre')};}}
        QPushButton:disabled{{background:{C('texte_m')};color:{C('fond_secondaire')};}}
    """

def btn_sec():
    return f"""
        QPushButton{{background:transparent;color:{C('accent')};
            border:1.5px solid {C('accent')};border-radius:10px;
            font-weight:bold;padding:0 20px;}}
        QPushButton:hover{{background:{C('accent')};color:#0D0A00;}}
        QPushButton:pressed{{background:{C('accent_sombre')};color:white;}}
    """

def inp_style():
    return f"""
        QLineEdit{{background:{C('fond_input')};border:1.5px solid {C('bordure')};
            border-radius:10px;color:{C('texte_p')};padding:12px 16px;font-size:14px;}}
        QLineEdit:focus{{border-color:{C('accent')};}}
    """

def scroll_css():
    return f"""
        QScrollArea{{border:none;background:transparent;}}
        QScrollBar:vertical{{background:{C('fond_secondaire')};width:6px;border-radius:3px;}}
        QScrollBar::handle:vertical{{background:{C('accent')};border-radius:3px;min-height:30px;}}
        QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{{height:0;}}
    """

def msg_style(parent=None):
    return f"""
        QMessageBox{{background:{C('fond_carte')};}}
        QLabel{{color:{C('texte_p')};font-size:12px;}}
        QPushButton{{background:{C('accent')};color:#0D0A00;border:none;
            border-radius:8px;padding:8px 20px;font-weight:bold;min-width:80px;}}
    """

class BoutonOr(QPushButton):
    def __init__(self, txt, parent=None, grand=False):
        super().__init__(txt, parent)
        self.setFont(QFont("Segoe UI", 13 if grand else 11, QFont.Weight.Bold))
        self.setMinimumHeight(52 if grand else 44)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setStyleSheet(btn_or())

class BoutonSec(QPushButton):
    def __init__(self, txt, parent=None):
        super().__init__(txt, parent)
        self.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.setMinimumHeight(40)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setStyleSheet(btn_sec())

# ══════════════════════════════════════════════════════════════════
#  CARTE LIVRE
# ══════════════════════════════════════════════════════════════════
class CarteLivre(QFrame):
    def __init__(self, livre, cb_couverture, cb_lire, cb_emprunter, parent=None):
        super().__init__(parent)
        self.livre = livre
        self.cb_couverture = cb_couverture
        self.setFixedSize(285, 370)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self._build(cb_lire, cb_emprunter)
        self._style(False)

    def _build(self, cb_lire, cb_emprunter):
        lo = QVBoxLayout(self)
        lo.setContentsMargins(16, 16, 16, 14)
        lo.setSpacing(7)

        # En-tête
        row = QHBoxLayout(); row.setSpacing(10)
        em = QLabel(self.livre["emoji"])
        em.setFont(QFont("Segoe UI", 28)); em.setFixedSize(50, 50)
        em.setAlignment(Qt.AlignmentFlag.AlignCenter)
        em.setStyleSheet(f"background:{C('fond_secondaire')};border-radius:10px;")
        row.addWidget(em)

        meta = QVBoxLayout(); meta.setSpacing(3)
        nd = nb_dispo(self.livre); ex = self.livre["exemplaires"]
        b_txt   = f"✓ {nd}/{ex} dispo" if nd > 0 else f"✗ 0/{ex} — épuisé"
        b_style = (f"background:#1B3A2B;color:{C('vert')};border-radius:7px;padding:2px 8px;font-size:10px;font-weight:bold;"
                   if nd > 0 else
                   f"background:#3A1B1B;color:{C('rouge')};border-radius:7px;padding:2px 8px;font-size:10px;font-weight:bold;")
        badge = QLabel(b_txt); badge.setStyleSheet(b_style)

        # Community rating
        info_note = note_moyenne(self.livre["titre"])
        if info_note:
            moy, nb_n = info_note
            note_txt = f"⭐ {moy:.1f}/10  ({nb_n} avis)"
            note_col  = C('accent')
        else:
            note_txt = f"★ {self.livre['note']}  •  {self.livre['pages']}p"
            note_col  = C('accent')
        note = QLabel(note_txt); note.setFont(QFont("Segoe UI", 9))
        note.setStyleSheet(f"color:{note_col};")

        genre = QLabel(f"{self.livre['genre']}  •  {self.livre['annee']}")
        genre.setFont(QFont("Segoe UI", 8)); genre.setStyleSheet(f"color:{C('texte_m')};")
        for w in (badge, note, genre): meta.addWidget(w)
        row.addLayout(meta); row.setStretch(1, 1)
        lo.addLayout(row)

        titre = QLabel(self.livre["titre"])
        titre.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        titre.setStyleSheet(f"color:{C('texte_p')};"); titre.setWordWrap(True); titre.setFixedHeight(42)
        lo.addWidget(titre)

        auteur = QLabel(f"par {self.livre['auteur']}")
        auteur.setFont(QFont("Segoe UI", 9, QFont.Weight.Medium))
        auteur.setStyleSheet(f"color:{C('accent')};"); auteur.setWordWrap(True)
        lo.addWidget(auteur)

        res_txt = self.livre["resume"]
        court = (res_txt[:100] + "…") if len(res_txt) > 100 else res_txt
        res = QLabel(court); res.setFont(QFont("Segoe UI", 9))
        res.setStyleSheet(f"color:{C('texte_s')};"); res.setWordWrap(True); res.setFixedHeight(52)
        lo.addWidget(res)
        lo.addStretch()

        btns = QHBoxLayout(); btns.setSpacing(6)

        # Couverture button
        b_couv = QPushButton("🎨 Couverture")
        b_couv.setFixedHeight(32); b_couv.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        b_couv.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        b_couv.setStyleSheet(f"""
            QPushButton{{background:{C('fond_secondaire')};color:{C('texte_s')};
                border:1px solid {C('bordure')};border-radius:8px;padding:0 6px;}}
            QPushButton:hover{{background:{C('accent')};border-color:{C('accent')};color:#0D0A00;}}
        """)
        b_couv.clicked.connect(lambda: self.cb_couverture(self.livre))

        b_lire = QPushButton("📖 Résumé")
        b_lire.setFixedHeight(32); b_lire.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        b_lire.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        b_lire.setStyleSheet(f"""
            QPushButton{{background:{C('fond_secondaire')};color:{C('texte_p')};
                border:1px solid {C('bordure')};border-radius:8px;padding:0 6px;}}
            QPushButton:hover{{background:{C('bleu')};border-color:{C('bleu')};color:white;}}
        """)
        b_lire.clicked.connect(lambda: cb_lire(self.livre))

        b_emp = QPushButton("🏛️ Emprunter")
        b_emp.setFixedHeight(32); b_emp.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        b_emp.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        b_emp.setEnabled(est_dispo(self.livre))
        if est_dispo(self.livre):
            b_emp.setStyleSheet(f"""
                QPushButton{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {C('accent')},stop:1 {C('accent_clair')});
                    color:#0D0A00;border:none;border-radius:8px;padding:0 6px;font-weight:bold;}}
                QPushButton:hover{{background:{C('accent_clair')};}}
            """)
        else:
            b_emp.setStyleSheet(f"""
                QPushButton{{background:{C('texte_m')};color:{C('fond_secondaire')};
                    border:none;border-radius:8px;padding:0 6px;}}
            """)
        b_emp.clicked.connect(lambda: cb_emprunter(self.livre))
        btns.addWidget(b_couv); btns.addWidget(b_lire); btns.addWidget(b_emp)
        lo.addLayout(btns)

    def _style(self, h):
        f = C('fond_carte_hover') if h else C('fond_carte')
        b = C('accent') if h else C('bordure')
        self.setStyleSheet(f"QFrame{{background:{f};border:1.5px solid {b};border-radius:14px;}}")

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.cb_couverture(self.livre)
        super().mouseReleaseEvent(e)

    def enterEvent(self, e): self._style(True);  super().enterEvent(e)
    def leaveEvent(self, e): self._style(False); super().leaveEvent(e)

# ══════════════════════════════════════════════════════════════════
#  PAGE COUVERTURE — couverture réelle depuis Open Library
# ══════════════════════════════════════════════════════════════════
class PageCouverture(QWidget):
    """
    Affiche la couverture réelle du livre (Open Library) dans un panneau gauche
    immersif, avec un panneau droit d'informations.
    """
    retour       = Signal()
    vers_lecture = Signal(dict)
    vers_emprunt = Signal(dict)

    PALETTES = {
        "drame":           ("#3D0000", "#7A0000", "#FF6B6B"),
        "nouvelle":        ("#003838", "#006060", "#4DD0C4"),
        "science-fiction": ("#0A0020", "#3D0070", "#BB80FF"),
        "cuisine":         ("#3E1800", "#B03A00", "#FF8C55"),
        "voyage":          ("#001A36", "#014F86", "#56B4E9"),
        "dev-perso":       ("#072000", "#1A5C00", "#7BC67E"),
        "entrepreneuriat": ("#1A1000", "#CC5500", "#FFAA44"),
        "science":         ("#000E30", "#003380", "#5599FF"),
        "benevolat":       ("#200040", "#5A0099", "#CC88FF"),
        "roman":           ("#1A1428", "#2C2040", "#9988CC"),
        "epopee":          ("#2A1400", "#7A3800", "#D4884A"),
        "arts":            ("#1A0030", "#6A0060", "#EE88DD"),
        "histoire":        ("#1A1000", "#4A3000", "#C8A060"),
    }
    def _palette(self, tag):
        for k, v in self.PALETTES.items():
            if k in (tag or "roman").lower(): return v
        return ("#1A1A2E", "#16213E", "#88AADD")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.livre  = None
        self.membre = None
        self._left_content  = None
        self._right_content = None
        self._cover_thread  = None   # QThread en cours pour ce livre
        self._cover_img_lbl = None   # QLabel affichant la couverture réelle

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)

        # Panneau gauche (fixe 390 px)
        self.left_outer = QWidget()
        self.left_outer.setFixedWidth(390)
        self.left_outer_lo = QVBoxLayout(self.left_outer)
        self.left_outer_lo.setContentsMargins(0, 0, 0, 0); self.left_outer_lo.setSpacing(0)
        root.addWidget(self.left_outer)

        # Panneau droit (scroll)
        self.scroll_r = QScrollArea()
        self.scroll_r.setWidgetResizable(True)
        self.scroll_r.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_r.setStyleSheet(scroll_css())
        root.addWidget(self.scroll_r, 1)

    # ── Helpers ────────────────────────────────────────────────────
    def _replace_left(self):
        """Supprime l'ancien contenu gauche et retourne un QFrame vierge."""
        if self._left_content is not None:
            self.left_outer_lo.removeWidget(self._left_content)
            self._left_content.deleteLater()
        lc = QFrame(self.left_outer)
        self._left_content = lc
        self.left_outer_lo.addWidget(lc)
        return lc

    def _replace_right(self):
        """Supprime l'ancien contenu droit et retourne un QWidget vierge."""
        rc = QWidget()
        rc.setStyleSheet(f"background:{C('fond_primaire')};")
        self._right_content = rc
        self.scroll_r.setWidget(rc)
        return rc

    # ── Panneau gauche : couverture réelle ─────────────────────────
    def _build_left(self, livre, acc, dark, mid):
        """Construit le panneau gauche (image + footer).
        Retourne (lc_frame, cover_img_lbl, footer_frame).
        """
        lc = self._replace_left()
        lc.setStyleSheet("QFrame{background:#08090E;border:none;}")
        left_lo = QVBoxLayout(lc)
        left_lo.setContentsMargins(0, 0, 0, 0); left_lo.setSpacing(0)

        # ── Conteneur image (fond de secours = gradient) ─────────
        self._img_container = QFrame()
        self._img_container.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._img_container.setStyleSheet(
            f"QFrame{{background:qlineargradient(x1:0,y1:0,x2:0.8,y2:1,"
            f"stop:0 {dark},stop:0.55 {mid},stop:1 {dark});border:none;}}"
        )
        ic_lo = QVBoxLayout(self._img_container)
        ic_lo.setContentsMargins(0, 0, 0, 0); ic_lo.setSpacing(0)

        # La véritable image (cachée tant que non chargée)
        self._cover_img_lbl = QLabel()
        self._cover_img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._cover_img_lbl.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._cover_img_lbl.setScaledContents(False)
        self._cover_img_lbl.setStyleSheet("background:transparent;")
        self._cover_img_lbl.hide()
        ic_lo.addWidget(self._cover_img_lbl)

        # Placeholder animé (visible tant que la vraie image n'est pas là)
        self._placeholder = QWidget()
        self._placeholder.setStyleSheet("background:transparent;")
        ph_lo = QVBoxLayout(self._placeholder)
        ph_lo.setContentsMargins(28, 28, 28, 20); ph_lo.setSpacing(0)

        # Cercles décoratifs
        top_row = QHBoxLayout(); top_row.setSpacing(8)
        for size, alpha in [(44, "0.07"), (30, "0.12"), (20, "0.18")]:
            dot = QLabel(); dot.setFixedSize(size, size)
            dot.setStyleSheet(f"background:rgba(255,255,255,{alpha});border-radius:{size//2}px;")
            top_row.addWidget(dot, alignment=Qt.AlignmentFlag.AlignVCenter)
        top_row.addStretch()
        ph_lo.addLayout(top_row); ph_lo.addSpacing(8)

        # Badge genre
        gt = livre['genre'][:26] + ("…" if len(livre['genre'])>26 else "")
        bg = QLabel(f"  {gt}  ")
        bg.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold)); bg.setMaximumWidth(330)
        bg.setStyleSheet(
            "color:rgba(255,255,255,0.9);background:rgba(255,255,255,0.15);"
            "border:1px solid rgba(255,255,255,0.35);border-radius:9px;padding:3px 8px;"
        )
        ph_lo.addWidget(bg); ph_lo.addSpacing(6)

        # Bandes de points
        sr = QHBoxLayout(); sc = QVBoxLayout(); sc.setSpacing(5)
        for _ in range(6):
            d = QLabel(); d.setFixedSize(4, 4)
            d.setStyleSheet("background:rgba(255,255,255,0.25);border-radius:2px;")
            sc.addWidget(d)
        sr.addLayout(sc); sr.addStretch()
        ph_lo.addLayout(sr); ph_lo.addStretch(1)

        # Emoji central
        em_bg = QFrame(); em_bg.setFixedSize(120, 120)
        em_bg.setStyleSheet(
            "background:rgba(255,255,255,0.07);"
            "border:1px solid rgba(255,255,255,0.14);border-radius:60px;"
        )
        em_in = QVBoxLayout(em_bg); em_in.setContentsMargins(0, 0, 0, 0)
        em2 = QLabel(livre["emoji"]); em2.setFont(QFont("Segoe UI", 56))
        em2.setAlignment(Qt.AlignmentFlag.AlignCenter); em2.setStyleSheet("background:transparent;")
        em_in.addWidget(em2)
        ph_lo.addWidget(em_bg, alignment=Qt.AlignmentFlag.AlignCenter)
        ph_lo.addStretch(1)

        # Indicateur de chargement
        self._loading_lbl = QLabel("⏳  Chargement de la couverture…")
        self._loading_lbl.setFont(QFont("Segoe UI", 8))
        self._loading_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._loading_lbl.setStyleSheet("color:rgba(255,255,255,0.45);background:transparent;")
        ph_lo.addWidget(self._loading_lbl); ph_lo.addSpacing(8)

        ic_lo.addWidget(self._placeholder)
        left_lo.addWidget(self._img_container, 1)

        # ── Ligne dorée ───────────────────────────────────────────
        line = QFrame(); line.setFixedHeight(2)
        line.setStyleSheet(
            f"background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 transparent,stop:0.2 {acc},stop:0.8 {acc},stop:1 transparent);border:none;"
        )
        left_lo.addWidget(line)

        # ── Footer ────────────────────────────────────────────────
        footer = QFrame()
        footer.setStyleSheet(
            "QFrame{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            "stop:0 #0A0C14,stop:1 #13161F);border:none;}"
        )
        fl = QVBoxLayout(footer); fl.setContentsMargins(18, 14, 18, 14); fl.setSpacing(4)

        tl = QLabel(livre["titre"])
        tl.setFont(QFont("Segoe UI", 16, QFont.Weight.Black))
        tl.setStyleSheet("color:white;background:transparent;"); tl.setWordWrap(True)

        al = QLabel(f"✍  {livre['auteur']}")
        al.setFont(QFont("Segoe UI", 10))
        al.setStyleSheet(f"color:{acc};background:transparent;"); al.setWordWrap(True)

        ml = QLabel(f"{livre['annee']}  ·  {livre['pages']} pages")
        ml.setFont(QFont("Segoe UI", 8)); ml.setStyleSheet("color:rgba(255,255,255,0.5);background:transparent;")

        nd = nb_dispo(livre)
        av_col = "#3FB950" if nd > 0 else "#F85149"
        av_lbl = QLabel(f"{'✓' if nd>0 else '✗'}  {nd}/{livre['exemplaires']} exemplaire(s) disponible(s)")
        av_lbl.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        av_lbl.setStyleSheet(f"color:{av_col};background:transparent;")

        for w in (tl, al, ml, av_lbl): fl.addWidget(w)
        left_lo.addWidget(footer)
        return lc

    # ── Affichage de l'image chargée ──────────────────────────────
    def _show_real_cover(self, data: bytes):
        """Affiche la vraie couverture (appelé depuis le thread ou le cache)."""
        if self._cover_img_lbl is None: return
        px = QPixmap()
        px.loadFromData(data)
        if px.isNull(): return
        # Redimensionner pour remplir 390px de large tout en gardant les proportions
        w = self._img_container.width()  if self._img_container.width()  > 50 else 390
        h = self._img_container.height() if self._img_container.height() > 50 else 520
        if w <= 0: w = 390
        if h <= 0: h = 520
        scaled = px.scaled(w, h,
                           Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                           Qt.TransformationMode.SmoothTransformation)
        # Centrer/croper si plus large
        if scaled.width() > w:
            x = (scaled.width() - w) // 2
            scaled = scaled.copy(x, 0, w, scaled.height())
        if scaled.height() > h:
            scaled = scaled.copy(0, 0, scaled.width(), h)
        self._cover_img_lbl.setPixmap(scaled)
        self._cover_img_lbl.show()
        self._placeholder.hide()
        # Fond du container : noir pur pour valoriser l'image
        self._img_container.setStyleSheet("QFrame{background:#000;border:none;}")

    def _on_cover_ready(self, titre: str, data: bytes):
        if self.livre and self.livre["titre"] == titre:
            self._show_real_cover(data)

    def _on_cover_error(self, titre: str):
        if self.livre and self.livre["titre"] == titre and self._loading_lbl:
            self._loading_lbl.setText("📚  Couverture indisponible")

    # ── Panneau droit : infos ──────────────────────────────────────
    def _build_right(self, livre, membre, acc, nd2):
        rc = self._replace_right()
        right_lo = QVBoxLayout(rc)
        right_lo.setContentsMargins(48, 36, 48, 40); right_lo.setSpacing(14)

        btn_back = QPushButton("← Retour à la bibliothèque")
        btn_back.setFixedHeight(38); btn_back.setMaximumWidth(270)
        btn_back.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        btn_back.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_back.setStyleSheet(
            f"QPushButton{{background:transparent;color:{C('accent')};"
            f"border:1.5px solid {C('accent')};border-radius:9px;padding:0 16px;}}"
            f"QPushButton:hover{{background:{C('accent')};color:#0D0A00;}}"
        )
        btn_back.clicked.connect(self.retour.emit)
        right_lo.addWidget(btn_back); right_lo.addSpacing(10)

        # Badge genre
        tag_row = QHBoxLayout()
        for (emoji_g, label_g, code_g) in TOUS_GENRES:
            if code_g == livre.get("genre_tag", ""):
                gb = QLabel(f"  {emoji_g}  {label_g}  ")
                gb.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                gb.setStyleSheet(
                    f"color:{acc};background:rgba(212,175,55,0.10);"
                    f"border:1px solid rgba(212,175,55,0.30);border-radius:10px;padding:4px 10px;"
                )
                tag_row.addWidget(gb); break
        tag_row.addStretch(); right_lo.addLayout(tag_row)

        # Titre & auteur
        title_lbl = QLabel(livre["titre"])
        title_lbl.setFont(QFont("Segoe UI", 26, QFont.Weight.Black))
        title_lbl.setStyleSheet(f"color:{C('texte_p')};"); title_lbl.setWordWrap(True)
        right_lo.addWidget(title_lbl)
        auteur_lbl = QLabel(f"✍  {livre['auteur']}")
        auteur_lbl.setFont(QFont("Segoe UI", 13)); auteur_lbl.setStyleSheet(f"color:{C('accent')};")
        right_lo.addWidget(auteur_lbl)

        # Méta
        meta_f = QFrame()
        meta_f.setStyleSheet(f"background:{C('fond_carte')};border:1px solid {C('bordure')};border-radius:12px;")
        meta_lo = QHBoxLayout(meta_f); meta_lo.setContentsMargins(20, 14, 20, 14); meta_lo.setSpacing(28)
        def meta_item(ico, lbl, val, col=None):
            vl = QVBoxLayout(); vl.setSpacing(2)
            l1 = QLabel(f"{ico}  {lbl}"); l1.setFont(QFont("Segoe UI", 8)); l1.setStyleSheet(f"color:{C('texte_m')};")
            l2 = QLabel(val); l2.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold)); l2.setStyleSheet(f"color:{col or C('texte_p')};")
            vl.addWidget(l1); vl.addWidget(l2); return vl
        meta_lo.addLayout(meta_item("📅", "Année", str(livre['annee'])))
        meta_lo.addLayout(meta_item("📄", "Pages", f"{livre['pages']} p"))
        meta_lo.addLayout(meta_item("📦", "Stock",
                                    f"{nd2}/{livre['exemplaires']} dispo" if nd2 > 0 else "Épuisé",
                                    C('vert') if nd2 > 0 else C('rouge')))
        meta_lo.addStretch(); right_lo.addWidget(meta_f)

        # Notes communauté
        info_n = note_moyenne(livre["titre"])
        rat_f = QFrame()
        rat_f.setStyleSheet(f"background:{C('fond_carte')};border:1px solid {C('bordure')};border-radius:12px;")
        rl = QVBoxLayout(rat_f); rl.setContentsMargins(20, 14, 20, 14); rl.setSpacing(6)
        rt_lbl = QLabel("⭐ Évaluations de la Communauté")
        rt_lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold)); rt_lbl.setStyleSheet(f"color:{C('texte_s')};")
        rl.addWidget(rt_lbl)
        if info_n:
            moy, nb_n = info_n; filled = round(moy)
            sr2 = QHBoxLayout(); sr2.setSpacing(3)
            for i in range(1, 11):
                s = QLabel("★" if i <= filled else "☆"); s.setFont(QFont("Segoe UI", 16))
                s.setStyleSheet(f"color:{C('accent') if i <= filled else C('texte_m')};")
                sr2.addWidget(s)
            sc2 = QLabel(f"  {moy:.1f}/10  ({nb_n} avis)")
            sc2.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold)); sc2.setStyleSheet(f"color:{C('texte_p')};")
            sr2.addWidget(sc2); sr2.addStretch(); rl.addLayout(sr2)
        else:
            no_r = QLabel("Aucun avis pour l'instant. Empruntez ce livre et soyez le premier à le noter !")
            no_r.setFont(QFont("Segoe UI", 9)); no_r.setWordWrap(True); no_r.setStyleSheet(f"color:{C('texte_m')};")
            rl.addWidget(no_r)
        cle_m = f"{membre['nom'].lower()}_{membre['prenom'].lower()}"
        cle_n = f"{cle_m}|{livre['titre']}"
        if cle_n in NOTES_MEMBRES:
            ma = NOTES_MEMBRES[cle_n]
            ma_lbl = QLabel(f"  ✏️  Votre note : {ma} / 10")
            ma_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold)); ma_lbl.setStyleSheet(f"color:{acc};")
            rl.addWidget(ma_lbl)
        right_lo.addWidget(rat_f)

        # Résumé
        res_title = QLabel("📄  Résumé complet")
        res_title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        res_title.setStyleSheet(f"color:{C('texte_s')};letter-spacing:1px;")
        right_lo.addWidget(res_title)
        res_box = QTextEdit(); res_box.setReadOnly(True); res_box.setFont(QFont("Segoe UI", 11))
        res_box.setPlainText(livre["resume"]); res_box.setMinimumHeight(100); res_box.setMaximumHeight(155)
        res_box.setStyleSheet(
            f"QTextEdit{{background:{C('fond_carte')};color:{C('texte_p')};"
            f"border:1px solid {C('bordure')};border-radius:10px;padding:14px;}}"
        )
        right_lo.addWidget(res_box)

        # Recommandation personnalisée
        rec = QLabel(f"✨  Ce livre est recommandé pour votre profil ({membre['age']} ans). Bonne lecture !")
        rec.setFont(QFont("Segoe UI", 10)); rec.setWordWrap(True)
        rec.setStyleSheet(
            f"color:{C('texte_p')};background:rgba(212,175,55,0.08);"
            "border:1px solid rgba(212,175,55,0.22);border-radius:10px;padding:12px 16px;"
        )
        right_lo.addWidget(rec)

        # Boutons action (une seule ligne, jamais dupliqués)
        act_lo = QHBoxLayout(); act_lo.setSpacing(12)
        btn_lire = BoutonSec("📖 Voir le résumé détaillé"); btn_lire.setMinimumHeight(50)
        btn_lire.clicked.connect(lambda: self.vers_lecture.emit(self.livre))
        btn_emp = BoutonOr("🏛️ Emprunter ce livre"); btn_emp.setMinimumHeight(50)
        btn_emp.setEnabled(nd2 > 0)
        if nd2 == 0:
            btn_emp.setStyleSheet(
                f"QPushButton{{background:{C('texte_m')};color:{C('fond_secondaire')};"
                "border:none;border-radius:10px;padding:0 24px;font-weight:bold;}}"
            )
        btn_emp.clicked.connect(lambda: self.vers_emprunt.emit(self.livre))
        act_lo.addWidget(btn_lire, 1); act_lo.addWidget(btn_emp, 2)
        right_lo.addLayout(act_lo)
        right_lo.addStretch()

    # ── Méthode principale ─────────────────────────────────────────
    def charger(self, livre, membre):
        self.livre  = livre
        self.membre = membre
        tag = livre.get("genre_tag", "roman")
        dark, mid, acc = self._palette(tag)
        nd2 = nb_dispo(livre)

        # Arrêter le thread précédent s'il tourne encore
        if self._cover_thread and self._cover_thread.isRunning():
            self._cover_thread.cover_ready.disconnect()
            self._cover_thread.cover_error.disconnect()
            self._cover_thread.quit()
            self._cover_thread = None

        # Construire les deux panneaux
        self._build_left(livre, acc, dark, mid)
        self._build_right(livre, membre, acc, nd2)

        # Vérifier le cache puis lancer le thread si nécessaire
        cached = cover_cached(livre["titre"])
        if cached:
            self._show_real_cover(cached)
        else:
            t = CoverThread(livre["titre"], livre["auteur"], self)
            t.cover_ready.connect(self._on_cover_ready)
            t.cover_error.connect(self._on_cover_error)
            self._cover_thread = t
            t.start()
# ══════════════════════════════════════════════════════════════════
#  DIALOGUE NOTATION (1 – 10)
# ══════════════════════════════════════════════════════════════════
class DialogNotation(QDialog):
    def __init__(self, livre, parent=None):
        super().__init__(parent)
        self.livre = livre
        self.note_choisie = None
        self.setWindowTitle("Votre avis")
        self.setModal(True)
        self.setFixedSize(540, 310)
        self.setStyleSheet(f"background:{C('fond_carte')};")
        self._build()

    def _build(self):
        lo = QVBoxLayout(self); lo.setContentsMargins(36, 28, 36, 28); lo.setSpacing(14)

        # Title
        titre = self.livre["titre"]
        t = QLabel(f"{self.livre['emoji']}  Votre avis sur\n« {titre} »")
        t.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        t.setStyleSheet(f"color:{C('texte_p')};")
        t.setWordWrap(True); lo.addWidget(t)

        sub = QLabel("Notez ce livre de 1 (faible) à 10 (excellent) pour aider toute la communauté :")
        sub.setFont(QFont("Segoe UI", 10)); sub.setStyleSheet(f"color:{C('texte_s')};")
        sub.setWordWrap(True); lo.addWidget(sub)

        # Rating buttons 1-10
        btn_row = QHBoxLayout(); btn_row.setSpacing(6)
        self._note_btns = []
        for i in range(1, 11):
            b = QPushButton(str(i)); b.setFixedSize(42, 42)
            b.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            b.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            b.clicked.connect(lambda _, n=i: self._select(n))
            self._note_btns.append(b)
            btn_row.addWidget(b)
        self._update_btn_styles(0)
        lo.addLayout(btn_row)

        # Label note choisie
        self.note_label = QLabel("Choisissez une note ci-dessus")
        self.note_label.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.note_label.setStyleSheet(f"color:{C('texte_m')};")
        self.note_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lo.addWidget(self.note_label)

        # Buttons
        acts = QHBoxLayout(); acts.setSpacing(10)
        btn_skip = QPushButton("Passer sans noter")
        btn_skip.setFixedHeight(42); btn_skip.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        btn_skip.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_skip.setStyleSheet(
            f"QPushButton{{background:transparent;color:{C('texte_s')};"
            f"border:1px solid {C('bordure')};border-radius:10px;padding:0 18px;}}"
            f"QPushButton:hover{{border-color:{C('texte_p')};color:{C('texte_p')};}}"
        )
        btn_skip.clicked.connect(self.reject)

        self.btn_ok = QPushButton("✓ Valider ma note")
        self.btn_ok.setFixedHeight(42); self.btn_ok.setEnabled(False)
        self.btn_ok.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.btn_ok.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_ok.setStyleSheet(btn_or())
        self.btn_ok.clicked.connect(self.accept)

        acts.addWidget(btn_skip, 1); acts.addWidget(self.btn_ok, 2)
        lo.addLayout(acts)

    def _select(self, n):
        self.note_choisie = n
        self._update_btn_styles(n)
        self.btn_ok.setEnabled(True)
        stars = "★" * n + "☆" * (10 - n)
        labels = ["", "😞 Très décevant", "😐 Décevant", "😑 Passable", "🙂 Correct",
                  "😊 Bien", "😄 Très bien", "🤩 Excellent", "⭐ Fantastique",
                  "🏆 Chef-d'œuvre", "💎 Parfait, incontournable !"]
        self.note_label.setText(f"{stars}  —  {n}/10  {labels[n]}")
        self.note_label.setStyleSheet(f"color:{C('accent')};font-weight:bold;")

    def _update_btn_styles(self, selected):
        for i, b in enumerate(self._note_btns, 1):
            if i <= selected:
                b.setStyleSheet(
                    f"QPushButton{{background:{C('accent')};color:#0D0A00;"
                    f"border:2px solid {C('accent_clair')};border-radius:21px;font-weight:bold;}}"
                    f"QPushButton:hover{{background:{C('accent_clair')};}}"
                )
            else:
                b.setStyleSheet(
                    f"QPushButton{{background:{C('fond_secondaire')};color:{C('texte_p')};"
                    f"border:1.5px solid {C('bordure')};border-radius:21px;}}"
                    f"QPushButton:hover{{background:{C('accent')};color:#0D0A00;border-color:{C('accent')};}}"
                )

# ══════════════════════════════════════════════════════════════════
#  PROVERBES AFRICAINS (rotation aléatoire à chaque connexion)
# ══════════════════════════════════════════════════════════════════
PROVERBES_AFRICAINS = [
    ('"Un livre est un jardin\nque l\'on porte dans sa poche."\n— Proverbe africain'),
    ('"Si tu veux aller vite, marche seul.\nSi tu veux aller loin, marche ensemble."\n— Proverbe africain'),
    ('"La connaissance est comme un jardin :\nsi elle n\'est pas cultivée, elle ne peut être récoltée."\n— Proverbe guinéen'),
    ('"L\'éducation est la clé\nqui ouvre la porte dorée de la liberté."\n— George Washington Carver'),
    ('"Celui qui apprend mais ne pense pas\nest perdu. Celui qui pense mais n\'apprend pas\nest en grand danger."\n— Proverbe mandingue'),
    ('"Un enfant qui n\'est pas éduqué\npar son village sera éduqué par la vie."\n— Proverbe africain'),
    ('"Seul on va plus vite,\nensemble on va plus loin."\n— Proverbe africain'),
    ('"La nuit porte conseil,\nmais c\'est le matin qui donne la sagesse."\n— Proverbe ivoirien'),
    ('"L\'arbre ne tombe pas\nau premier coup de hache."\n— Proverbe africain'),
    ('"Le cœur de celui qui donne\nvaut plus que ce qu\'il donne."\n— Proverbe yoruba'),
    ('"Quelle que soit la longueur de la nuit,\nle jour finit toujours par se lever."\n— Proverbe africain'),
    ('"Ramasser un mot vaut mieux\nque ramasser une pierre."\n— Proverbe wolof'),
    ('"La sagesse ne s\'achète pas au marché,\nelle s\'acquiert avec l\'expérience."\n— Proverbe akan'),
    ('"Un lion ne se retourne pas\nquand un chien aboie."\n— Proverbe africain'),
    ('"C\'est en forgeant qu\'on devient forgeron,\nc\'est en lisant qu\'on devient savant."\n— Proverbe malinké'),
]

def proverbe_aleatoire() -> str:
    return random.choice(PROVERBES_AFRICAINS)

# ══════════════════════════════════════════════════════════════════
#  CACHE & TÉLÉCHARGEMENT DES COUVERTURES RÉELLES
# ══════════════════════════════════════════════════════════════════
COVERS_DIR = os.path.join(os.path.expanduser("~"), ".bibliotheque_covers")
os.makedirs(COVERS_DIR, exist_ok=True)

def _safe_name(titre: str) -> str:
    return "".join(c if (c.isalnum() or c in " -_") else "_" for c in titre).strip()[:60]

def cover_cache_path(titre: str) -> str:
    return os.path.join(COVERS_DIR, f"{_safe_name(titre)}.jpg")

def cover_cached(titre: str):
    """Retourne les bytes JPEG si la couverture est en cache, None sinon."""
    p = cover_cache_path(titre)
    if os.path.exists(p) and os.path.getsize(p) > 2000:
        try:
            with open(p, "rb") as f: return f.read()
        except Exception: pass
    return None

def save_cover_cache(titre: str, data: bytes):
    try:
        with open(cover_cache_path(titre), "wb") as f: f.write(data)
    except Exception as ex:
        print(f"[Cache couverture] {ex}")


class CoverThread(QThread):
    """
    Télécharge la couverture depuis Open Library dans un thread séparé.
    cover_ready(titre, bytes_jpeg) | cover_error(titre)
    """
    cover_ready = Signal(str, bytes)
    cover_error = Signal(str)
    _HEADERS = {"User-Agent": "Bibliotheque-CI/5.1"}

    def __init__(self, titre: str, auteur: str, parent=None):
        super().__init__(parent)
        self.titre  = titre
        self.auteur = auteur

    def _fetch(self, url: str, timeout: int = 14) -> bytes:
        req = urllib.request.Request(url, headers=self._HEADERS)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()

    def _search_cover_id(self, params: dict):
        raw = self._fetch("https://openlibrary.org/search.json?" + urllib.parse.urlencode(params))
        for doc in json.loads(raw).get("docs", []):
            if "cover_i" in doc:
                return doc["cover_i"]
        return None

    def run(self):
        try:
            cid = self._search_cover_id({
                "title": self.titre, "author": self.auteur,
                "limit": "3", "fields": "cover_i",
            })
            if cid is None:
                cid = self._search_cover_id({"title": self.titre, "limit": "3", "fields": "cover_i"})
            if cid is None:
                self.cover_error.emit(self.titre); return

            img = self._fetch(f"https://covers.openlibrary.org/b/id/{cid}-L.jpg", timeout=20)
            if len(img) < 2000:
                self.cover_error.emit(self.titre); return

            save_cover_cache(self.titre, img)
            self.cover_ready.emit(self.titre, img)
        except Exception as ex:
            print(f"[Couverture] {self.titre}: {ex}")
            self.cover_error.emit(self.titre)


# ══════════════════════════════════════════════════════════════════
#  PAGE INSCRIPTION (avec sélection de genres)
# ══════════════════════════════════════════════════════════════════
class PageInscription(QWidget):
    inscription_reussie = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._genre_selectionnes = set()
        self._build()

    def _build(self):
        lo = QHBoxLayout(self); lo.setContentsMargins(0, 0, 0, 0); lo.setSpacing(0)

        # ── Panneau gauche ─────────────────────────────────────
        g = QWidget(); g.setFixedWidth(400)
        g.setStyleSheet("background:qlineargradient(x1:0,y1:0,x2:0.3,y2:1,"
                        "stop:0 #1A2040,stop:0.6 #0F1428,stop:1 #0A0E1A);")
        gl = QVBoxLayout(g); gl.setContentsMargins(36, 48, 36, 48); gl.setSpacing(0)

        logo = QFrame(); logo.setFixedSize(70, 70)
        logo.setStyleSheet("background:qlineargradient(x1:0,y1:0,x2:1,y2:1,"
                           "stop:0 #D4AF37,stop:1 #A08020);border-radius:18px;")
        lic = QLabel("📚", logo); lic.setFont(QFont("Segoe UI", 30))
        lic.setAlignment(Qt.AlignmentFlag.AlignCenter); lic.setGeometry(0,0,70,70)
        lic.setStyleSheet("background:transparent;color:white;")
        gl.addWidget(logo); gl.addSpacing(20)

        t = QLabel("La\nBibliothèque"); t.setFont(QFont("Segoe UI", 32, QFont.Weight.Black))
        t.setStyleSheet("color:#E6EDF3;"); t.setWordWrap(True); gl.addWidget(t); gl.addSpacing(8)

        st = QLabel("Bibliothèque Classique\nde Côte d'Ivoire")
        st.setFont(QFont("Segoe UI", 12)); st.setStyleSheet("color:#D4AF37;")
        st.setWordWrap(True); gl.addWidget(st); gl.addSpacing(28)

        for val, desc, col in [
            (f"{len(LIVRES_JEUNESSE)+len(LIVRES_ADULTES)+len(LIVRES_SENIORS)}+", "Livres disponibles", "#D4AF37"),
            ("100 %", "Littérature africaine & mondiale", "#3FB950"),
            (str(len(TOUS_GENRES)), "Genres au choix", "#58A6FF"),
        ]:
            sf = QFrame()
            sf.setStyleSheet("QFrame{background:rgba(255,255,255,0.06);"
                             "border:1px solid rgba(255,255,255,0.10);border-radius:10px;}")
            sl = QVBoxLayout(sf); sl.setContentsMargins(16,12,16,12); sl.setSpacing(2)
            v = QLabel(val); v.setFont(QFont("Segoe UI",20,QFont.Weight.Bold)); v.setStyleSheet(f"color:{col};")
            d = QLabel(desc); d.setFont(QFont("Segoe UI",9)); d.setStyleSheet("color:#8B949E;")
            sl.addWidget(v); sl.addWidget(d); gl.addWidget(sf); gl.addSpacing(8)

        gl.addStretch()
        self.cit_lbl = QLabel(proverbe_aleatoire())
        self.cit_lbl.setFont(QFont("Segoe UI", 9))
        self.cit_lbl.setStyleSheet("color:#484F58;font-style:italic;")
        self.cit_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cit_lbl.setWordWrap(True)
        gl.addWidget(self.cit_lbl)
        lo.addWidget(g)

        # ── Panneau droit ──────────────────────────────────────
        d = QWidget(); d.setStyleSheet(f"background:{C('fond_primaire')};")
        dl = QVBoxLayout(d); dl.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(scroll_css())

        form_w = QWidget(); form_w.setStyleSheet(f"background:{C('fond_primaire')};")
        form_lo = QVBoxLayout(form_w); form_lo.setContentsMargins(60, 40, 60, 40)
        form_lo.setSpacing(0)

        tf = QLabel("Bienvenue !"); tf.setFont(QFont("Segoe UI", 26, QFont.Weight.Bold))
        tf.setStyleSheet(f"color:{C('texte_p')};"); form_lo.addWidget(tf); form_lo.addSpacing(6)
        df = QLabel("Créez votre profil pour accéder\nà votre bibliothèque personnalisée.")
        df.setFont(QFont("Segoe UI", 11)); df.setStyleSheet(f"color:{C('texte_s')};")
        df.setWordWrap(True); form_lo.addWidget(df); form_lo.addSpacing(28)

        def champ(lbl_txt, ph):
            l = QLabel(lbl_txt); l.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            l.setStyleSheet(f"color:{C('texte_s')};"); form_lo.addWidget(l); form_lo.addSpacing(6)
            i = QLineEdit(); i.setMinimumHeight(46); i.setPlaceholderText(ph)
            i.setStyleSheet(inp_style()); form_lo.addWidget(i); form_lo.addSpacing(14)
            return i

        self.i_nom    = champ("Nom de famille", "Ex : Kourouma")
        self.i_prenom = champ("Prénom", "Ex : Amadou")
        self.i_age    = champ("Votre âge", "Ex : 25")
        self.i_age.textChanged.connect(self._cat_hint)

        self.lbl_cat = QLabel(""); self.lbl_cat.setFont(QFont("Segoe UI", 9))
        self.lbl_cat.setStyleSheet(f"color:{C('accent')};padding-left:4px;")
        form_lo.addWidget(self.lbl_cat); form_lo.addSpacing(22)

        # ── Genre preferences ──────────────────────────────────
        genre_title = QLabel("📚 Quels genres de livres vous plaisent ?")
        genre_title.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        genre_title.setStyleSheet(f"color:{C('texte_p')};")
        form_lo.addWidget(genre_title); form_lo.addSpacing(4)

        genre_sub = QLabel("Sélectionnez au moins un genre (votre accueil sera personnalisé) :")
        genre_sub.setFont(QFont("Segoe UI", 9)); genre_sub.setStyleSheet(f"color:{C('texte_s')};")
        form_lo.addWidget(genre_sub); form_lo.addSpacing(10)

        self._genre_btns = {}
        genre_grid = QGridLayout(); genre_grid.setSpacing(8)
        for idx, (emoji_g, label_g, code_g) in enumerate(TOUS_GENRES):
            btn_g = QPushButton(f"{emoji_g}  {label_g}")
            btn_g.setFixedHeight(36)
            btn_g.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            btn_g.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn_g.setCheckable(True)
            btn_g.clicked.connect(lambda checked, c=code_g, b=btn_g: self._toggle_genre(c, b))
            self._genre_btns[code_g] = btn_g
            self._style_genre_btn(btn_g, False)
            genre_grid.addWidget(btn_g, idx // 3, idx % 3)
        form_lo.addLayout(genre_grid); form_lo.addSpacing(8)

        self.lbl_genre_err = QLabel("")
        self.lbl_genre_err.setFont(QFont("Segoe UI", 9))
        self.lbl_genre_err.setStyleSheet(f"color:{C('rouge')};")
        form_lo.addWidget(self.lbl_genre_err); form_lo.addSpacing(20)

        self.btn_ok = BoutonOr("Accéder à ma bibliothèque  →", grand=True)
        self.btn_ok.clicked.connect(self._inscrire)
        form_lo.addWidget(self.btn_ok)
        form_lo.addStretch()

        scroll.setWidget(form_w); dl.addWidget(scroll)
        lo.addWidget(d, 1)

        self.i_nom.returnPressed.connect(lambda: self.i_prenom.setFocus())
        self.i_prenom.returnPressed.connect(lambda: self.i_age.setFocus())
        self.i_age.returnPressed.connect(self._inscrire)

    def _style_genre_btn(self, btn, selected):
        if selected:
            btn.setStyleSheet(
                f"QPushButton{{background:{C('accent')};color:#0D0A00;"
                f"border:2px solid {C('accent_clair')};border-radius:9px;padding:0 10px;}}"
                f"QPushButton:hover{{background:{C('accent_clair')};}}"
            )
        else:
            btn.setStyleSheet(
                f"QPushButton{{background:{C('fond_carte')};color:{C('texte_s')};"
                f"border:1px solid {C('bordure')};border-radius:9px;padding:0 10px;}}"
                f"QPushButton:hover{{background:{C('fond_carte_hover')};color:{C('texte_p')};"
                f"border-color:{C('accent')};}}"
            )

    def _toggle_genre(self, code, btn):
        if code in self._genre_selectionnes:
            self._genre_selectionnes.discard(code)
            self._style_genre_btn(btn, False)
        else:
            self._genre_selectionnes.add(code)
            self._style_genre_btn(btn, True)
        self.lbl_genre_err.setText("")

    def _cat_hint(self, txt):
        try:
            a = int(txt)
            if   a < 18:  self.lbl_cat.setText("📚 Catégorie : Jeunesse (moins de 18 ans)"); self.lbl_cat.setStyleSheet(f"color:{C('vert')};padding-left:4px;")
            elif a <= 42: self.lbl_cat.setText("📗 Catégorie : Adultes (18 – 42 ans)");       self.lbl_cat.setStyleSheet(f"color:{C('bleu')};padding-left:4px;")
            else:         self.lbl_cat.setText("📘 Catégorie : Séniors (42 ans et plus)");    self.lbl_cat.setStyleSheet(f"color:{C('accent')};padding-left:4px;")
        except ValueError:
            self.lbl_cat.setText("")

    def _inscrire(self):
        nom = self.i_nom.text().strip(); prenom = self.i_prenom.text().strip()
        age_t = self.i_age.text().strip()
        if not nom or not prenom: return self._err("Veuillez renseigner votre nom et prénom.")
        if not age_t:             return self._err("Veuillez indiquer votre âge.")
        try:
            age = int(age_t)
            if not (3 <= age <= 120): raise ValueError
        except ValueError:
            return self._err("Veuillez entrer un âge valide (3 – 120 ans).")

        if not self._genre_selectionnes:
            self.lbl_genre_err.setText("⚠  Sélectionnez au moins un genre de lecture.")
            return

        cle = f"{nom.lower()}_{prenom.lower()}"
        existant = next((m for m in TOUS_MEMBRES
                         if m["nom"].lower()==nom.lower() and m["prenom"].lower()==prenom.lower()), None)
        if existant:
            existant["age"] = age
            existant["genre_prefs"] = list(self._genre_selectionnes)
            nb = sum(1 for e in EMPRUNTS_ACTIFS if e["cle_membre"]==cle)
            self._info(f"Bon retour, {prenom} ! 👋\n\n" + (
                f"Vous avez {nb} livre(s) encore emprunté(s).\nRetrouvez-les dans « Mes Emprunts »."
                if nb else "Votre compte a été retrouvé et mis à jour avec succès."))
            sauvegarder_donnees()
            self.inscription_reussie.emit(existant)
        else:
            m = {
                "nom": nom, "prenom": prenom, "age": age, "cle": cle,
                "date_inscription": datetime.now().strftime("%d/%m/%Y"),
                "heure_inscription": datetime.now().strftime("%H:%M"),
                "emprunts": [],
                "genre_prefs": list(self._genre_selectionnes),
            }
            TOUS_MEMBRES.append(m); sauvegarder_donnees()
            self.inscription_reussie.emit(m)

    def _err(self, msg):
        b = QMessageBox(self); b.setWindowTitle("Information manquante"); b.setText(msg)
        b.setIcon(QMessageBox.Icon.Warning); b.setStyleSheet(msg_style()); b.exec()

    def _info(self, msg):
        b = QMessageBox(self); b.setWindowTitle("Bon retour !"); b.setText(msg)
        b.setIcon(QMessageBox.Icon.Information); b.setStyleSheet(msg_style()); b.exec()

    def reset(self):
        self.i_nom.clear(); self.i_prenom.clear(); self.i_age.clear()
        self.lbl_cat.setText(""); self.lbl_genre_err.setText("")
        self._genre_selectionnes.clear()
        for code, btn in self._genre_btns.items():
            btn.setChecked(False)
            self._style_genre_btn(btn, False)
        # ── Nouveau proverbe aléatoire à chaque retour à l'accueil ──
        self.cit_lbl.setText(proverbe_aleatoire())

# ══════════════════════════════════════════════════════════════════
#  PAGE LECTURE
# ══════════════════════════════════════════════════════════════════
class PageLecture(QWidget):
    retour = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        self.setStyleSheet(f"background:{C('fond_primaire')};")
        root = QVBoxLayout(self); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        bar = QWidget(); bar.setFixedHeight(60)
        bar.setStyleSheet(f"background:{C('fond_secondaire')};border-bottom:1px solid {C('bordure')};")
        bl = QHBoxLayout(bar); bl.setContentsMargins(28,0,28,0)
        bb = QPushButton("← Retour")
        bb.setFixedHeight(36); bb.setFont(QFont("Segoe UI",10,QFont.Weight.Bold))
        bb.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        bb.setStyleSheet(f"""QPushButton{{background:transparent;color:{C('accent')};border:1.5px solid {C('accent')};border-radius:8px;padding:0 16px;}}
                              QPushButton:hover{{background:{C('accent')};color:#0D0A00;}}""")
        bb.clicked.connect(self.retour.emit); bl.addWidget(bb); bl.addStretch()
        self.lbl_barre = QLabel(""); self.lbl_barre.setFont(QFont("Segoe UI",11,QFont.Weight.Bold))
        self.lbl_barre.setStyleSheet(f"color:{C('texte_s')};"); bl.addWidget(self.lbl_barre)
        root.addWidget(bar)

        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(scroll_css())
        c = QWidget(); c.setStyleSheet(f"background:{C('fond_primaire')};")
        cl = QVBoxLayout(c); cl.setContentsMargins(80,50,80,60); cl.setSpacing(28)

        eh = QHBoxLayout(); eh.setSpacing(24)
        self.em = QLabel(""); self.em.setFont(QFont("Segoe UI",52)); self.em.setFixedSize(88,88)
        self.em.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.em.setStyleSheet(f"background:{C('fond_carte')};border-radius:18px;")
        eh.addWidget(self.em, alignment=Qt.AlignmentFlag.AlignTop)
        inf = QVBoxLayout(); inf.setSpacing(6)
        self.lt = QLabel(""); self.lt.setFont(QFont("Segoe UI",26,QFont.Weight.Bold)); self.lt.setStyleSheet(f"color:{C('texte_p')};"); self.lt.setWordWrap(True)
        self.la = QLabel(""); self.la.setFont(QFont("Segoe UI",13)); self.la.setStyleSheet(f"color:{C('accent')};")
        self.lm = QLabel(""); self.lm.setFont(QFont("Segoe UI",10)); self.lm.setStyleSheet(f"color:{C('texte_s')};")
        self.ln = QLabel(""); self.ln.setFont(QFont("Segoe UI",11,QFont.Weight.Bold)); self.ln.setStyleSheet(f"color:{C('accent')};")
        self.lc = QLabel(""); self.lc.setFont(QFont("Segoe UI",10)); self.lc.setStyleSheet(f"color:{C('vert')};")
        for w in (self.lt, self.la, self.lm, self.ln, self.lc): inf.addWidget(w)
        eh.addLayout(inf); eh.setStretch(1,1); cl.addLayout(eh)

        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine); sep.setStyleSheet(f"color:{C('bordure')};"); cl.addWidget(sep)
        lr = QLabel("📄 Résumé complet"); lr.setFont(QFont("Segoe UI",13,QFont.Weight.Bold))
        lr.setStyleSheet(f"color:{C('texte_s')};letter-spacing:1px;"); cl.addWidget(lr)
        self.txt = QTextEdit(); self.txt.setReadOnly(True); self.txt.setFont(QFont("Segoe UI",12))
        self.txt.setMinimumHeight(140); self.txt.setMaximumHeight(200)
        self.txt.setStyleSheet(f"QTextEdit{{background:{C('fond_carte')};color:{C('texte_p')};border:1px solid {C('bordure')};border-radius:12px;padding:16px;}}")
        cl.addWidget(self.txt)
        self.lp = QLabel(""); self.lp.setFont(QFont("Segoe UI",11)); self.lp.setWordWrap(True)
        self.lp.setStyleSheet(f"color:{C('texte_p')};background:rgba(212,175,55,0.10);border:1px solid rgba(212,175,55,0.25);border-radius:12px;padding:16px 20px;")
        cl.addWidget(self.lp); cl.addStretch()
        scroll.setWidget(c); root.addWidget(scroll,1)

    def charger(self, livre, membre):
        self.lbl_barre.setText(f"Lecture : {livre['titre']}")
        self.em.setText(livre["emoji"]); self.lt.setText(livre["titre"])
        self.la.setText(f"✍️ {livre['auteur']}")
        self.lm.setText(f"Genre : {livre['genre']}  •  {livre['annee']}  •  {livre['pages']} pages")
        nd = nb_dispo(livre)
        self.ln.setText(f"★ {livre['note']}/5    |    {nd}/{livre['exemplaires']} exemplaire(s) disponible(s)")
        # Community rating
        info_n = note_moyenne(livre["titre"])
        self.lc.setText(f"⭐ Note communauté : {info_n[0]:.1f}/10 ({info_n[1]} avis)" if info_n else "⭐ Aucun avis pour l'instant")
        self.txt.setPlainText(livre["resume"])
        self.lp.setText(f"✨ {membre['prenom']}, ce livre est recommandé pour votre tranche d'âge ({membre['age']} ans). Bonne lecture !")

# ══════════════════════════════════════════════════════════════════
#  PAGE MEMBRES
# ══════════════════════════════════════════════════════════════════
class PageMembres(QWidget):
    membre_supprime   = Signal(dict)
    voir_bibliotheque = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        root = QVBoxLayout(self); root.setContentsMargins(32,30,32,30); root.setSpacing(20)

        tl = QHBoxLayout()
        ti = QLabel("👥 Membres Inscrits"); ti.setFont(QFont("Segoe UI",20,QFont.Weight.Bold)); ti.setStyleSheet(f"color:{C('texte_p')};")
        tl.addWidget(ti); tl.addStretch()
        self.lbl_tot = QLabel(""); self.lbl_tot.setFont(QFont("Segoe UI",10))
        self.lbl_tot.setStyleSheet(f"color:{C('texte_s')};background:{C('fond_carte')};border:1px solid {C('bordure')};border-radius:8px;padding:4px 12px;")
        tl.addWidget(self.lbl_tot); root.addLayout(tl)

        sf = QFrame(); sf.setStyleSheet(f"background:{C('fond_carte')};border:1px solid {C('bordure')};border-radius:12px;")
        sl = QHBoxLayout(sf); sl.setContentsMargins(24,16,24,16); sl.setSpacing(40)
        def stat(lbl, attr):
            vl = QVBoxLayout(); vl.setSpacing(2)
            v = QLabel("0"); v.setFont(QFont("Segoe UI",22,QFont.Weight.Bold)); v.setStyleSheet(f"color:{C('accent')};")
            l = QLabel(lbl); l.setFont(QFont("Segoe UI",9)); l.setStyleSheet(f"color:{C('texte_s')};")
            vl.addWidget(v); vl.addWidget(l); setattr(self, attr, v); return vl
        for lbl, attr in [("Membres","st_tot"),("Jeunesse","st_j"),("Adultes","st_a"),("Séniors","st_s"),("Livres en cours","st_emp")]:
            sl.addLayout(stat(lbl, attr))
        sl.addStretch(); root.addWidget(sf)

        hdr = QFrame(); hdr.setStyleSheet(f"background:{C('accent')};border-radius:8px;")
        hl = QHBoxLayout(hdr); hl.setContentsMargins(16,10,16,10)
        cols = [("#",40),("Prénom",120),("Nom",120),("Âge",55),("Catégorie",110),("Inscrit le",110),("Heure",75),("Genres préférés",180),("Emprunts",120),("Action",220)]
        for txt, w in cols:
            lb = QLabel(txt); lb.setFont(QFont("Segoe UI",10,QFont.Weight.Bold))
            lb.setStyleSheet("color:#0D0A00;"); lb.setFixedWidth(w); hl.addWidget(lb)
        hl.addStretch(); root.addWidget(hdr)

        self.scroll = QScrollArea(); self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setStyleSheet(scroll_css()); root.addWidget(self.scroll, 1)

    def rafraichir(self):
        total = len(TOUS_MEMBRES)
        j = sum(1 for m in TOUS_MEMBRES if m["age"] < 18)
        a = sum(1 for m in TOUS_MEMBRES if 18 <= m["age"] <= 42)
        s = sum(1 for m in TOUS_MEMBRES if m["age"] > 42)
        self.st_tot.setText(str(total)); self.st_j.setText(str(j))
        self.st_a.setText(str(a)); self.st_s.setText(str(s))
        self.st_emp.setText(str(len(EMPRUNTS_ACTIFS)))
        self.lbl_tot.setText(f"{total} membre(s) au total")

        c = QWidget(); c.setStyleSheet(f"background:{C('fond_primaire')};")
        cl = QVBoxLayout(c); cl.setContentsMargins(0,4,0,4); cl.setSpacing(2)

        if not TOUS_MEMBRES:
            vide = QLabel("Aucun membre inscrit pour l'instant.")
            vide.setFont(QFont("Segoe UI",12)); vide.setStyleSheet(f"color:{C('texte_s')};")
            vide.setAlignment(Qt.AlignmentFlag.AlignCenter); cl.addWidget(vide)
        else:
            for i, m in enumerate(TOUS_MEMBRES):
                age = m["age"]
                if   age < 18:  cat, cc = "Jeunesse", C('vert')
                elif age <= 42: cat, cc = "Adultes",  C('bleu')
                else:           cat, cc = "Séniors",  C('accent')
                cle_m = m.get("cle", f"{m['nom'].lower()}_{m['prenom'].lower()}")
                nb_ea = sum(1 for e in EMPRUNTS_ACTIFS if e["cle_membre"]==cle_m)

                fond = C('fond_tableau') if i%2==0 else C('fond_tableau_alt')
                ligne = QFrame(); ligne.setStyleSheet(f"QFrame{{background:{fond};border-radius:8px;}}")
                ll = QHBoxLayout(ligne); ll.setContentsMargins(16,10,16,10); ll.setSpacing(0)

                def cel(txt, w, color=None, bold=False):
                    lb = QLabel(txt)
                    lb.setFont(QFont("Segoe UI",10,QFont.Weight.Bold if bold else QFont.Weight.Normal))
                    lb.setStyleSheet(f"color:{color or C('texte_p')};"); lb.setFixedWidth(w); return lb

                ll.addWidget(cel(str(i+1),40,C('texte_m')))
                ll.addWidget(cel(m["prenom"],120,bold=True))
                ll.addWidget(cel(m["nom"].upper(),120))
                ll.addWidget(cel(f"{age} ans",55,C('texte_s')))
                ll.addWidget(cel(cat,110,cc,True))
                ll.addWidget(cel(m.get("date_inscription","—"),110,C('texte_s')))
                ll.addWidget(cel(m.get("heure_inscription","—"),75,C('texte_m')))

                # Genres préférés (compact)
                genres_m = m.get("genre_prefs", [])
                emojis_g = ""
                for (eg, lg, cg) in TOUS_GENRES:
                    if cg in genres_m: emojis_g += eg + " "
                genre_lbl = QLabel(emojis_g.strip() or "—")
                genre_lbl.setFont(QFont("Segoe UI", 10)); genre_lbl.setFixedWidth(180)
                genre_lbl.setStyleSheet(f"color:{C('texte_p')};")
                ll.addWidget(genre_lbl)

                # Badge emprunts
                if nb_ea > 0:
                    bdg = QLabel(f"📖 {nb_ea} en cours")
                    bdg.setFont(QFont("Segoe UI",9,QFont.Weight.Bold))
                    bdg.setStyleSheet(f"color:{C('accent')};background:rgba(212,175,55,0.15);border:1px solid rgba(212,175,55,0.3);border-radius:6px;padding:2px 8px;")
                else:
                    bdg = QLabel("— aucun"); bdg.setFont(QFont("Segoe UI",9)); bdg.setStyleSheet(f"color:{C('texte_m')};")
                bdg.setFixedWidth(120); ll.addWidget(bdg)

                btn_sup = QPushButton("🗑 Supprimer")
                btn_sup.setFixedSize(100, 30); btn_sup.setFont(QFont("Segoe UI",8,QFont.Weight.Bold))
                btn_sup.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
                btn_sup.setStyleSheet(f"""
                    QPushButton{{background:transparent;color:{C('rouge')};border:1px solid {C('rouge')};border-radius:7px;padding:0 6px;}}
                    QPushButton:hover{{background:{C('rouge')};color:white;}}
                    QPushButton:disabled{{background:{C('texte_m')};color:{C('fond_secondaire')};border-color:{C('texte_m')};}}
                """)
                if nb_ea > 0:
                    btn_sup.setEnabled(False); btn_sup.setToolTip("Rendre le livre avant de supprimer")
                else:
                    btn_sup.clicked.connect(lambda _, mem=m: self._supprimer(mem))
                ll.addWidget(btn_sup)

                btn_voir = QPushButton("📚 Voir biblio")
                btn_voir.setFixedSize(110, 30); btn_voir.setFont(QFont("Segoe UI",8,QFont.Weight.Bold))
                btn_voir.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
                btn_voir.setStyleSheet(f"""
                    QPushButton{{background:transparent;color:{C('bleu')};border:1px solid {C('bleu')};border-radius:7px;padding:0 6px;}}
                    QPushButton:hover{{background:{C('bleu')};color:white;}}
                """)
                btn_voir.clicked.connect(lambda _, mem=m: self.voir_bibliotheque.emit(mem))
                ll.addWidget(btn_voir)

                ll.addStretch(); cl.addWidget(ligne)

                if nb_ea > 0:
                    for e in [x for x in EMPRUNTS_ACTIFS if x["cle_membre"]==cle_m]:
                        d2 = QFrame()
                        d2.setStyleSheet(f"QFrame{{background:rgba(212,175,55,0.05);border-left:3px solid {C('accent')};border-radius:0;margin-left:60px;}}")
                        dl2 = QHBoxLayout(d2); dl2.setContentsMargins(14,5,14,5)
                        bk = QLabel(f"  {e['livre']['emoji']}  {e['livre']['titre']}")
                        bk.setFont(QFont("Segoe UI",9,QFont.Weight.Bold)); bk.setStyleSheet(f"color:{C('texte_s')};")
                        dt = QLabel(f"— {e['date']}"); dt.setFont(QFont("Segoe UI",8)); dt.setStyleSheet(f"color:{C('texte_m')};")
                        dl2.addWidget(bk); dl2.addWidget(dt); dl2.addStretch(); cl.addWidget(d2)

        cl.addStretch(); self.scroll.setWidget(c)

    def _supprimer(self, m):
        b = QMessageBox(self); b.setWindowTitle("Confirmer la suppression")
        b.setText(f"Voulez-vous vraiment supprimer :\n\n  {m['prenom']} {m['nom'].upper()}  ({m['age']} ans) ?\n\nCette action est irréversible.")
        b.setIcon(QMessageBox.Icon.Question)
        b.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        b.setDefaultButton(QMessageBox.StandardButton.No)
        b.button(QMessageBox.StandardButton.Yes).setText("Supprimer")
        b.button(QMessageBox.StandardButton.No).setText("Annuler")
        b.setStyleSheet(f"""
            QMessageBox{{background:{C('fond_carte')};}}
            QLabel{{color:{C('texte_p')};font-size:12px;}}
            QPushButton{{background:{C('fond_secondaire')};color:{C('texte_p')};border:1px solid {C('bordure')};border-radius:8px;padding:8px 18px;font-weight:bold;min-width:90px;}}
            QPushButton[text="Supprimer"]{{background:{C('rouge')};color:white;border-color:{C('rouge')};}}
        """)
        if b.exec() == QMessageBox.StandardButton.Yes:
            TOUS_MEMBRES.remove(m); sauvegarder_donnees()
            self.membre_supprime.emit(m); self.rafraichir()

# ══════════════════════════════════════════════════════════════════
#  PAGE BIBLIOTHÈQUE
# ══════════════════════════════════════════════════════════════════
class PageBibliotheque(QWidget):
    deconnexion      = Signal()
    change_theme     = Signal(str)
    voir_bibliotheque = Signal(dict)

    I_REC = 0; I_CAT = 1; I_EMP = 2; I_MEM = 3; I_LIRE = 4; I_COUV = 5

    def __init__(self, membre, parent=None):
        super().__init__(parent)
        self.membre = membre
        self.onglet_prev = self.I_REC
        cle = f"{membre['nom'].lower()}_{membre['prenom'].lower()}"
        self.emprunts = [{"livre": e["livre"], "date": e["date"]}
                         for e in EMPRUNTS_ACTIFS if e["cle_membre"]==cle]
        self._build()

    def _build(self):
        root = QVBoxLayout(self); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # ── NAVBAR ──────────────────────────────────────────────
        nb = QWidget(); nb.setFixedHeight(68)
        nb.setStyleSheet(f"background:{C('fond_navbar')};border-bottom:1px solid {C('bordure')};")
        nl = QHBoxLayout(nb); nl.setContentsMargins(24,0,24,0); nl.setSpacing(10)

        ll = QLabel("📚  La Bibliothèque")
        ll.setFont(QFont("Segoe UI",15,QFont.Weight.Bold)); ll.setStyleSheet(f"color:{C('accent')};")
        nl.addWidget(ll); nl.addStretch()

        self.btns = {}
        for idx, lbl in [(self.I_REC,"⭐ Accueil"),(self.I_CAT,"📖 Catalogue"),
                         (self.I_EMP,"🏛️ Mes Emprunts"),(self.I_MEM,"👥 Membres")]:
            b = QPushButton(lbl); b.setFixedHeight(38)
            b.setFont(QFont("Segoe UI",10,QFont.Weight.Bold))
            b.setCursor(QCursor(Qt.CursorShape.PointingHandCursor)); b.setCheckable(True)
            b.clicked.connect(lambda _, i=idx: self._nav(i))
            self.btns[idx] = b; nl.addWidget(b)
        self.btns[self.I_REC].setChecked(True); self._style_onglets()
        nl.addSpacing(8)

        age = self.membre["age"]
        ce  = "🌱" if age<18 else ("📗" if age<=42 else "📘")
        cl2 = C('vert') if age<18 else (C('bleu') if age<=42 else C('accent'))

        pf = QFrame()
        pf.setStyleSheet("background:rgba(212,175,55,0.08);border:1px solid rgba(212,175,55,0.2);border-radius:10px;")
        pl = QHBoxLayout(pf); pl.setContentsMargins(10,6,10,6); pl.setSpacing(8)
        av = QLabel(ce); av.setFont(QFont("Segoe UI",18)); pl.addWidget(av)
        pil = QVBoxLayout(); pil.setSpacing(0)
        nm = QLabel(f"{self.membre['prenom']} {self.membre['nom']}")
        nm.setFont(QFont("Segoe UI",9,QFont.Weight.Bold)); nm.setStyleSheet(f"color:{C('texte_p')};")
        ac = QLabel(f"{age} ans • {label_cat(age)}")
        ac.setFont(QFont("Segoe UI",8)); ac.setStyleSheet(f"color:{cl2};")
        pil.addWidget(nm); pil.addWidget(ac); pl.addLayout(pil); nl.addWidget(pf)

        self.btn_th = QPushButton("☀️ Clair" if THEME[0]=="sombre" else "🌙 Sombre")
        self.btn_th.setFixedHeight(36); self.btn_th.setFont(QFont("Segoe UI",9,QFont.Weight.Bold))
        self.btn_th.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_th.setStyleSheet(f"QPushButton{{background:transparent;color:{C('texte_s')};border:1px solid {C('bordure')};border-radius:8px;padding:0 12px;}}QPushButton:hover{{background:{C('fond_carte')};color:{C('texte_p')};}}")
        self.btn_th.clicked.connect(self._toggle_theme); nl.addWidget(self.btn_th)

        bq = QPushButton("Quitter"); bq.setFixedHeight(36); bq.setFont(QFont("Segoe UI",9,QFont.Weight.Bold))
        bq.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        bq.setStyleSheet(f"QPushButton{{background:transparent;color:{C('rouge')};border:1px solid {C('rouge')};border-radius:8px;padding:0 14px;}}QPushButton:hover{{background:{C('rouge')};color:white;}}")
        bq.clicked.connect(self.deconnexion.emit); nl.addWidget(bq)
        root.addWidget(nb)

        # ── STACK ────────────────────────────────────────────────
        self.stack = QStackedWidget()
        self.stack.setStyleSheet(f"background:{C('fond_primaire')};")
        root.addWidget(self.stack, 1)

        self.p_rec  = self._pg_rec()
        self.p_cat  = self._pg_cat()
        self.p_emp  = self._pg_emp_container()
        self.p_mem  = PageMembres()
        self.p_mem.membre_supprime.connect(lambda _: None)
        self.p_mem.voir_bibliotheque.connect(self.voir_bibliotheque.emit)
        self.p_lire = PageLecture()
        self.p_lire.retour.connect(self._retour_lecture)
        self.p_couv = PageCouverture()
        self.p_couv.retour.connect(self._retour_couverture)
        self.p_couv.vers_lecture.connect(lambda l: self._lire(l))
        self.p_couv.vers_emprunt.connect(lambda l: self._emprunter(l))

        for p in (self.p_rec, self.p_cat, self.p_emp, self.p_mem, self.p_lire, self.p_couv):
            self.stack.addWidget(p)

    # ── NAVIGATION ──────────────────────────────────────────────
    def _style_onglets(self):
        for idx, b in self.btns.items():
            if b.isChecked():
                b.setStyleSheet(f"QPushButton{{background:rgba(212,175,55,0.15);color:{C('accent')};border:1px solid rgba(212,175,55,0.4);border-radius:8px;padding:0 14px;}}")
            else:
                b.setStyleSheet(f"QPushButton{{background:transparent;color:{C('texte_s')};border:none;border-radius:8px;padding:0 14px;}}QPushButton:hover{{background:rgba(255,255,255,0.05);color:{C('texte_p')};}}")

    def _nav(self, idx):
        for b in self.btns.values(): b.setChecked(False)
        self.btns[idx].setChecked(True); self._style_onglets()
        if idx == self.I_MEM: self.p_mem.rafraichir()
        if idx == self.I_EMP: self._rafraichir_emp()
        self.onglet_prev = idx; self.stack.setCurrentIndex(idx)

    def _toggle_theme(self):
        self.change_theme.emit("clair" if THEME[0]=="sombre" else "sombre")

    # ── PAGE RECOMMANDATIONS (personnalisée par genres) ──────────
    def _pg_rec(self):
        age = self.membre["age"]
        cat = cat_membre(age)
        prefs = set(self.membre.get("genre_prefs", []))

        if   cat=="jeunesse": livres, badge, coul = LIVRES_JEUNESSE, "Sélection Jeunesse", C('vert')
        elif cat=="adulte":   livres, badge, coul = LIVRES_ADULTES,  "Sélection Adultes",  C('bleu')
        else:                 livres, badge, coul = LIVRES_SENIORS,  "Sélection Séniors",  C('accent')

        # Partition: preferred vs rest
        preferes = [l for l in livres if l.get("genre_tag","") in prefs] if prefs else []
        autres   = [l for l in livres if l not in preferes]

        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(scroll_css())
        c = QWidget(); c.setStyleSheet(f"background:{C('fond_primaire')};")
        cl = QVBoxLayout(c); cl.setContentsMargins(32,28,32,32); cl.setSpacing(24)

        # Hero card
        hero = QFrame(); hero.setStyleSheet(f"background:{C('fond_hero')};border:1px solid {C('bordure')};border-radius:16px;")
        hl = QVBoxLayout(hero); hl.setContentsMargins(32,24,32,24); hl.setSpacing(10)
        bdg = QLabel(f"⭐ {badge}"); bdg.setFont(QFont("Segoe UI",9,QFont.Weight.Bold))
        bdg.setStyleSheet(f"color:{coul};background:rgba(0,0,0,0.25);border:1px solid {coul};border-radius:8px;padding:3px 12px;")
        bdg.setMaximumWidth(230); hl.addWidget(bdg)

        greet = f"Bonjour {self.membre['prenom']} ! Voici votre bibliothèque personnalisée."
        ht = QLabel(greet); ht.setFont(QFont("Segoe UI",22,QFont.Weight.Bold))
        ht.setStyleSheet(f"color:{C('texte_p')};"); ht.setWordWrap(True); hl.addWidget(ht)

        if prefs:
            genre_labels = [lg for (eg, lg, cg) in TOUS_GENRES if cg in prefs]
            prefs_txt = ", ".join(genre_labels)
            desc = f"Genres préférés : {prefs_txt}.\n{len(preferes)} livre(s) correspondent à vos goûts • {len(autres)} autre(s) disponible(s) dans votre catégorie.\nCliquez sur une couverture pour la découvrir en détail !"
        else:
            desc = f"À {age} ans, {len(livres)} œuvres sont disponibles pour vous.\nCliquez sur 🎨 Couverture pour chaque livre pour une expérience immersive !"
        hd = QLabel(desc); hd.setFont(QFont("Segoe UI",11)); hd.setStyleSheet(f"color:{C('texte_s')};"); hd.setWordWrap(True)
        hl.addWidget(hd); cl.addWidget(hero)

        def section(titre_s, color_s, liste):
            if not liste: return
            tl2 = QHBoxLayout()
            ts = QLabel(titre_s); ts.setFont(QFont("Segoe UI",16,QFont.Weight.Bold)); ts.setStyleSheet(f"color:{color_s};")
            tl2.addWidget(ts); tl2.addStretch()
            cnt = QLabel(f"{len(liste)} ouvrages"); cnt.setFont(QFont("Segoe UI",9))
            cnt.setStyleSheet(f"color:{C('texte_s')};background:{C('fond_carte')};border:1px solid {C('bordure')};border-radius:8px;padding:4px 10px;")
            tl2.addWidget(cnt); cl.addLayout(tl2)
            g = QWidget(); g.setStyleSheet(f"background:{C('fond_primaire')};")
            glo = QGridLayout(g); glo.setSpacing(18)
            for i, lv in enumerate(liste):
                glo.addWidget(CarteLivre(lv, self._couverture, self._lire, self._emprunter), i//3, i%3)
            cl.addWidget(g); cl.addSpacing(6)

        if preferes:
            prefs_labels = [lg for (eg, lg, cg) in TOUS_GENRES if cg in prefs]
            section(f"💫 Vos genres préférés : {', '.join(prefs_labels[:3])}", C('accent'), preferes)
            if autres:
                section(f"📚 Autres livres de votre catégorie", coul, autres)
        else:
            section(f"📚 {badge} — {len(livres)} œuvres disponibles", coul, livres)

        cl.addStretch(); scroll.setWidget(c); return scroll

    # ── PAGE CATALOGUE ───────────────────────────────────────────
    def _pg_cat(self):
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(scroll_css())
        c = QWidget(); c.setStyleSheet(f"background:{C('fond_primaire')};")
        cl = QVBoxLayout(c); cl.setContentsMargins(32,28,32,32); cl.setSpacing(24)

        hl = QHBoxLayout()
        t = QLabel("📖 Catalogue Complet"); t.setFont(QFont("Segoe UI",20,QFont.Weight.Bold)); t.setStyleSheet(f"color:{C('texte_p')};")
        hl.addWidget(t); hl.addStretch()
        tot = len(LIVRES_JEUNESSE)+len(LIVRES_ADULTES)+len(LIVRES_SENIORS)
        nb = QLabel(f"{tot} livres au total"); nb.setFont(QFont("Segoe UI",9))
        nb.setStyleSheet(f"color:{C('texte_s')};background:{C('fond_carte')};border:1px solid {C('bordure')};border-radius:8px;padding:4px 10px;")
        hl.addWidget(nb); cl.addLayout(hl)

        def section(titre, col, livres):
            hdr = QFrame(); hdr.setStyleSheet(f"background:transparent;border-left:4px solid {col};border-radius:0;")
            hh = QHBoxLayout(hdr); hh.setContentsMargins(14,8,14,8)
            tl2 = QLabel(titre); tl2.setFont(QFont("Segoe UI",13,QFont.Weight.Bold)); tl2.setStyleSheet(f"color:{col};")
            hh.addWidget(tl2); hh.addStretch()
            nb2 = QLabel(f"{len(livres)} livres"); nb2.setFont(QFont("Segoe UI",9)); nb2.setStyleSheet(f"color:{C('texte_m')};")
            hh.addWidget(nb2); cl.addWidget(hdr)
            g = QWidget(); g.setStyleSheet(f"background:{C('fond_primaire')};")
            gl = QGridLayout(g); gl.setSpacing(16)
            for i, lv in enumerate(livres):
                gl.addWidget(CarteLivre(lv, self._couverture, self._lire, self._emprunter), i//3, i%3)
            cl.addWidget(g); cl.addSpacing(10)

        section("🌱 Sélection Jeunesse — Moins de 18 ans", C('vert'),   LIVRES_JEUNESSE)
        section("📗 Sélection Adultes — 18 à 42 ans",      C('bleu'),   LIVRES_ADULTES)
        section("📘 Sélection Séniors — 42 ans et plus",   C('accent'), LIVRES_SENIORS)
        cl.addStretch(); scroll.setWidget(c); return scroll

    # ── PAGE EMPRUNTS ────────────────────────────────────────────
    def _pg_emp_container(self):
        self.scroll_emp = QScrollArea(); self.scroll_emp.setWidgetResizable(True)
        self.scroll_emp.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_emp.setStyleSheet(scroll_css())
        self._rafraichir_emp(); return self.scroll_emp

    def _rafraichir_emp(self):
        c = QWidget(); c.setStyleSheet(f"background:{C('fond_primaire')};")
        cl = QVBoxLayout(c); cl.setContentsMargins(32,28,32,32); cl.setSpacing(16)

        hl = QHBoxLayout()
        t = QLabel("🏛️ Mes Emprunts"); t.setFont(QFont("Segoe UI",20,QFont.Weight.Bold)); t.setStyleSheet(f"color:{C('texte_p')};")
        hl.addWidget(t); hl.addStretch()
        nb = QLabel(f"{len(self.emprunts)} livre(s) emprunté(s)"); nb.setFont(QFont("Segoe UI",9))
        nb.setStyleSheet(f"color:{C('texte_s')};background:{C('fond_carte')};border:1px solid {C('bordure')};border-radius:8px;padding:4px 10px;")
        hl.addWidget(nb); cl.addLayout(hl)

        if not self.emprunts:
            vf = QFrame(); vf.setStyleSheet(f"background:{C('fond_vide')};border:1px dashed {C('bordure')};border-radius:16px;")
            vfl = QVBoxLayout(vf); vfl.setContentsMargins(40,60,40,60); vfl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ic = QLabel("📭"); ic.setFont(QFont("Segoe UI",48)); ic.setAlignment(Qt.AlignmentFlag.AlignCenter); ic.setStyleSheet(f"color:{C('texte_m')};")
            msg = QLabel("Vous n'avez emprunté aucun livre pour l'instant.")
            msg.setFont(QFont("Segoe UI",13)); msg.setStyleSheet(f"color:{C('texte_s')};"); msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
            sm = QLabel("Rendez-vous dans Accueil ou Catalogue pour choisir votre livre.")
            sm.setFont(QFont("Segoe UI",10)); sm.setStyleSheet(f"color:{C('texte_m')};"); sm.setAlignment(Qt.AlignmentFlag.AlignCenter)
            vfl.addWidget(ic); vfl.addSpacing(12); vfl.addWidget(msg); vfl.addSpacing(6); vfl.addWidget(sm)
            vfl.addSpacing(20)
            bcat = BoutonOr("Parcourir le catalogue"); bcat.setMaximumWidth(240)
            bcat.clicked.connect(lambda: self._nav(self.I_CAT))
            vfl.addWidget(bcat, alignment=Qt.AlignmentFlag.AlignCenter)
            cl.addWidget(vf)
        else:
            for ie in self.emprunts:
                lv = ie["livre"]; dt = ie["date"]
                card = QFrame(); card.setStyleSheet(f"background:{C('fond_carte')};border:1px solid {C('bordure')};border-radius:14px;")
                ll = QHBoxLayout(card); ll.setContentsMargins(20,16,20,16); ll.setSpacing(16)
                em = QLabel(lv["emoji"]); em.setFont(QFont("Segoe UI",32)); em.setFixedSize(52,52)
                em.setAlignment(Qt.AlignmentFlag.AlignCenter); em.setStyleSheet(f"background:{C('fond_secondaire')};border-radius:10px;")
                ll.addWidget(em)
                il = QVBoxLayout(); il.setSpacing(3)
                tl2 = QLabel(lv["titre"]); tl2.setFont(QFont("Segoe UI",13,QFont.Weight.Bold)); tl2.setStyleSheet(f"color:{C('texte_p')};")
                al = QLabel(f"par {lv['auteur']}"); al.setFont(QFont("Segoe UI",10)); al.setStyleSheet(f"color:{C('accent')};")
                dl = QLabel(f"📅 Emprunté le {dt}"); dl.setFont(QFont("Segoe UI",9)); dl.setStyleSheet(f"color:{C('texte_m')};")
                # Rating info
                cle_m = f"{self.membre['nom'].lower()}_{self.membre['prenom'].lower()}"
                cle_n = f"{cle_m}|{lv['titre']}"
                if cle_n in NOTES_MEMBRES:
                    note_l = QLabel(f"⭐ Votre note : {NOTES_MEMBRES[cle_n]}/10"); note_l.setFont(QFont("Segoe UI",9)); note_l.setStyleSheet(f"color:{C('accent')};")
                    for w in (tl2, al, dl, note_l): il.addWidget(w)
                else:
                    for w in (tl2, al, dl): il.addWidget(w)
                ll.addLayout(il); ll.addStretch()
                br = BoutonSec("↩ Rendre"); br.setFixedHeight(36)
                br.clicked.connect(lambda _, i=ie: self._rendre(i))
                ll.addWidget(br); cl.addWidget(card)

        cl.addStretch(); self.scroll_emp.setWidget(c)

    # ── ACTIONS ─────────────────────────────────────────────────
    def _couverture(self, livre):
        """Ouvre la page de couverture visuelle du livre."""
        for idx, b in self.btns.items():
            if b.isChecked(): self.onglet_prev = idx; break
        for b in self.btns.values(): b.setChecked(False)
        self._style_onglets()
        self.p_couv.charger(livre, self.membre)
        self.stack.setCurrentIndex(self.I_COUV)

    def _retour_couverture(self):
        self.btns[self.onglet_prev].setChecked(True); self._style_onglets()
        self.stack.setCurrentIndex(self.onglet_prev)

    def _lire(self, livre):
        self.p_lire.charger(livre, self.membre)
        for idx, b in self.btns.items():
            if b.isChecked(): self.onglet_prev = idx; break
        for b in self.btns.values(): b.setChecked(False)
        self._style_onglets(); self.stack.setCurrentIndex(self.I_LIRE)

    def _retour_lecture(self):
        self.btns[self.onglet_prev].setChecked(True); self._style_onglets()
        self.stack.setCurrentIndex(self.onglet_prev)

    def _emprunter(self, livre):
        cat_m = cat_membre(self.membre["age"]); cat_l = livre["categorie"]
        if cat_m != cat_l:
            noms = {"jeunesse": "Jeunesse (< 18 ans)", "adulte": "Adultes (18–42 ans)", "senior": "Séniors (42+)"}
            return self._notif(f"⛔ Emprunt non autorisé\n\nCe livre appartient à la sélection « {noms[cat_l]} ».\nEn tant que membre « {noms[cat_m]} », vous ne pouvez emprunter que les livres de votre catégorie.", erreur=True)
        if self.emprunts:
            titre_en_cours = self.emprunts[0]["livre"]["titre"]
            return self._notif(f"📖 Vous avez déjà un livre en cours :\n\n« {titre_en_cours} »\n\nRendez ce livre dans « Mes Emprunts » avant d'en emprunter un autre.", erreur=True)
        if not est_dispo(livre):
            return self._notif("Tous les exemplaires sont actuellement empruntés.\nRevenez bientôt !", erreur=True)

        date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")
        ie = {"livre": livre, "date": date_str}
        self.emprunts.append(ie)
        self.membre["emprunts"].append(livre["titre"])
        livre["empruntes"] += 1
        cle = f"{self.membre['nom'].lower()}_{self.membre['prenom'].lower()}"
        EMPRUNTS_ACTIFS.append({"cle_membre": cle,
                                 "nom_affiche": f"{self.membre['prenom']} {self.membre['nom']}",
                                 "livre": livre, "date": date_str})
        sauvegarder_donnees()

        nd = nb_dispo(livre)
        b = QMessageBox(self); b.setWindowTitle("Emprunt confirmé ✓")
        b.setText(f"🎉 Félicitations {self.membre['prenom']} !\n\nVous avez emprunté :\n« {livre['titre']} »\nde {livre['auteur']}\n\nIl reste {nd}/{livre['exemplaires']} exemplaire(s) disponible(s).\nBonne lecture !")
        b.setIcon(QMessageBox.Icon.Information); b.setStyleSheet(msg_style()); b.exec()

        # Si on est sur la page couverture, retourner à l'onglet précédent
        if self.stack.currentIndex() == self.I_COUV:
            self._retour_couverture()

    def _rendre(self, ie):
        self.emprunts.remove(ie)
        if ie["livre"]["titre"] in self.membre["emprunts"]:
            self.membre["emprunts"].remove(ie["livre"]["titre"])
        ie["livre"]["empruntes"] -= 1
        cle = f"{self.membre['nom'].lower()}_{self.membre['prenom'].lower()}"
        for ea in EMPRUNTS_ACTIFS:
            if ea["cle_membre"]==cle and ea["livre"] is ie["livre"]:
                EMPRUNTS_ACTIFS.remove(ea); break
        sauvegarder_donnees()
        self._rafraichir_emp()
        self._notif(f"✓ « {ie['livre']['titre']} » rendu avec succès.\nVous pouvez maintenant emprunter un autre livre. Merci !")

        # Proposer de noter le livre
        cle_n = f"{cle}|{ie['livre']['titre']}"
        if cle_n not in NOTES_MEMBRES:
            dlg = DialogNotation(ie["livre"], self)
            if dlg.exec() == QDialog.DialogCode.Accepted and dlg.note_choisie:
                note = dlg.note_choisie
                NOTES_MEMBRES[cle_n] = note
                if ie["livre"]["titre"] not in NOTES_LIVRES:
                    NOTES_LIVRES[ie["livre"]["titre"]] = []
                NOTES_LIVRES[ie["livre"]["titre"]].append(note)
                sauvegarder_donnees()
                self._notif(f"⭐ Merci pour votre note : {note}/10 !\nVotre avis aide toute la communauté de la bibliothèque.")

    def _notif(self, msg, erreur=False):
        b = QMessageBox(self)
        b.setWindowTitle("Emprunt refusé" if erreur else "Information")
        b.setText(msg)
        b.setIcon(QMessageBox.Icon.Critical if erreur else QMessageBox.Icon.Information)
        b.setStyleSheet(msg_style()); b.exec()

# ══════════════════════════════════════════════════════════════════
#  FENÊTRE PRINCIPALE
# ══════════════════════════════════════════════════════════════════
class FenetrePrincipale(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("La Bibliothèque — Côte d'Ivoire  v5.0")
        self.setMinimumSize(1280, 780); self.resize(1440, 880)
        ecran = QApplication.primaryScreen().geometry()
        self.move((ecran.width()-1440)//2, (ecran.height()-880)//2)
        self._appliquer_style()
        self.stack = QStackedWidget(); self.setCentralWidget(self.stack)
        self.p_insc = PageInscription()
        self.p_insc.inscription_reussie.connect(self._ouvrir_bib)
        self.stack.addWidget(self.p_insc)

    def _appliquer_style(self):
        self.setStyleSheet(f"""
            QMainWindow,QWidget{{background:{C('fond_primaire')};color:{C('texte_p')};
                font-family:'Segoe UI','SF Pro Display',Arial;}}
            QScrollArea{{border:none;background:transparent;}}
            QScrollBar:vertical{{background:{C('fond_secondaire')};width:6px;border-radius:3px;}}
            QScrollBar::handle:vertical{{background:{C('accent')};border-radius:3px;min-height:30px;}}
            QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{{height:0;}}
        """)

    def _ouvrir_bib(self, membre):
        while self.stack.count() > 1:
            w = self.stack.widget(1); self.stack.removeWidget(w); w.deleteLater()
        pb = PageBibliotheque(membre)
        pb.deconnexion.connect(self._retour)
        pb.change_theme.connect(self._changer_theme)
        pb.voir_bibliotheque.connect(self._ouvrir_bib)
        self.stack.addWidget(pb); self.stack.setCurrentWidget(pb)

    def _retour(self):
        while self.stack.count() > 1:
            w = self.stack.widget(1); self.stack.removeWidget(w); w.deleteLater()
        self.p_insc.reset(); self.stack.setCurrentIndex(0)

    def _changer_theme(self, t):
        THEME[0] = t
        membre = None
        if self.stack.count() > 1:
            bib = self.stack.widget(1)
            if isinstance(bib, PageBibliotheque): membre = bib.membre
        self._appliquer_style()
        if membre: self._ouvrir_bib(membre)
        else:
            self.stack.removeWidget(self.p_insc); self.p_insc.deleteLater()
            self.p_insc = PageInscription()
            self.p_insc.inscription_reussie.connect(self._ouvrir_bib)
            self.stack.insertWidget(0, self.p_insc); self.stack.setCurrentIndex(0)

# ══════════════════════════════════════════════════════════════════
#  POINT D'ENTRÉE
# ══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    charger_donnees()
    app = QApplication(sys.argv)
    app.setApplicationName("La Bibliothèque")
    app.setApplicationVersion("5.0")
    fenetre = FenetrePrincipale()
    fenetre.show()
    sys.exit(app.exec())