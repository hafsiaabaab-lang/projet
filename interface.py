from docx import Document
import nltk
import re
import math
from collections import Counter
from nltk.corpus import stopwords
from nltk.stem import SnowballStemmer

# 1. INITIALISATION

print("=" * 75)
print(" ANALYSE TEXTUELLE : TF, IDF, TF-IDF ET RACINES DES MOTS")
print("=" * 75)

try:
    mots_vides = set(stopwords.words("french"))
except LookupError:
    print("Téléchargement des stopwords français...")
    nltk.download("stopwords", quiet=True)
    mots_vides = set(stopwords.words("french"))

stemmer = SnowballStemmer("french")

fichiers = [
    r"C:\Users\Lenovo\Desktop\paragraphe.docx",
    r"C:\Users\Lenovo\Desktop\paragraphe2.docx",
    r"C:\Users\Lenovo\Desktop\paragraphe3.docx",
    r"C:\Users\Lenovo\Desktop\paragraphe4.docx",
    r"C:\Users\Lenovo\Desktop\paragraphe5.docx",
    r"C:\Users\Lenovo\Desktop\paragraphe6.docx"
]

documents_bruts = []
documents_nettoyes = []
documents_sans_vides = []
documents_radicalises = []
documents_originaux_filtres = []

# 2. LECTURE ET PRETRAITEMENT DES DOCUMENTS

for i, fichier in enumerate(fichiers, start=1):

    print(f"\nLecture du fichier {i} : {fichier}")

    try:
        document = Document(fichier)
    except Exception as erreur:
        print("Erreur lors de la lecture du fichier :", erreur)
        print("Vérifie le nom et le chemin du fichier Word.")
        raise

    texte = " ".join(
        p.text for p in document.paragraphs
    )

    if not texte.strip():
        raise ValueError(
            f"Le paragraphe {i} est vide ou le texte est absent."
        )

    documents_bruts.append(texte)

    # Minuscules et apostrophes
    texte_nettoye = texte.lower()
    texte_nettoye = texte_nettoye.replace("’", " ")
    texte_nettoye = texte_nettoye.replace("'", " ")

    # Suppression de la ponctuation
    texte_nettoye = re.sub(
        r"[^\w\s]", " ", texte_nettoye
    )

    documents_nettoyes.append(texte_nettoye)

    # Découpage en mots
    mots = texte_nettoye.split()

    # Suppression des mots vides
    mots_filtres = [
        mot for mot in mots
        if mot not in mots_vides
    ]

    documents_sans_vides.append(mots_filtres)
    documents_originaux_filtres.append(mots_filtres)

    # Radicalisation des mots
    mots_radicalises = [
        stemmer.stem(mot) for mot in mots_filtres
    ]

    documents_radicalises.append(mots_radicalises)


# 3. AFFICHAGE DU TEXTE BRUT ET DU PRETRAITEMENT

print("\n\n" + "=" * 75)
print("1. TEXTE BRUT DE CHAQUE PARAGRAPHE")
print("=" * 75)

for i, texte in enumerate(documents_bruts, start=1):
    print(f"\n--- Paragraphe {i} : Texte brut ---")
    print(texte)


print("\n\n" + "=" * 75)
print("2. TEXTE NETTOYE")
print("=" * 75)

for i, texte in enumerate(documents_nettoyes, start=1):
    print(f"\n--- Paragraphe {i} : Texte nettoyé ---")
    print(texte)


print("\n\n" + "=" * 75)
print("3. MOTS APRES SUPPRESSION DES MOTS VIDES")
print("=" * 75)

for i, mots in enumerate(documents_sans_vides, start=1):
    print(f"\n--- Paragraphe {i} ---")
    print(" ".join(mots))


print("\n\n" + "=" * 75)
print("4. RACINES DES MOTS (STEMMING)")
print("=" * 75)

for i, mots in enumerate(documents_radicalises, start=1):
    print(f"\n--- Paragraphe {i} ---")
    print(" ".join(mots))


# ==================================================
# 5. CALCUL DU TF, IDF ET TF-IDF
# ==================================================

# Fréquence de chaque racine dans chaque document
compteurs = [
    Counter(mots) for mots in documents_radicalises
]

# Nombre total de mots après prétraitement
totaux = [
    sum(compteur.values()) for compteur in compteurs
]

# Ensemble de toutes les racines distinctes
vocabulaire = sorted(
    set(
        mot
        for mots in documents_radicalises
        for mot in mots
    )
)

# Nombre de documents
N = len(documents_radicalises)

# IDF : log((N + 1) / (DF + 1)) + 1
# DF = nombre de documents contenant la racine
df = {}

for mot in vocabulaire:
    df[mot] = sum(
        1 for compteur in compteurs
        if compteur[mot] > 0
    )

idf = {
    mot: math.log((N + 1) / (df[mot] + 1)) + 1
    for mot in vocabulaire
}

# TF = fréquence de la racine / nombre total de mots
# TF-IDF = TF * IDF
scores_par_document = []

for i, compteur in enumerate(compteurs):

    scores = {}

    for mot in vocabulaire:

        if totaux[i] > 0:
            tf = compteur[mot] / totaux[i]
        else:
            tf = 0

        score_tfidf = tf * idf[mot]

        scores[mot] = {
            "tf": tf,
            "idf": idf[mot],
            "tfidf": score_tfidf
        }

    scores_par_document.append(scores)


# ==================================================
# 6. AFFICHAGE DU TF, IDF ET TF-IDF PAR PARAGRAPHE
# ==================================================

print("\n\n" + "=" * 95)
print("5. TF, IDF ET TF-IDF DE CHAQUE PARAGRAPHE")
print("=" * 95)

for i, scores in enumerate(scores_par_document, start=1):

    print(f"\n{'=' * 95}")
    print(f"PARAGRAPHE {i}")
    print(f"Nombre total de mots après prétraitement : {totaux[i - 1]}")
    print("=" * 95)

    print(
        f"{'Racine':<22}"
        f"{'Occurrences':>12}"
        f"{'TF':>15}"
        f"{'IDF':>15}"
        f"{'TF-IDF':>15}"
    )

    print("-" * 79)

    # Trier les racines par TF-IDF décroissant
    mots_tries = sorted(
        vocabulaire,
        key=lambda mot: scores[mot]["tfidf"],
        reverse=True
    )

    for mot in mots_tries:

        tf = scores[mot]["tf"]
        valeur_idf = scores[mot]["idf"]
        tfidf = scores[mot]["tfidf"]
        occurrences = compteurs[i - 1][mot]

        # Afficher seulement les racines présentes
        # dans le paragraphe courant
        if occurrences > 0:
            print(
                f"{mot:<22}"
                f"{occurrences:>12}"
                f"{tf:>15.6f}"
                f"{valeur_idf:>15.6f}"
                f"{tfidf:>15.6f}"
            )


# ==================================================
# 7. TOP 3 TF-IDF DE CHAQUE PARAGRAPHE
# ==================================================

print("\n\n" + "=" * 75)
print("6. TOP 3 DES MOTS PAR PARAGRAPHE SELON TF-IDF")
print("=" * 75)

for i, scores in enumerate(scores_par_document, start=1):

    print(f"\n--- TOP 3 DU PARAGRAPHE {i} ---")

    mots_presents = [
        mot for mot in vocabulaire
        if compteurs[i - 1][mot] > 0
    ]

    mots_tries = sorted(
        mots_presents,
        key=lambda mot: scores[mot]["tfidf"],
        reverse=True
    )

    for rang, mot in enumerate(mots_tries[:3], start=1):

        print(
            f"{rang}. Racine : {mot:<20}"
            f"TF = {scores[mot]['tf']:.6f} | "
            f"IDF = {scores[mot]['idf']:.6f} | "
            f"TF-IDF = {scores[mot]['tfidf']:.6f}"
        )


# ==================================================
# 8. CLASSEMENT GLOBAL DES RACINES PAR TF-IDF
# ==================================================

print("\n\n" + "=" * 75)
print("7. CLASSEMENT GLOBAL DES MOTS PAR TF-IDF")
print("=" * 75)

scores_globaux = {}

for mot in vocabulaire:
    scores_globaux[mot] = sum(
        scores[mot]["tfidf"]
        for scores in scores_par_document
    )

mots_globaux_tries = sorted(
    vocabulaire,
    key=lambda mot: scores_globaux[mot],
    reverse=True
)

print(
    f"{'Rang':<8}"
    f"{'Racine du mot':<25}"
    f"{'Score TF-IDF global':>22}"
)

print("-" * 55)

for rang, mot in enumerate(mots_globaux_tries, start=1):
    print(
        f"{rang:<8}"
        f"{mot:<25}"
        f"{scores_globaux[mot]:>22.6f}"
    )


# ==================================================
# 9. NOMBRE DE MOTS DISTINCTS
# ==================================================

print("\n\n" + "=" * 75)
print("8. NOMBRE DE MOTS DISTINCTS")
print("=" * 75)

for i, mots in enumerate(documents_radicalises, start=1):

    distincts = set(mots)

    print(f"\nParagraphe {i} :")
    print(f"Nombre total de mots : {len(mots)}")
    print(f"Nombre de racines distinctes : {len(distincts)}")

    print("Liste des racines distinctes :")
    print(", ".join(sorted(distincts)))


# Nombre de racines distinctes dans l'ensemble des documents
toutes_les_racines = set(
    mot
    for mots in documents_radicalises
    for mot in mots
)

print("\n--- Ensemble des paragraphes ---")
print("Nombre total de mots :", sum(totaux))
print(
    "Nombre total de racines distinctes :",
    len(toutes_les_racines)
)

print("\nListe de toutes les racines distinctes :")
print(", ".join(sorted(toutes_les_racines)))


# ==================================================
# GRAPHE GLOBAL TF-IDF DES MOTS ORIGINAUX
# ==================================================

import os
from collections import defaultdict, Counter

print("\nGénération du graphe TF-IDF des mots originaux...")

# Associer chaque racine aux mots originaux correspondants
racine_vers_mots = defaultdict(Counter)

for mots_originaux, mots_radicalises in zip(
    documents_sans_vides,
    documents_radicalises
):
    for mot_original, racine in zip(
        mots_originaux,
        mots_radicalises
    ):
        racine_vers_mots[racine][mot_original] += 1

# Calculer le score TF-IDF global de chaque mot original.
# Si plusieurs mots partagent une racine, répartir le score
# de cette racine selon la fréquence des mots originaux.
scores_originaux = Counter()

for racine, score in scores_globaux.items():

    mots_associes = racine_vers_mots.get(racine, Counter())
    total_occurrences = sum(mots_associes.values())

    if total_occurrences > 0:
        for mot_original, occurrences in mots_associes.items():
            scores_originaux[mot_original] += (
                score * occurrences / total_occurrences
            )

# Trier les mots originaux par score décroissant
mots_originaux_tries = sorted(
    scores_originaux,
    key=lambda mot: scores_originaux[mot],
    reverse=True
)

# Afficher les 15 mots originaux les mieux classés
top_mots = mots_originaux_tries[:15]
top_scores = [scores_originaux[mot] for mot in top_mots]


# 11. FIN

print("\n\n" + "=" * 75)
print("FIN DE L'ANALYSE")
print("=" * 75)


# ================= INTERFACE DE RECHERCHE =================

import tkinter as tk
from tkinter import scrolledtext
import re
import unicodedata
import os


# Normaliser les mots : minuscules + suppression des accents
def normaliser(mot):
    mot = mot.lower()
    mot = unicodedata.normalize("NFD", mot)
    mot = "".join(c for c in mot if unicodedata.category(c) != "Mn")
    return mot


# Vérifier si deux mots ont une seule différence :
# lettre manquante, ajoutée ou remplacée
def difference_une_lettre(mot1, mot2):
    mot1 = normaliser(mot1)
    mot2 = normaliser(mot2)

    if mot1 == mot2:
        return True

    if abs(len(mot1) - len(mot2)) > 1:
        return False

    i = 0
    j = 0
    differences = 0

    while i < len(mot1) and j < len(mot2):
        if mot1[i] == mot2[j]:
            i += 1
            j += 1
        else:
            differences += 1

            if differences > 1:
                return False

            if len(mot1) > len(mot2):
                i += 1
            elif len(mot2) > len(mot1):
                j += 1
            else:
                i += 1
                j += 1

    if i < len(mot1) or j < len(mot2):
        differences += 1

    return differences <= 1


# ================= NIVEAU DE PERTINENCE =================

def calculer_score_pertinence(mot_recherche, nb_exact, nb_approx, index_doc):
    """
    Score de pertinence d'un document pour le mot recherché :
    TF  = (exactes + 0,5 x approximatives) / nombre de mots du document
    IDF = IDF de la racine du mot (1 si le mot n'est pas dans le vocabulaire)
    Score = TF x IDF
    """
    total_mots = totaux[index_doc]
    if total_mots == 0:
        return 0.0

    racine = stemmer.stem(mot_recherche.lower())
    valeur_idf = idf.get(racine, 1.0)

    tf = (nb_exact + 0.5 * nb_approx) / total_mots
    return tf * valeur_idf


def niveau_pertinence(score, score_max):
    """Retourne (pourcentage, niveau, tag de couleur)."""
    if score <= 0 or score_max <= 0:
        return 0, "Non pertinent", "aucun"

    pourcentage = score / score_max * 100

    if pourcentage >= 70:
        return pourcentage, "Très pertinent", "tres"
    if pourcentage >= 40:
        return pourcentage, "Pertinent", "moyen"
    return pourcentage, "Peu pertinent", "peu"


historique_recherches = []  # Conserve toutes les recherches de la session


def rechercher():
    mot_recherche = zone_recherche.get().strip()

    for item in tableau_resultats.get_children():
        tableau_resultats.delete(item)
    for item in tableau_stats.get_children():
        tableau_stats.delete(item)
    for item in tableau_pertinence.get_children():
        tableau_pertinence.delete(item)

    if not mot_recherche:
        tableau_resultats.insert(
            "", "end",
            values=("—", 0, 0, "Veuillez saisir un mot à rechercher."),
            tags=("info",)
        )
        return

    mot_normalise = normaliser(mot_recherche)
    documents_trouves = 0
    total_exact = 0
    total_approximatif = 0
    classement = []  # (nom_document, score)

    for i, texte in enumerate(documents_bruts):
        nom_document = os.path.basename(fichiers[i])
        occurrences_exactes = []
        occurrences_approximatives = []

        phrases = re.split(r'(?<=[.!?])\s+|\n+', texte)

        for phrase in phrases:
            mots = re.findall(
                r"[^\W_]+(?:['’][^\W_]+)*",
                phrase,
                flags=re.UNICODE
            )

            for mot in mots:
                mot_normalise_document = normaliser(mot)

                if mot_normalise_document == mot_normalise:
                    occurrences_exactes.append((mot, phrase.strip()))
                elif difference_une_lettre(mot_normalise, mot_normalise_document):
                    occurrences_approximatives.append((mot, phrase.strip()))

        nb_exact = len(occurrences_exactes)
        nb_approx = len(occurrences_approximatives)

        if nb_exact or nb_approx:
            documents_trouves += 1

        total_exact += nb_exact
        total_approximatif += nb_approx

        score = calculer_score_pertinence(
            mot_recherche, nb_exact, nb_approx, i
        )
        classement.append((nom_document, score))

        # Une ligne par document : les nombres d'occurrences restent visibles.
        contextes = []
        for mot, contexte in occurrences_exactes:
            contextes.append(f"[EXACT] {mot} : {contexte}")
        for mot, contexte in occurrences_approximatives:
            contextes.append(f"[APPROX.] {mot} : {contexte}")

        tableau_resultats.insert(
            "", "end",
            values=(
                nom_document,
                nb_exact,
                nb_approx,
                " | ".join(contextes) if contextes else "Aucune correspondance"
            ),
            tags=("trouve",) if (nb_exact or nb_approx) else ("vide",)
        )

    # Classement des documents par pertinence (score décroissant)
    classement.sort(key=lambda element: element[1], reverse=True)
    score_max = classement[0][1] if classement else 0

    for rang, (nom_document, score) in enumerate(classement, start=1):
        pourcentage, niveau, tag = niveau_pertinence(score, score_max)
        tableau_pertinence.insert(
            "", "end",
            values=(
                rang if score > 0 else "—",
                nom_document,
                f"{score:.6f}",
                f"{pourcentage:.0f} %",
                niveau
            ),
            tags=(tag,)
        )

    total_correspondances = total_exact + total_approximatif

    # Ajouter chaque recherche effectuée dans l'historique
    historique_recherches.append(mot_recherche)
    tableau_historique.insert(
        "",
        "end",
        values=(
            len(historique_recherches),
            mot_recherche,
            total_exact,
            total_approximatif,
            total_correspondances
        )
    )

    statistiques = [
        ("Mot recherché", mot_recherche),
        ("Documents contenant le mot", f"{documents_trouves} / {len(documents_bruts)}"),
        ("Nombre total d'occurrences exactes", total_exact),
        ("Nombre total d'occurrences approximatives", total_approximatif),
        ("Nombre total de correspondances", total_correspondances),
    ]

    for libelle, valeur in statistiques:
        tableau_stats.insert("", "end", values=(libelle, valeur))


# ================= INTERFACE GRAPHIQUE =================

import tkinter as tk
from tkinter import ttk
import os

# Palette de couleurs
COULEURS = {
    "fond": "#F3F6FC",
    "blanc": "#FFFFFF",
    "bleu": "#243B64",
    "bleu_clair": "#2563EB",
    "turquoise": "#0F766E",
    "violet": "#7C3AED",
    "texte": "#263238",
    "gris": "#64748B",
    "vert": "#15803D",
    "orange": "#D97706",
    "rouge": "#DC2626",
    "ligne": "#DCE3EF",
}

# Création de la fenêtre principale
fenetre = tk.Tk()
fenetre.title("Moteur de recherche et analyse TF-IDF")
fenetre.geometry("1200x820")
fenetre.minsize(900, 650)
fenetre.configure(bg=COULEURS["fond"])

# Style des tableaux
style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Treeview",
    background=COULEURS["blanc"],
    foreground=COULEURS["texte"],
    rowheight=30,
    fieldbackground=COULEURS["blanc"],
    font=("Arial", 10)
)
style.configure(
    "Treeview.Heading",
    background=COULEURS["bleu"],
    foreground="white",
    font=("Arial", 10, "bold"),
    padding=8
)
style.map(
    "Treeview",
    background=[("selected", "#DBEAFE")],
    foreground=[("selected", COULEURS["bleu"])]
)

# Deux pages
page_recherche = tk.Frame(fenetre, bg=COULEURS["fond"])
page_graphe = tk.Frame(fenetre, bg=COULEURS["fond"])
for page in (page_recherche, page_graphe):
    page.place(relwidth=1, relheight=1)

# Page de recherche défilable : barre verticale fixée à droite.
canvas_page = tk.Canvas(
    page_recherche,
    bg=COULEURS["fond"],
    highlightthickness=0
)
barre_defilement_page = ttk.Scrollbar(
    page_recherche,
    orient="vertical",
    command=canvas_page.yview
)
canvas_page.configure(yscrollcommand=barre_defilement_page.set)

barre_defilement_page.pack(side="right", fill="y")
canvas_page.pack(side="left", fill="both", expand=True)

contenu_recherche = tk.Frame(canvas_page, bg=COULEURS["fond"])
fenetre_contenu = canvas_page.create_window(
    (0, 0),
    window=contenu_recherche,
    anchor="nw"
)

def actualiser_zone_defilement(event=None):
    canvas_page.configure(scrollregion=canvas_page.bbox("all"))

def ajuster_largeur_contenu(event):
    canvas_page.itemconfigure(fenetre_contenu, width=event.width)

contenu_recherche.bind("<Configure>", actualiser_zone_defilement)
canvas_page.bind("<Configure>", ajuster_largeur_contenu)

def defiler_page(event):
    # Molette Windows : défilement vertical de toute la page.
    canvas_page.yview_scroll(int(-1 * (event.delta / 120)), "units")

def activer_molette(event):
    canvas_page.bind_all("<MouseWheel>", defiler_page)

def desactiver_molette(event):
    canvas_page.unbind_all("<MouseWheel>")

canvas_page.bind("<Enter>", activer_molette)
canvas_page.bind("<Leave>", desactiver_molette)

def afficher_page(page):
    page.tkraise()

# ================= PAGE RECHERCHE =================

titre_recherche = tk.Label(
    contenu_recherche,
    text="MOTEUR DE RECHERCHE",
    font=("Arial", 23, "bold"),
    bg=COULEURS["fond"],
    fg=COULEURS["bleu"]
)
titre_recherche.pack(pady=(12, 3))

sous_titre = tk.Label(
    contenu_recherche,
    text="Rechercher un mot dans les documents Word",
    font=("Arial", 12),
    bg=COULEURS["fond"],
    fg=COULEURS["gris"]
)
sous_titre.pack(pady=(0, 6))

zone_recherche = tk.Entry(
    contenu_recherche,
    font=("Arial", 15),
    width=48,
    bd=2,
    relief="solid",
    fg=COULEURS["texte"]
)
zone_recherche.pack(pady=5, ipady=6)

cadre_boutons = tk.Frame(contenu_recherche, bg=COULEURS["fond"])
cadre_boutons.pack(pady=3)

bouton_recherche = tk.Button(
    cadre_boutons,
    text="Rechercher",
    font=("Arial", 11, "bold"),
    bg=COULEURS["bleu_clair"],
    fg="white",
    activebackground="#1D4ED8",
    activeforeground="white",
    relief="flat",
    cursor="hand2",
    command=rechercher,
    padx=22,
    pady=9
)
bouton_recherche.pack(side="left", padx=8)

bouton_graphe = tk.Button(
    cadre_boutons,
    text="Afficher le graphe TF-IDF",
    font=("Arial", 11, "bold"),
    bg=COULEURS["turquoise"],
    fg="white",
    activebackground="#115E59",
    activeforeground="white",
    relief="flat",
    cursor="hand2",
    command=lambda: afficher_page(page_graphe),
    padx=18,
    pady=9
)
bouton_graphe.pack(side="left", padx=8)

# ================= STATISTIQUES DE RECHERCHE =================

titre_stats = tk.Label(
    contenu_recherche,
    text="STATISTIQUES DE RECHERCHE",
    font=("Arial", 14, "bold"),
    bg=COULEURS["fond"],
    fg=COULEURS["violet"]
)
titre_stats.pack(anchor="w", padx=22, pady=(5, 2))

cadre_stats = tk.Frame(
    contenu_recherche,
    bg=COULEURS["blanc"],
    highlightbackground=COULEURS["ligne"],
    highlightthickness=1
)
cadre_stats.pack(fill="x", padx=20, pady=(0, 4))

tableau_stats = ttk.Treeview(
    cadre_stats,
    columns=("indicateur", "valeur"),
    show="headings",
    height=5
)
tableau_stats.heading("indicateur", text="INDICATEUR")
tableau_stats.heading("valeur", text="VALEUR")
tableau_stats.column("indicateur", width=360, anchor="w")
tableau_stats.column("valeur", width=260, anchor="center")
tableau_stats.pack(fill="x")

# ================= CLASSEMENT PAR PERTINENCE =================

titre_pertinence = tk.Label(
    contenu_recherche,
    text="CLASSEMENT DES DOCUMENTS PAR PERTINENCE",
    font=("Arial", 14, "bold"),
    bg=COULEURS["fond"],
    fg=COULEURS["vert"]
)
titre_pertinence.pack(anchor="w", padx=22, pady=(6, 2))

cadre_pertinence = tk.Frame(
    contenu_recherche,
    bg=COULEURS["blanc"],
    highlightbackground=COULEURS["ligne"],
    highlightthickness=1
)
cadre_pertinence.pack(fill="x", padx=20, pady=(0, 4))

tableau_pertinence = ttk.Treeview(
    cadre_pertinence,
    columns=("rang", "document", "score", "pourcentage", "niveau"),
    show="headings",
    height=len(fichiers)
)
tableau_pertinence.heading("rang", text="RANG")
tableau_pertinence.heading("document", text="DOCUMENT")
tableau_pertinence.heading("score", text="SCORE")
tableau_pertinence.heading("pourcentage", text="POURCENTAGE")
tableau_pertinence.heading("niveau", text="NIVEAU DE PERTINENCE")

tableau_pertinence.column("rang", width=70, minwidth=60, anchor="center")
tableau_pertinence.column("document", width=220, minwidth=160, anchor="center")
tableau_pertinence.column("score", width=170, minwidth=130, anchor="center")
tableau_pertinence.column("pourcentage", width=150, minwidth=110, anchor="center")
tableau_pertinence.column("niveau", width=260, minwidth=180, anchor="center")
tableau_pertinence.pack(fill="x")

tableau_pertinence.tag_configure(
    "tres", foreground=COULEURS["vert"], background="#F0FDF4"
)
tableau_pertinence.tag_configure(
    "moyen", foreground=COULEURS["orange"], background="#FFFBEB"
)
tableau_pertinence.tag_configure(
    "peu", foreground=COULEURS["rouge"], background="#FEF2F2"
)
tableau_pertinence.tag_configure(
    "aucun", foreground=COULEURS["gris"], background="#F8FAFC"
)

# ================= HISTORIQUE DES MOTS RECHERCHÉS =================

titre_historique = tk.Label(
    contenu_recherche,
    text="HISTORIQUE DES MOTS RECHERCHÉS",
    font=("Arial", 13, "bold"),
    bg=COULEURS["fond"],
    fg=COULEURS["turquoise"]
)
titre_historique.pack(anchor="w", padx=22, pady=(4, 3))

cadre_historique = tk.Frame(
    contenu_recherche,
    bg=COULEURS["blanc"],
    highlightbackground=COULEURS["ligne"],
    highlightthickness=1
)
cadre_historique.pack(fill="x", padx=20, pady=(0, 6))

colonnes_historique = ("numero", "mot", "exact", "approx", "total")
tableau_historique = ttk.Treeview(
    cadre_historique,
    columns=colonnes_historique,
    show="headings",
    height=3
)
tableau_historique.heading("numero", text="N°")
tableau_historique.heading("mot", text="MOT RECHERCHÉ")
tableau_historique.heading("exact", text="OCCURRENCES EXACTES")
tableau_historique.heading("approx", text="OCCURRENCES APPROXIMATIVES")
tableau_historique.heading("total", text="TOTAL")

tableau_historique.column("numero", width=55, minwidth=45, anchor="center")
tableau_historique.column("mot", width=220, minwidth=150, anchor="center")
tableau_historique.column("exact", width=170, minwidth=130, anchor="center")
tableau_historique.column("approx", width=210, minwidth=160, anchor="center")
tableau_historique.column("total", width=100, minwidth=80, anchor="center")
tableau_historique.pack(fill="x")

# ================= RÉSULTATS DÉTAILLÉS =================

titre_resultats = tk.Label(
    contenu_recherche,
    text="DÉTAIL DES RÉSULTATS PAR DOCUMENT",
    font=("Arial", 14, "bold"),
    bg=COULEURS["fond"],
    fg=COULEURS["bleu"]
)
titre_resultats.pack(anchor="w", padx=22, pady=(5, 4))

cadre_tableau = tk.Frame(
    contenu_recherche,
    bg=COULEURS["blanc"],
    highlightbackground=COULEURS["ligne"],
    highlightthickness=1
)
cadre_tableau.pack(fill="both", expand=True, padx=20, pady=(0, 12))

colonnes = ("document", "exact", "approx", "contexte")
tableau_resultats = ttk.Treeview(
    cadre_tableau,
    columns=colonnes,
    show="headings",
    height=7
)
tableau_resultats.heading("document", text="DOCUMENT")
tableau_resultats.heading("exact", text="OCCURRENCES EXACTES")
tableau_resultats.heading("approx", text="OCCURRENCES APPROXIMATIVES")
tableau_resultats.heading("contexte", text="CONTEXTES DES OCCURRENCES")

tableau_resultats.column("document", width=175, minwidth=140, anchor="center")
tableau_resultats.column("exact", width=145, minwidth=120, anchor="center")
tableau_resultats.column("approx", width=190, minwidth=160, anchor="center")
tableau_resultats.column("contexte", width=620, minwidth=300, anchor="w")

scroll_y = ttk.Scrollbar(
    cadre_tableau, orient="vertical", command=tableau_resultats.yview
)
scroll_x = ttk.Scrollbar(
    cadre_tableau, orient="horizontal", command=tableau_resultats.xview
)
tableau_resultats.configure(
    yscrollcommand=scroll_y.set,
    xscrollcommand=scroll_x.set
)

tableau_resultats.grid(row=0, column=0, sticky="nsew")
scroll_y.grid(row=0, column=1, sticky="ns")
scroll_x.grid(row=1, column=0, sticky="ew")
cadre_tableau.grid_rowconfigure(0, weight=1)
cadre_tableau.grid_columnconfigure(0, weight=1)

tableau_resultats.tag_configure(
    "trouve", foreground=COULEURS["vert"], background="#F0FDF4"
)
tableau_resultats.tag_configure(
    "vide", foreground=COULEURS["gris"], background="#F8FAFC"
)
tableau_resultats.tag_configure(
    "info", foreground=COULEURS["bleu"], background="#EFF6FF"
)

zone_recherche.bind("<Return>", lambda event: rechercher())

# ================= PAGE GRAPHE =================

titre_graphe = tk.Label(
    page_graphe,
    text="GRAPHE TF-IDF",
    font=("Arial", 24, "bold"),
    bg=COULEURS["fond"],
    fg=COULEURS["bleu"]
)
titre_graphe.pack(pady=(15, 5))

sous_titre_graphe = tk.Label(
    page_graphe,
    text="Classement des 15 mots originaux selon leur score TF-IDF global",
    font=("Arial", 11),
    bg=COULEURS["fond"],
    fg=COULEURS["gris"]
)
sous_titre_graphe.pack(pady=(0, 5))

# Le bouton est placé en bas AVANT le Canvas :
# il reste donc visible même si la fenêtre est redimensionnée.
bouton_retour = tk.Button(
    page_graphe,
    text="←  RETOURNER AU MOTEUR DE RECHERCHE",
    font=("Arial", 12, "bold"),
    bg=COULEURS["bleu"],
    fg="white",
    activebackground="#182B4A",
    activeforeground="white",
    relief="flat",
    cursor="hand2",
    command=lambda: afficher_page(page_recherche),
    padx=24,
    pady=11
)
bouton_retour.pack(side="bottom", pady=14)

cadre_graphe = tk.Frame(
    page_graphe,
    bg=COULEURS["blanc"],
    highlightbackground=COULEURS["ligne"],
    highlightthickness=1
)
cadre_graphe.pack(fill="both", expand=True, padx=22, pady=10)

canvas_graphe = tk.Canvas(
    cadre_graphe,
    bg=COULEURS["blanc"],
    highlightthickness=0
)
canvas_graphe.pack(fill="both", expand=True)

def dessiner_graphe():
    canvas_graphe.delete("all")

    largeur = max(canvas_graphe.winfo_width(), 950)
    hauteur = max(canvas_graphe.winfo_height(), 530)

    canvas_graphe.create_text(
        largeur // 2,
        28,
        text="TOP 15 DES MOTS ORIGINAUX — SCORE TF-IDF",
        font=("Arial", 16, "bold"),
        fill=COULEURS["bleu"]
    )

    if not top_mots:
        canvas_graphe.create_text(
            largeur // 2,
            hauteur // 2,
            text="Aucune donnée disponible",
            font=("Arial", 14, "bold"),
            fill="#DC2626"
        )
        return

    marge_gauche = 190
    marge_droite = 85
    debut_y = 65
    hauteur_barre = 22
    espace = 8

    score_max = max(top_scores) if top_scores else 1
    if score_max == 0:
        score_max = 1

    largeur_max = max(300, largeur - marge_gauche - marge_droite)
    couleurs = [
        "#2563EB", "#0F766E", "#7C3AED",
        "#DB2777", "#EA580C", "#0891B2"
    ]

    for i, (mot, score) in enumerate(zip(top_mots, top_scores)):
        y = debut_y + i * (hauteur_barre + espace)
        longueur = (score / score_max) * largeur_max

        canvas_graphe.create_text(
            marge_gauche - 12,
            y + hauteur_barre / 2,
            text=mot,
            anchor="e",
            font=("Arial", 10, "bold"),
            fill=COULEURS["bleu"]
        )

        canvas_graphe.create_rectangle(
            marge_gauche,
            y,
            marge_gauche + longueur,
            y + hauteur_barre,
            fill=couleurs[i % len(couleurs)],
            outline=""
        )

        canvas_graphe.create_text(
            marge_gauche + longueur + 8,
            y + hauteur_barre / 2,
            text=f"{score:.4f}",
            anchor="w",
            font=("Arial", 9, "bold"),
            fill=COULEURS["texte"]
        )

# Redessiner le graphe après l'affichage et lors du redimensionnement
def actualiser_graphe(event=None):
    dessiner_graphe()

canvas_graphe.bind("<Configure>", actualiser_graphe)
fenetre.after(150, dessiner_graphe)

# Afficher la première page au démarrage
afficher_page(page_recherche)
fenetre.mainloop()
