"""DashboardProduction : production journalière OCP et Marsa Maroc (Streamlit)."""

import io
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# ============ IDENTIFIANTS DE CONNEXION (modifiables ici) ============
USERNAME = "EL amal firdaous"
PASSWORD = "2512"

# ============ CONSTANTES ============
# Chemin du CSV, relatif au fichier app.py
FICHIER_CSV = Path(__file__).parent / "production_journalier.csv"

OCP = "production_ocp_tonnes"
MARSA = "production_marsa_maroc_tonnes"
NOMS = {OCP: "OCP", MARSA: "Marsa Maroc"}

# Couleurs du thème aviation
NUIT, CARTE, CIEL, ORANGE, BLANC = "#0B1736", "#132449", "#5BC0EB", "#FF8C32", "#F2F6FF"
COULEURS = {OCP: ORANGE, MARSA: CIEL}

MOIS = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin",
        "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]

# Données d'exemple du TP (production annuelle, en milliers de tonnes)
ANNEES = [2019, 2020, 2021, 2022, 2023, 2024, 2025]
ANNUEL_OCP = [28, 31, 35, 33, 38, 41, 45]
ANNUEL_MARSA = [22, 24, 26, 25, 29, 32, 34]
SEGMENTS = ["Segment A", "Segment B", "Segment C", "Segment D"]
VENTES = [10, 20, 20, 50]

st.set_page_config(page_title="DashboardProduction", page_icon="✈️", layout="wide")


# ============ STYLE CSS ============
def appliquer_style():
    st.markdown(f"""
    <style>
    .stApp {{ background: linear-gradient(160deg, {NUIT} 0%, #102A57 100%); }}
    header[data-testid="stHeader"] {{ background: {NUIT}; }}
    header[data-testid="stHeader"] * {{ color: {BLANC}; }}
    section[data-testid="stSidebar"] {{ background: #08112A; border-right: 2px solid {ORANGE}; }}

    /* Texte clair sur le fond bleu nuit */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stCaptionContainer"] p {{ color: {BLANC}; }}

    /* Message d'erreur et avertissements : texte foncé sur fond clair */
    [data-testid="stAlert"] {{ background: #FFF4E6; border-radius: 10px; }}
    [data-testid="stAlert"] p {{ color: #8A2E00; }}

    /* Étiquettes du filtre en orange */
    [data-testid="stMultiSelect"] span[data-tag], span[data-baseweb="tag"] {{ background: {ORANGE}; }}

    /* Boutons orange */
    .stButton button, .stFormSubmitButton button {{
        background: {ORANGE}; border: none; border-radius: 10px; width: 100%; }}
    .stButton button p, .stFormSubmitButton button p {{ color: {NUIT}; font-weight: 700; }}
    .stButton button:hover, .stFormSubmitButton button:hover {{ background: #FFA55C; }}

    /* Onglets */
    button[data-baseweb="tab"] p, [data-testid="stTab"] p {{ color: {CIEL}; font-weight: 600; }}
    button[aria-selected="true"] p {{ color: {ORANGE}; }}

    /* Formulaire de connexion */
    [data-testid="stForm"] {{
        background: {CARTE}; border: 1px solid {CIEL}; border-radius: 18px;
        padding: 1.5rem; box-shadow: 0 12px 35px rgba(0,0,0,.45); }}

    /* Bandeau de titre */
    .bandeau {{
        background: linear-gradient(100deg, #1B3A75, {CIEL}); border-left: 8px solid {ORANGE};
        border-radius: 16px; padding: 1.2rem 1.6rem; margin-bottom: 1.2rem; }}
    .bandeau .titre {{ font-size: 1.9rem; font-weight: 800; color: white; }}
    .bandeau .sous-titre {{ color: white; }}

    /* Cartes KPI en dégradé avec ombres */
    .kpi {{
        border-radius: 16px; padding: 1rem 1.2rem; margin-bottom: .8rem;
        box-shadow: 0 8px 22px rgba(0,0,0,.4); min-height: 125px; }}
    .kpi div {{ color: white; text-shadow: 0 1px 3px rgba(0,0,0,.45); }}
    .kpi .label {{ font-size: .9rem; }}
    .kpi .valeur {{ font-size: 1.7rem; font-weight: 800; }}
    .kpi .detail {{ font-size: .8rem; }}
    .orange {{ background: linear-gradient(135deg, #E8590C, #FFA94D); }}
    .ciel {{ background: linear-gradient(135deg, #1479A8, #5BC0EB); }}
    .bleu {{ background: linear-gradient(135deg, #243B86, #4C6EF5); }}
    </style>
    """, unsafe_allow_html=True)


# ============ CONNEXION ============
def page_connexion():
    _, centre, _ = st.columns([1, 1.4, 1])
    with centre:
        st.markdown('<div class="bandeau"><div class="titre">✈️ DashboardProduction</div>'
                    '<div class="sous-titre">Connectez-vous pour accéder au tableau de bord</div></div>',
                    unsafe_allow_html=True)
        with st.form("connexion"):
            utilisateur = st.text_input("Nom d'utilisateur")
            mot_de_passe = st.text_input("Mot de passe", type="password")
            valider = st.form_submit_button("Se connecter")
        if valider:
            if utilisateur.strip() == USERNAME and mot_de_passe == PASSWORD:
                st.session_state["connecte"] = True
                st.rerun()  # relance la page pour afficher le dashboard
            else:
                st.error("❌ Nom d'utilisateur ou mot de passe incorrect.")


def se_deconnecter():
    st.session_state["connecte"] = False


# ============ DONNÉES ============
@st.cache_data
def charger_donnees():
    df = pd.read_csv(FICHIER_CSV)
    df["date"] = pd.to_datetime(df["date"])  # texte -> vraie date
    df["mois"] = df["date"].dt.month         # numéro du mois (1 à 12)
    return df.sort_values("date").reset_index(drop=True)


# ============ OUTILS D'AFFICHAGE ============
def nombre(valeur, decimales=0):
    """Format français : 12 345,6"""
    return f"{valeur:,.{decimales}f}".replace(",", " ").replace(".", ",")


def carte(colonne, titre, valeur, detail, couleur):
    colonne.markdown(f'<div class="kpi {couleur}"><div class="label">{titre}</div>'
                     f'<div class="valeur">{valeur}</div><div class="detail">{detail}</div></div>',
                     unsafe_allow_html=True)


def afficher(fig, titre, x="", y="", hauteur=420):
    """Applique le même style à tous les graphiques Plotly puis les affiche."""
    fig.update_layout(
        title=titre, height=hauteur,
        paper_bgcolor=CARTE, plot_bgcolor=CARTE, font_color=BLANC, title_font_color=BLANC,
        legend=dict(orientation="h", y=-0.22, font_color=BLANC),
        margin=dict(l=75, r=20, t=60, b=20), separators=", ",
    )
    fig.update_xaxes(title_text=x or None, gridcolor="#2A3F6E")
    fig.update_yaxes(title_text=y or None, title_standoff=12, automargin=True, gridcolor="#2A3F6E")
    st.plotly_chart(fig, width="stretch", theme=None)


def courbes_journalieres(data, series, titre):
    fig = go.Figure()
    for col in series:
        fig.add_scatter(x=data["date"], y=data[col], name=NOMS[col], mode="lines",
                        line_color=COULEURS[col],
                        hovertemplate="%{x|%d/%m/%Y} : %{y:.1f} t")
    afficher(fig, titre, "Date", "Production (tonnes)")


# ============ ONGLETS ============
def onglet_journalier(data, df, series):
    courbes_journalieres(data, series, "Évolution de la production journalière (période filtrée)")

    # Graphique du TP : mars 2025 (indépendant des filtres de date)
    mars = df[(df["date"] >= "2025-03-01") & (df["date"] <= "2025-03-30")]
    courbes_journalieres(mars, series, "Évolution de la production journalière (1er au 30 mars 2025)")


def onglet_mensuel(data, series):
    moyenne = data.groupby("mois")[series].mean()
    noms_mois = [MOIS[m - 1] for m in moyenne.index]

    fig = go.Figure()
    for col in series:
        fig.add_bar(x=noms_mois, y=moyenne[col], name=NOMS[col], marker_color=COULEURS[col],
                    hovertemplate="%{x} : %{y:.1f} t/jour")
    fig.update_layout(barmode="group")
    afficher(fig, "Production journalière moyenne par mois", "Mois", "Tonnes / jour")

    st.markdown("**Tableau des moyennes mensuelles (tonnes/jour)**")
    tableau = moyenne.round(1).rename(columns=NOMS)
    tableau.index = noms_mois
    st.dataframe(tableau, width="stretch")
    st.caption("Les moyennes portent sur les jours sélectionnés. Les données s'arrêtent au 22/12/2025.")


def onglet_annuel():
    st.caption("Graphiques d'exemple du TP (valeurs saisies à la main, en milliers de tonnes). "
               "Les filtres ne s'appliquent pas ici.")
    y = "Milliers de tonnes"
    gauche, droite = st.columns(2)

    # 1) Deux courbes
    with gauche:
        fig = go.Figure()
        fig.add_scatter(x=ANNEES, y=ANNUEL_MARSA, name="Production MARSA", line_color=CIEL)
        fig.add_scatter(x=ANNEES, y=ANNUEL_OCP, name="Production OCP", line_color=ORANGE)
        afficher(fig, "Évolution de la production 2019-2025", "Année", y)

    # 2) Nuage de points + courbe
    with droite:
        fig = go.Figure()
        fig.add_scatter(x=ANNEES, y=ANNUEL_MARSA, name="Production MARSA", mode="markers",
                        marker=dict(color="#40C057", size=11))
        fig.add_scatter(x=ANNEES, y=ANNUEL_OCP, name="Production OCP", mode="lines",
                        line_color="#FF5252")
        afficher(fig, "Points MARSA + courbe OCP", "Année", y)

    # 3) Grille 2 x 2 : case haut-gauche et case bas-droite, comme dans le TP
    fig = make_subplots(rows=2, cols=2, subplot_titles=("MARSA", "", "", "OCP"),
                        specs=[[{}, None], [None, {}]])
    fig.add_scatter(x=ANNEES, y=ANNUEL_MARSA, name="Production MARSA", mode="markers",
                    marker=dict(color="#94D82D", size=10), row=1, col=1)
    fig.add_scatter(x=ANNEES, y=ANNUEL_OCP, name="Production OCP", mode="lines",
                    line_color="#FF5252", row=2, col=2)
    afficher(fig, "Subplots : MARSA (haut) / OCP (bas)", hauteur=520)

    gauche, droite = st.columns(2)

    # 4) Barres empilées puis 5) barres côte à côte
    for colonne, mode, titre in [(gauche, "stack", "Barres empilées : total MARSA + OCP"),
                                 (droite, "group", "Barres côte à côte : MARSA vs OCP")]:
        with colonne:
            fig = go.Figure()
            fig.add_bar(x=ANNEES, y=ANNUEL_MARSA, name="Production MARSA", marker_color=CIEL)
            fig.add_bar(x=ANNEES, y=ANNUEL_OCP, name="Production OCP", marker_color=ORANGE)
            fig.update_layout(barmode=mode)
            afficher(fig, titre, "Année", y)

    # 6) Camembert
    fig = go.Figure(go.Pie(labels=SEGMENTS, values=VENTES, sort=False, rotation=270,
                           texttemplate="%{label}<br>%{percent:.2%}",
                           marker_colors=[CIEL, ORANGE, "#4C6EF5", "#FFD43B"]))
    afficher(fig, "Répartition par segment (exemple)")


def onglet_donnees(data):
    """Toutes les analyses du notebook (head, info, describe, etc.)."""
    brut = pd.read_csv(FICHIER_CSV)  # fichier tel quel, avant conversion

    c1, c2, c3, c4 = st.columns(4)
    carte(c1, "Lignes", brut.shape[0], "df.shape[0]", "bleu")
    carte(c2, "Colonnes", brut.shape[1], "df.shape[1]", "ciel")
    carte(c3, "Valeurs manquantes", int(brut.isna().sum().sum()), "df.isna().sum().sum()", "orange")
    carte(c4, "Lignes en double", int(brut.duplicated().sum()), "df.duplicated().sum()", "bleu")

    st.markdown("**5 premières lignes**")
    st.dataframe(brut.head(), width="stretch")
    st.markdown("**3 dernières lignes**")
    st.dataframe(brut.tail(3), width="stretch")

    gauche, droite = st.columns(2)
    with gauche:
        st.markdown("**Colonnes, types et valeurs manquantes**")
        st.dataframe(pd.DataFrame({"type": brut.dtypes.astype(str),
                                   "valeurs manquantes": brut.isna().sum()}), width="stretch")
        converti = pd.to_datetime(brut["date"]).dtype
        st.caption(f"Après conversion, la colonne date est de type {converti}.")
    with droite:
        st.markdown("**Fiche complète (df.info)**")
        texte = io.StringIO()
        brut.info(buf=texte)
        st.code(texte.getvalue(), language="text")

    st.markdown("**Statistiques (df.describe)**")
    st.dataframe(brut.describe().round(2), width="stretch")

    st.markdown("**Données filtrées**")
    st.dataframe(data.drop(columns="mois"), width="stretch", hide_index=True,
                 column_config={"date": st.column_config.DateColumn(format="DD/MM/YYYY")})
    st.download_button("⬇️ Télécharger les données filtrées (CSV)",
                       data.drop(columns="mois").to_csv(index=False), "production_filtree.csv",
                       "text/csv", on_click="ignore")


# ============ DASHBOARD ============
def dashboard():
    df = charger_donnees()
    debut_min, fin_max = df["date"].min().date(), df["date"].max().date()

    # ---- Filtres dans la barre latérale ----
    with st.sidebar:
        st.markdown(f"### 👤 {USERNAME}")
        st.markdown("### 🔎 Filtres")
        periode = st.date_input("Période", (debut_min, fin_max), debut_min, fin_max,
                                format="DD/MM/YYYY")
        mois = st.multiselect("Mois", range(1, 13), format_func=lambda m: MOIS[m - 1],
                              placeholder="Tous les mois")
        series = st.multiselect("Entreprises", [OCP, MARSA], default=[OCP, MARSA],
                                format_func=NOMS.get)
        st.button("Se déconnecter", on_click=se_deconnecter)

    st.markdown('<div class="bandeau"><div class="titre">✈️ Production journalière</div>'
                '<div class="sous-titre">OCP et Marsa Maroc, année 2025 (en tonnes)</div></div>',
                unsafe_allow_html=True)

    # Pendant le choix des dates, Streamlit peut ne renvoyer qu'une seule date
    if len(periode) != 2:
        st.warning("Choisissez aussi la date de fin.")
        st.stop()
    if not series:
        st.warning("Sélectionnez au moins une entreprise.")
        st.stop()

    data = df[df["date"].between(pd.Timestamp(periode[0]), pd.Timestamp(periode[1]))]
    if mois:
        data = data[data["mois"].isin(mois)]
    if data.empty:
        st.warning("Aucune donnée pour ces filtres.")
        st.stop()

    # ---- Cartes KPI ----
    total_jour = data[series].sum(axis=1)  # production de chaque jour
    meilleur = data.loc[total_jour.idxmax(), "date"]
    cartes = [(f"Total {NOMS[c]}", f"{nombre(data[c].sum())} t",
               f"Moyenne : {nombre(data[c].mean(), 1)} t/jour",
               "orange" if c == OCP else "ciel") for c in series]
    cartes += [
        ("Production totale", f"{nombre(total_jour.sum())} t",
         f"{len(data)} jours sélectionnés", "bleu"),
        ("Meilleur jour", meilleur.strftime("%d/%m/%Y"),
         f"{nombre(total_jour.max(), 1)} t", "orange"),
    ]
    for colonne, infos in zip(st.columns(len(cartes)), cartes):
        carte(colonne, *infos)

    # ---- Onglets ----
    t1, t2, t3, t4 = st.tabs(["📈 Évolution journalière", "📊 Analyse mensuelle",
                              "🗓️ Annuel et segments", "🗂️ Données"])
    with t1:
        onglet_journalier(data, df, series)
    with t2:
        onglet_mensuel(data, series)
    with t3:
        onglet_annuel()
    with t4:
        onglet_donnees(data)


# ============ PROGRAMME PRINCIPAL ============
appliquer_style()
if st.session_state.get("connecte", False):
    dashboard()
else:
    page_connexion()
