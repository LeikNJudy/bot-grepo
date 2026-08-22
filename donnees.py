# ==============================================================================
# BASE DE DONNÉES COMPLÈTE - GREPOLIS
# ==============================================================================

# Dictionnaire complet des acronymes / abréviations courantes (communauté Grepolis)
ACRONYMES_UNITES = {
    # Unités terrestres
    "ce": "combattant_epee",
    "epee": "combattant_epee",
    "epeiste": "combattant_epee",
    "frondeur": "frondeur",
    "archer": "archer",
    "hoplite": "hoplite",
    "cavalier": "cavalier",
    "cava": "cavalier",
    "char": "char",
    "catapulte": "catapulte",
    "cata": "catapulte",
    
    # Unités navales
    "bf": "bateau_feu",
    "bibi": "bireme",
    "bireme": "bireme",
    "trireme": "trireme",
    "brulot": "brulot",
    "colo": "navire_colonisation",
    "nc": "navire_colonisation",
    "bc": "navire_colonisation",
    "tt": "transport_leger",
    "tr": "navire_transport_rapide",
    "ntr": "navire_transport_rapide",
    
    # Unités mythiques
    "manti": "manticore",
    "manticore": "manticore",
    "pegase": "pegase",
    "minotaure": "minotaure",
    "mino": "minotaure",
    "cyclope": "cyclope",
    "meduse": "meduse",
    "harpie": "harpie",
    "griffon": "griffon",
    "cerbere": "cerbere",
    "erinye": "erinye",
    "hydre": "hydre",
    "sirene": "sirene"
}

# ==============================================================================
# 1. UNITÉS (Terrestres, Navales, Mythiques)
# ==============================================================================
UNITES = {
    # --- Unités Terrestres ---
    "combattant_epee": {
        "nom": "Combattant à l'épée", "type": "terrestre", "type_atk": "contondant",
        "atk": 14, "def_coupant": 16, "def_contondant": 30, "def_jet": 30,
        "capacite_pillage": 6, "population": 1, "bois": 95, "pierre": 0, "argent": 85
    },
    "frondeur": {
        "nom": "Frondeur", "type": "terrestre", "type_atk": "jet",
        "atk": 23, "def_coupant": 7, "def_contondant": 30, "def_jet": 2,
        "capacite_pillage": 8, "population": 1, "bois": 55, "pierre": 100, "argent": 40
    },
    "archer": {
        "nom": "Archer", "type": "terrestre", "type_atk": "jet",
        "atk": 15, "def_coupant": 25, "def_contondant": 10, "def_jet": 13,
        "capacite_pillage": 10, "population": 1, "bois": 120, "pierre": 0, "argent": 75
    },
    "hoplite": {
        "nom": "Hoplite", "type": "terrestre", "type_atk": "coupant",
        "atk": 16, "def_coupant": 18, "def_contondant": 12, "def_jet": 7,
        "capacite_pillage": 16, "population": 1, "bois": 0, "pierre": 75, "argent": 150
    },
    "cavalier": {
        "nom": "Cavalier", "type": "terrestre", "type_atk": "contondant",
        "atk": 120, "def_coupant": 55, "def_contondant": 75, "def_jet": 40,
        "capacite_pillage": 55, "population": 3, "bois": 240, "pierre": 120, "argent": 360
    },
    "char": {
        "nom": "Char", "type": "terrestre", "type_atk": "coupant",
        "atk": 56, "def_coupant": 76, "def_contondant": 16, "def_jet": 56,
        "capacite_pillage": 0, "population": 4, "bois": 200, "pierre": 440, "argent": 320
    },
    "catapulte": {
        "nom": "Catapulte", "type": "terrestre", "type_atk": "contondant",
        "atk": 100, "def_coupant": 30, "def_contondant": 30, "def_jet": 30,
        "capacite_pillage": 0, "population": 15, "bois": 700, "pierre": 700, "argent": 700
    },

    # --- Unités Navales ---
    "bateau_feu": {
        "nom": "Bateau-feu", "type": "naval", "type_atk": "naval",
        "atk": 200, "def_navale": 60, "capacite_pillage": 0, "population": 10, "bois": 1300, "pierre": 300, "argent": 800
    },
    "bireme": {
        "nom": "Birème", "type": "naval", "type_atk": "naval",
        "atk": 24, "def_navale": 160, "capacite_pillage": 0, "population": 8, "bois": 800, "pierre": 700, "argent": 180
    },
    "trireme": {
        "nom": "Trirème", "type": "naval", "type_atk": "naval",
        "atk": 250, "def_navale": 250, "capacite_pillage": 0, "population": 16, "bois": 2000, "pierre": 1300, "argent": 1300
    },
    "navire_colonisation": {
        "nom": "Navire de colonisation", "type": "naval", "type_atk": "naval",
        "atk": 50, "def_navale": 20, "capacite_pillage": 0, "population": 170, "bois": 10000, "pierre": 10000, "argent": 10000
    },
    "transport_leger": {
        "nom": "Transporteur léger", "type": "naval", "type_atk": "naval",
        "atk": 0, "def_navale": 30, "capacite_pillage": 0, "population": 7, "bois": 500, "pierre": 500, "argent": 400
    },
    "navire_transport_rapide": {
        "nom": "Navire de transport rapide", "type": "naval", "type_atk": "naval",
        "atk": 0, "def_navale": 20, "capacite_pillage": 0, "population": 5, "bois": 800, "pierre": 0, "argent": 400
    },
    "brulot": {
        "nom": "Brûlot", "type": "naval", "type_atk": "naval",
        "atk": 60, "def_navale": 1, "capacite_pillage": 0, "population": 8, "bois": 500, "pierre": 750, "argent": 150
    },

    # --- Unités Mythiques ---
    "manticore": {
        "nom": "Manticore", "type": "terrestre_mythique", "type_atk": "coupant",
        "atk": 1010, "def_coupant": 170, "def_contondant": 225, "def_jet": 505,
        "capacite_pillage": 0, "population": 45, "bois": 5500, "pierre": 3750, "argent": 4250
    },
    "pegase": {
        "nom": "Pégase", "type": "terrestre_mythique", "type_atk": "coupant",
        "atk": 100, "def_coupant": 750, "def_contondant": 275, "def_jet": 275,
        "capacite_pillage": 0, "population": 20, "bois": 4000, "pierre": 1300, "argent": 700
    },
    "minotaure": {
        "nom": "Minotaure", "type": "terrestre_mythique", "type_atk": "contondant",
        "atk": 650, "def_coupant": 750, "def_contondant": 330, "def_jet": 640,
        "capacite_pillage": 180, "population": 30, "bois": 2500, "pierre": 1050, "argent": 5450
    },
    "cyclope": {
        "nom": "Cyclope", "type": "terrestre_mythique", "type_atk": "jet",
        "atk": 1035, "def_coupant": 1050, "def_contondant": 10, "def_jet": 1450,
        "capacite_pillage": 0, "population": 40, "bois": 3000, "pierre": 5000, "argent": 4000
    },
    "meduse": {
        "nom": "Méduse", "type": "terrestre_mythique", "type_atk": "coupant",
        "atk": 425, "def_coupant": 480, "def_contondant": 345, "def_jet": 290,
        "capacite_pillage": 0, "population": 18, "bois": 1100, "pierre": 2700, "argent": 1600
    },
    "harpie": {
        "nom": "Harpie", "type": "terrestre_mythique", "type_atk": "contondant",
        "atk": 295, "def_coupant": 105, "def_contondant": 70, "def_jet": 1,
        "capacite_pillage": 0, "population": 14, "bois": 2000, "pierre": 500, "argent": 1700
    },
    "griffon": {
        "nom": "Griffon", "type": "terrestre_mythique", "type_atk": "contondant",
        "atk": 900, "def_coupant": 320, "def_contondant": 330, "def_jet": 100,
        "capacite_pillage": 0, "population": 35, "bois": 4100, "pierre": 2100, "argent": 5200
    },
    "cerbere": {
        "nom": "Cerbère", "type": "terrestre_mythique", "type_atk": "contondant",
        "atk": 210, "def_coupant": 825, "def_contondant": 300, "def_jet": 1575,
        "capacite_pillage": 0, "population": 30, "bois": 1950, "pierre": 2350, "argent": 4700
    },
    "erinye": {
        "nom": "Érinye", "type": "terrestre_mythique", "type_atk": "jet",
        "atk": 1700, "def_coupant": 460, "def_contondant": 460, "def_jet": 595,
        "capacite_pillage": 0, "population": 55, "bois": 3300, "pierre": 6600, "argent": 6600
    },
    "hydre": {
        "nom": "Hydre", "type": "naval_mythique", "type_atk": "naval",
        "atk": 1310, "def_navale": 1400, "capacite_pillage": 0, "population": 50, "bois": 6750, "pierre": 3500, "argent": 4750
    },
    "sirene": {
        "nom": "Sirène", "type": "naval_mythique", "type_atk": "naval",
        "atk": 180, "def_navale": 170, "capacite_pillage": 0, "population": 16, "bois": 1700, "pierre": 1300, "argent": 2200
    }
}

# ==============================================================================
# 2. DIEUX & SORTS
# ==============================================================================
DIEUX = ["zeus", "poseidon", "hera", "athena", "hadex", "artemis", "aphrodite"]

SORTS = {
    "force_heroique": {"effet": "atk_terrestre", "valeur": 0.10, "description": "+10% attaque unités terrestres"},
    "vent_favorable": {"effet": "atk_naval", "valeur": 0.15, "description": "+15% attaque navale pour les navires de combat"},
    "nostalgie": {"effet": "def_reduite", "valeur": -0.10, "description": "Réduit la défense ennemie de 10%"},
    "col_de_la_mer": {"effet": "detruit_navires", "valeur": 0.10, "description": "Détruit aléatoirement entre 10 et 30% des navires attaquants"},
    "foudre": {"effet": "batiment", "valeur": 1, "description": "Détruit un niveau de bâtiment aléatoire"},
    "souffle_de_la_mer": {"effet": "bloque_attaque", "valeur": 1, "description": "Renvoie une attaque terrestre ou navale"}
}

# ==============================================================================
# 3. HÉROS & NIVEAUX
# ==============================================================================
HEROS = {
    "medee": {"role": "attaque", "bonus_type": "atk_terrestre", "val_par_lvl": 0.01},
    "urel": {"role": "attaque", "bonus_type": "atk_terrestre", "val_par_lvl": 0.008},
    "rekles": {"role": "attaque", "bonus_type": "pillage_faveur", "val_par_lvl": 0.012},
    "zuretha": {"role": "attaque", "bonus_type": "atk_naval", "val_par_lvl": 0.01},
    "agamemnon": {"role": "attaque", "bonus_type": "atk_char_hoplite", "val_par_lvl": 0.009},
    "hector": {"role": "attaque", "bonus_type": "atk_frondeur_cavalier", "val_par_lvl": 0.009},
    "leonis": {"role": "defense", "bonus_type": "def_terrestre", "val_par_lvl": 0.01},
    "lysippe": {"role": "defense", "bonus_type": "def_naval", "val_par_lvl": 0.01},
    "orpheus": {"role": "production", "bonus_type": "production_ressources", "val_par_lvl": 0.005},
    "atalante": {"role": "utilitaire", "bonus_type": "vitesse_deplacement", "val_par_lvl": 0.006}
}

def obtenir_bonus_heros(nom: str, niveau: int) -> float:
    if nom in HEROS:
        return niveau * HEROS[nom]["val_par_lvl"]
    return 0.0

# ==============================================================================
# 4. RECHERCHES & EFFETS
# ==============================================================================
RECHERCHES = {
    "phalange": {"effet": "atk_def_terrestre", "valeur": 0.10, "description": "+10% force de combat pour les unités terrestres"},
    "belier": {"effet": "atk_def_naval", "valeur": 0.10, "description": "+10% force de combat pour les navires de guerre"},
    "cartographie": {"effet": "vitesse_deplacement", "valeur": 0.10, "description": "+10% vitesse de déplacement des navires"},
    "mathematiques": {"effet": "reduction_cout_pop", "valeur": -0.01, "description": "Réduit les coûts de construction"},
    "cryptographie": {"effet": "espionnage", "valeur": 0.10, "description": "Bonus d'espionnage"}
}

EFFETS_TEMPORAIRES = {
    "bonus_degats_12h": {"type": "multiplicateur_atk", "valeur": 0.10, "duree_heures": 12},
    "bonus_degats_bf": {"type": "multiplicateur_bf", "valeur": 0.10, "duree_heures": 6},
    "faveur_divine_acc": {"type": "production_faveur", "valeur": 0.50, "duree_heures": 4}
}

# ==============================================================================
# 5. PRODUCTION : CASERNE ET PORT
# ==============================================================================
def vitesse_production_caserne(niveau: int) -> float:
    if niveau < 1: niveau = 1
    if niveau > 30: niveau = 30
    return max(0.1, 1.0 - (niveau * 0.032))

def vitesse_production_port(niveau: int) -> float:
    if niveau < 1: niveau = 1
    if niveau > 30: niveau = 30
    return max(0.1, 1.0 - (niveau * 0.032))

# ==============================================================================
# 6. FONCTIONS UTILITAIRES
# ==============================================================================
def resoudre_nom_unite(entree: str) -> str:
    clean = entree.strip().lower()
    if clean in ACRONYMES_UNITES:
        return ACRONYMES_UNITES[clean]
    if clean in UNITES:
        return clean
    return clean

def ajuster_chance(chance: int) -> float:
    return 1.0 + (max(-30, min(30, chance)) / 100.0)

def appliquer_bonus_nuit(est_nuit: bool) -> float:
    return 2.0 if est_nuit else 1.0

def calculer_points_de_combat(pertes: dict) -> int:
    total_pc = 0
    for u, qte in pertes.items():
        cle = resoudre_nom_unite(u)
        if cle in UNITES:
            pop = UNITES[cle].get("population", 1)
            total_pc += qte * pop
    return total_pc

def calculer_temps_trajet(armee: dict, distance_bornes: float, vitesse_monde: int = 2) -> str:
    vitesse_min = 999
    for u in armee.keys():
        cle = resoudre_nom_unite(u)
        v_unite = 15 if "naval" in UNITES.get(cle, {}).get("type", "") else 20
        if v_unite < vitesse_min:
            vitesse_min = v_unite

    if vitesse_min == 0:
        vitesse_min = 1

    secondes = (distance_bornes * 1000) / (vitesse_min * vitesse_monde)
    h = int(secondes // 3600)
    m = int((secondes % 3600) // 60)
    s = int(secondes % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"
