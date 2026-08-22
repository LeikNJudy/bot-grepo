import math
import discord
from discord import app_commands
from discord.ext import commands
from discord.ui import View, Button, Modal, TextInput

# ==============================================================================
# DONNÉES DE CONFIGURATION (Grepolis)
# ==============================================================================
# Bateaux-feux (Aristote)
BF_BOIS = 1300
BF_PIERRE = 300
BF_ARGENT = 800
BF_POP = 10
BF_TEMPS_BASE = 4320

# Birèmes (Dédale)
BIREME_BOIS = 800
BIREME_PIERRE = 700
BIREME_ARGENT = 400
BIREME_POP = 8
BIREME_TEMPS_BASE = 2970

# Trières (Eurybie)
TRIERE_BOIS = 2000
TRIERE_PIERRE = 1300
TRIERE_ARGENT = 1300
TRIERE_POP = 16
TRIERE_TEMPS_BASE = 4320

VITESSE_MONDE = 3.0


# ==============================================================================
# FONCTION UTILITAIRE DE CALCUL D'OR PAR ORDRE
# ==============================================================================
def calculer_or_par_file(temps_sec: float) -> int:
    """Calcule le coût en Or d'un achat instantané pour un temps donné en secondes."""
    if temps_sec <= 0:
        return 0
    minutes = temps_sec / 60.0
    return math.ceil(90 + 25 * math.log(max(1.0, minutes), 2))


# ==============================================================================
# 1. MODALS POUR ARISTOTE (Bateaux-feux)
# ==============================================================================

class ModalAristotePrincipal(Modal, title="Configuration 1 : Ville & Héros (Aristote)"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent

        def_aristote = str(view_parent.data["aristote_niv"]) if view_parent.data["aristote_niv"] is not None else ""
        def_port = str(view_parent.data["port_lvl"]) if view_parent.data["port_lvl"] is not None else ""
        def_pop = str(view_parent.data["pop_dispo"]) if view_parent.data["pop_dispo"] is not None else ""
        def_entrepot = str(view_parent.data["entrepot_capa"]) if view_parent.data["entrepot_capa"] is not None else ""

        self.aristote_niv = TextInput(label="Niv Aristote", placeholder="Niv Aristote (0 à 20)", default=def_aristote, required=True)
        self.port_lvl = TextInput(label="Niv Port", placeholder="Niv Port (1 à 30)", default=def_port, required=True)
        self.pop_dispo = TextInput(label="Populations Disponibles", placeholder="Votre Population (chiffre)", default=def_pop, required=True)
        self.entrepot_capa = TextInput(label="Taille de l'Entrepôt", placeholder="Capacité max (max 30600)", default=def_entrepot, required=True)

        self.add_item(self.aristote_niv)
        self.add_item(self.port_lvl)
        self.add_item(self.pop_dispo)
        self.add_item(self.entrepot_capa)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            aristote = int(self.aristote_niv.value)
            port = int(self.port_lvl.value)
            pop = int(self.pop_dispo.value)
            entrepot = int(self.entrepot_capa.value)
        except ValueError:
            await interaction.response.send_message("❌ Erreur : Veuillez entrer uniquement des chiffres valides.", ephemeral=True)
            return

        if not (0 <= aristote <= 20):
            await interaction.response.send_message("❌ Erreur : Le niveau d'Aristote doit être entre **0 et 20**.", ephemeral=True)
            return
        if not (1 <= port <= 30):
            await interaction.response.send_message("❌ Erreur : Le niveau du Port doit être entre **1 et 30**.", ephemeral=True)
            return
        if not (1 <= entrepot <= 30600):
            await interaction.response.send_message("❌ Erreur : La capacité de l'entrepôt doit être entre **1 et 30 600**.", ephemeral=True)
            return

        self.view_parent.data["aristote_niv"] = aristote
        self.view_parent.data["port_lvl"] = port
        self.view_parent.data["pop_dispo"] = pop
        self.view_parent.data["entrepot_capa"] = entrepot

        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


class ModalAristoteBonus(Modal, title="Configuration 2 : Bonus & Recherches"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent

        def_cn = str(view_parent.data["constructeur_naval"]) if view_parent.data["constructeur_naval"] is not None else ""
        def_math = str(view_parent.data["mathematiques"]) if view_parent.data["mathematiques"] is not None else ""
        def_appel = str(view_parent.data["appel_mer"]) if view_parent.data["appel_mer"] is not None else ""
        def_recr = str(view_parent.data["bonus_recrutement"]) if view_parent.data["bonus_recrutement"] is not None else ""
        def_grand = str(view_parent.data["grand_armement"]) if view_parent.data["grand_armement"] is not None else ""

        self.constructeur_naval = TextInput(label="Constructeur Naval", placeholder="Oui / Non", default=def_cn, required=True)
        self.mathematiques = TextInput(label="Mathématique", placeholder="Oui / Non", default=def_math, required=True)
        self.appel_mer = TextInput(label="Sort Appel de la mer", placeholder="Oui / Non", default=def_appel, required=True)
        self.bonus_recrutement = TextInput(label="Sort Recrutement Accéléré", placeholder="Le % de votre sort", default=def_recr, required=True)
        self.grand_armement = TextInput(label="Grand Armement", placeholder="Oui / Non", default=def_grand, required=True)

        self.add_item(self.constructeur_naval)
        self.add_item(self.mathematiques)
        self.add_item(self.appel_mer)
        self.add_item(self.bonus_recrutement)
        self.add_item(self.grand_armement)

    async def on_submit(self, interaction: discord.Interaction):
        cn = self.constructeur_naval.value.strip().lower()
        maths = self.mathematiques.value.strip().lower()
        appel = self.appel_mer.value.strip().lower()
        grand = self.grand_armement.value.strip().lower()

        valeurs_autorisees = ["oui", "non", "o", "n", "yes", "no", "y"]
        if cn not in valeurs_autorisees or maths not in valeurs_autorisees or appel not in valeurs_autorisees or grand not in valeurs_autorisees:
            await interaction.response.send_message("❌ Erreur : Répondez par **Oui** ou **Non**.", ephemeral=True)
            return

        self.view_parent.data["constructeur_naval"] = self.constructeur_naval.value.strip()
        self.view_parent.data["mathematiques"] = self.mathematiques.value.strip()
        self.view_parent.data["appel_mer"] = self.appel_mer.value.strip()
        self.view_parent.data["grand_armement"] = self.grand_armement.value.strip()

        try:
            self.view_parent.data["bonus_recrutement"] = float(self.bonus_recrutement.value)
        except ValueError:
            self.view_parent.data["bonus_recrutement"] = 0.0

        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


# ==============================================================================
# 2. MODALS POUR DÉDALE (Birèmes)
# ==============================================================================

class ModalDedalePrincipal(Modal, title="Configuration 1 : Ville & Héros (Dédale)"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent

        def_dedale = str(view_parent.data["dedale_niv"]) if view_parent.data["dedale_niv"] is not None else ""
        def_port = str(view_parent.data["port_lvl"]) if view_parent.data["port_lvl"] is not None else ""
        def_pop = str(view_parent.data["pop_dispo"]) if view_parent.data["pop_dispo"] is not None else ""
        def_entrepot = str(view_parent.data["entrepot_capa"]) if view_parent.data["entrepot_capa"] is not None else ""

        self.dedale_niv = TextInput(label="Niv Dédale", placeholder="Niv Dédale (0 à 20)", default=def_dedale, required=True)
        self.port_lvl = TextInput(label="Niv Port", placeholder="Niv Port (1 à 30)", default=def_port, required=True)
        self.pop_dispo = TextInput(label="Populations Disponibles", placeholder="Votre Population (chiffre)", default=def_pop, required=True)
        self.entrepot_capa = TextInput(label="Taille de l'Entrepôt", placeholder="Capacité max (max 30600)", default=def_entrepot, required=True)

        self.add_item(self.dedale_niv)
        self.add_item(self.port_lvl)
        self.add_item(self.pop_dispo)
        self.add_item(self.entrepot_capa)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            dedale = int(self.dedale_niv.value)
            port = int(self.port_lvl.value)
            pop = int(self.pop_dispo.value)
            entrepot = int(self.entrepot_capa.value)
        except ValueError:
            await interaction.response.send_message("❌ Erreur : Veuillez entrer uniquement des chiffres valides.", ephemeral=True)
            return

        if not (0 <= dedale <= 20):
            await interaction.response.send_message("❌ Erreur : Le niveau de Dédale doit être entre **0 et 20**.", ephemeral=True)
            return
        if not (1 <= port <= 30):
            await interaction.response.send_message("❌ Erreur : Le niveau du Port doit être entre **1 et 30**.", ephemeral=True)
            return
        if not (1 <= entrepot <= 30600):
            await interaction.response.send_message("❌ Erreur : La capacité de l'entrepôt doit être entre **1 et 30 600**.", ephemeral=True)
            return

        self.view_parent.data["dedale_niv"] = dedale
        self.view_parent.data["port_lvl"] = port
        self.view_parent.data["pop_dispo"] = pop
        self.view_parent.data["entrepot_capa"] = entrepot

        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


class ModalDedaleBonus(Modal, title="Configuration 2 : Bonus & Recherches"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent

        def_cn = str(view_parent.data["constructeur_naval"]) if view_parent.data["constructeur_naval"] is not None else ""
        def_math = str(view_parent.data["mathematiques"]) if view_parent.data["mathematiques"] is not None else ""
        def_appel = str(view_parent.data["appel_mer"]) if view_parent.data["appel_mer"] is not None else ""
        def_recr = str(view_parent.data["bonus_recrutement"]) if view_parent.data["bonus_recrutement"] is not None else ""
        def_grand = str(view_parent.data["grand_armement"]) if view_parent.data["grand_armement"] is not None else ""

        self.constructeur_naval = TextInput(label="Constructeur Naval", placeholder="Oui / Non", default=def_cn, required=True)
        self.mathematiques = TextInput(label="Mathématique", placeholder="Oui / Non", default=def_math, required=True)
        self.appel_mer = TextInput(label="Sort Appel de la mer", placeholder="Oui / Non", default=def_appel, required=True)
        self.bonus_recrutement = TextInput(label="Sort Recrutement Accéléré", placeholder="Le % de votre sort", default=def_recr, required=True)
        self.grand_armement = TextInput(label="Grand Armement", placeholder="Oui / Non", default=def_grand, required=True)

        self.add_item(self.constructeur_naval)
        self.add_item(self.mathematiques)
        self.add_item(self.appel_mer)
        self.add_item(self.bonus_recrutement)
        self.add_item(self.grand_armement)

    async def on_submit(self, interaction: discord.Interaction):
        cn = self.constructeur_naval.value.strip().lower()
        maths = self.mathematiques.value.strip().lower()
        appel = self.appel_mer.value.strip().lower()
        grand = self.grand_armement.value.strip().lower()

        valeurs_autorisees = ["oui", "non", "o", "n", "yes", "no", "y"]
        if cn not in valeurs_autorisees or maths not in valeurs_autorisees or appel not in valeurs_autorisees or grand not in valeurs_autorisees:
            await interaction.response.send_message("❌ Erreur : Répondez par **Oui** ou **Non**.", ephemeral=True)
            return

        self.view_parent.data["constructeur_naval"] = self.constructeur_naval.value.strip()
        self.view_parent.data["mathematiques"] = self.mathematiques.value.strip()
        self.view_parent.data["appel_mer"] = self.appel_mer.value.strip()
        self.view_parent.data["grand_armement"] = self.grand_armement.value.strip()

        try:
            self.view_parent.data["bonus_recrutement"] = float(self.bonus_recrutement.value)
        except ValueError:
            self.view_parent.data["bonus_recrutement"] = 0.0

        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


# ==============================================================================
# 3. MODALS POUR EURYBIE (Trières)
# ==============================================================================

class ModalEurybiePrincipal(Modal, title="Configuration 1 : Ville & Héros (Eurybie)"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent

        def_eurybie = str(view_parent.data["eurybie_niv"]) if view_parent.data["eurybie_niv"] is not None else ""
        def_port = str(view_parent.data["port_lvl"]) if view_parent.data["port_lvl"] is not None else ""
        def_pop = str(view_parent.data["pop_dispo"]) if view_parent.data["pop_dispo"] is not None else ""
        def_entrepot = str(view_parent.data["entrepot_capa"]) if view_parent.data["entrepot_capa"] is not None else ""

        self.eurybie_niv = TextInput(label="Niv Eurybie", placeholder="Niv Eurybie (0 à 20)", default=def_eurybie, required=True)
        self.port_lvl = TextInput(label="Niv Port", placeholder="Niv Port (1 à 30)", default=def_port, required=True)
        self.pop_dispo = TextInput(label="Populations Disponibles", placeholder="Votre Population (chiffre)", default=def_pop, required=True)
        self.entrepot_capa = TextInput(label="Taille de l'Entrepôt", placeholder="Capacité max (max 30600)", default=def_entrepot, required=True)

        self.add_item(self.eurybie_niv)
        self.add_item(self.port_lvl)
        self.add_item(self.pop_dispo)
        self.add_item(self.entrepot_capa)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            eurybie = int(self.eurybie_niv.value)
            port = int(self.port_lvl.value)
            pop = int(self.pop_dispo.value)
            entrepot = int(self.entrepot_capa.value)
        except ValueError:
            await interaction.response.send_message("❌ Erreur : Veuillez entrer uniquement des chiffres valides.", ephemeral=True)
            return

        if not (0 <= eurybie <= 20):
            await interaction.response.send_message("❌ Erreur : Le niveau d'Eurybie doit être entre **0 et 20**.", ephemeral=True)
            return
        if not (1 <= port <= 30):
            await interaction.response.send_message("❌ Erreur : Le niveau du Port doit être entre **1 et 30**.", ephemeral=True)
            return
        if not (1 <= entrepot <= 30600):
            await interaction.response.send_message("❌ Erreur : La capacité de l'entrepôt doit être entre **1 et 30 600**.", ephemeral=True)
            return

        self.view_parent.data["eurybie_niv"] = eurybie
        self.view_parent.data["port_lvl"] = port
        self.view_parent.data["pop_dispo"] = pop
        self.view_parent.data["entrepot_capa"] = entrepot

        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


class ModalEurybieBonus(Modal, title="Configuration 2 : Bonus & Recherches"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent

        def_cn = str(view_parent.data["constructeur_naval"]) if view_parent.data["constructeur_naval"] is not None else ""
        def_math = str(view_parent.data["mathematiques"]) if view_parent.data["mathematiques"] is not None else ""
        def_appel = str(view_parent.data["appel_mer"]) if view_parent.data["appel_mer"] is not None else ""
        def_recr = str(view_parent.data["bonus_recrutement"]) if view_parent.data["bonus_recrutement"] is not None else ""
        def_grand = str(view_parent.data["grand_armement"]) if view_parent.data["grand_armement"] is not None else ""

        self.constructeur_naval = TextInput(label="Constructeur Naval", placeholder="Oui / Non", default=def_cn, required=True)
        self.mathematiques = TextInput(label="Mathématique", placeholder="Oui / Non", default=def_math, required=True)
        self.appel_mer = TextInput(label="Sort Appel de la mer", placeholder="Oui / Non", default=def_appel, required=True)
        self.bonus_recrutement = TextInput(label="Sort Recrutement Accéléré", placeholder="Le % de votre sort", default=def_recr, required=True)
        self.grand_armement = TextInput(label="Grand Armement", placeholder="Oui / Non", default=def_grand, required=True)

        self.add_item(self.constructeur_naval)
        self.add_item(self.mathematiques)
        self.add_item(self.appel_mer)
        self.add_item(self.bonus_recrutement)
        self.add_item(self.grand_armement)

    async def on_submit(self, interaction: discord.Interaction):
        cn = self.constructeur_naval.value.strip().lower()
        maths = self.mathematiques.value.strip().lower()
        appel = self.appel_mer.value.strip().lower()
        grand = self.grand_armement.value.strip().lower()

        valeurs_autorisees = ["oui", "non", "o", "n", "yes", "no", "y"]
        if cn not in valeurs_autorisees or maths not in valeurs_autorisees or appel not in valeurs_autorisees or grand not in valeurs_autorisees:
            await interaction.response.send_message("❌ Erreur : Répondez par **Oui** ou **Non**.", ephemeral=True)
            return

        self.view_parent.data["constructeur_naval"] = self.constructeur_naval.value.strip()
        self.view_parent.data["mathematiques"] = self.mathematiques.value.strip()
        self.view_parent.data["appel_mer"] = self.appel_mer.value.strip()
        self.view_parent.data["grand_armement"] = self.grand_armement.value.strip()

        try:
            self.view_parent.data["bonus_recrutement"] = float(self.bonus_recrutement.value)
        except ValueError:
            self.view_parent.data["bonus_recrutement"] = 0.0

        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


# ==============================================================================
# 4. VUES INTERACTIVES
# ==============================================================================

class AristoteView(View):
    def __init__(self, author):
        super().__init__(timeout=300)
        self.author = author
        self.data = {
            "aristote_niv": None, "port_lvl": None, "pop_dispo": None, "entrepot_capa": None,
            "constructeur_naval": "", "mathematiques": "", "appel_mer": "",
            "bonus_recrutement": "", "grand_armement": ""
        }

    def calculer_resultats(self) -> dict:
        if self.data["pop_dispo"] is None or self.data["port_lvl"] is None or self.data["aristote_niv"] is None or self.data["entrepot_capa"] is None:
            return {"nb_bateaux": 0, "bois": 0, "pierre": 0, "argent": 0, "temps_str": "0m 0s", "or_detail_str": "0 Or", "max_entrepot": 0, "files_str": "0"}

        pop = self.data["pop_dispo"]
        port_lvl = max(1, min(30, self.data["port_lvl"]))
        niv_aristote = self.data["aristote_niv"]
        entrepot_capa = max(1, min(30600, self.data["entrepot_capa"]))

        nb_bateaux = math.floor(pop / BF_POP)

        facteur_hero = 1.0 - ((22 + (min(20, max(1, niv_aristote)) - 1) * 2) / 100.0) if niv_aristote >= 1 else 1.0

        facteur_ressources = facteur_hero
        if str(self.data["mathematiques"]).lower() in ["oui", "o", "yes", "y"]:
            facteur_ressources *= 0.9

        cost_bois = BF_BOIS * facteur_ressources
        cost_pierre = BF_PIERRE * facteur_ressources
        cost_argent = BF_ARGENT * facteur_ressources

        bois_total = nb_bateaux * cost_bois
        pierre_total = nb_bateaux * cost_pierre
        argent_total = nb_bateaux * cost_argent

        # Max bateaux par entrepôt plein
        max_b_bois = math.floor(entrepot_capa / cost_bois) if cost_bois > 0 else 0
        max_b_pierre = math.floor(entrepot_capa / cost_pierre) if cost_pierre > 0 else 0
        max_b_argent = math.floor(entrepot_capa / cost_argent) if cost_argent > 0 else 0
        max_entrepot = min(max_b_bois, max_b_pierre, max_b_argent)

        # Calcul du temps par unité
        facteur_port = 1.05 ** (port_lvl - 1)
        temps_unit_sec = (BF_TEMPS_BASE * facteur_hero) / (VITESSE_MONDE * facteur_port)

        if str(self.data["constructeur_naval"]).lower() in ["oui", "o", "yes", "y"]:
            temps_unit_sec *= 0.9
        if str(self.data["appel_mer"]).lower() in ["oui", "o", "yes", "y"]:
            temps_unit_sec *= 0.5
        if str(self.data["grand_armement"]).lower() in ["oui", "o", "yes", "y"]:
            temps_unit_sec *= 0.5

        try:
            bonus_rec = float(self.data["bonus_recrutement"])
        except (ValueError, TypeError):
            bonus_rec = 0.0

        if bonus_rec > 0:
            temps_unit_sec = temps_unit_sec / (1.0 + (bonus_rec / 100.0))

        # Découpage des files et calcul d'Or PAR FILE
        or_total = 0
        or_detail_str = "0 Or"

        if max_entrepot > 0 and nb_bateaux > 0:
            nb_full = nb_bateaux // max_entrepot
            reste = nb_bateaux % max_entrepot
            total_files = nb_full + (1 if reste > 0 else 0)

            if reste > 0 and nb_full > 0:
                files_str = f"{total_files} file(s) ({nb_full}x {max_entrepot} BF + 1x {reste} BF)"
            elif nb_full > 0:
                files_str = f"{nb_full} file(s) ({nb_full}x {max_entrepot} BF)"
            else:
                files_str = f"1 file ({reste} BF)"

            # Calcul Or file complète
            temps_full_sec = temps_unit_sec * max_entrepot
            or_full = calculer_or_par_file(temps_full_sec)
            or_total += nb_full * or_full

            # Calcul Or file restante
            if reste > 0:
                temps_reste_sec = temps_unit_sec * reste
                or_reste = calculer_or_par_file(temps_reste_sec)
                or_total += or_reste

                if nb_full > 0:
                    or_detail_str = f"~{or_total} Or ({nb_full}x {or_full} Or + 1x {or_reste} Or)"
                else:
                    or_detail_str = f"~{or_total} Or ({or_reste} Or)"
            else:
                or_detail_str = f"~{or_total} Or ({nb_full}x {or_full} Or)"
        else:
            files_str = "0"

        temps_total_sec = temps_unit_sec * nb_bateaux
        heures, rest = divmod(int(temps_total_sec), 3600)
        minutes, secondes = divmod(rest, 60)
        temps_formate = f"{heures}h {minutes}m {secondes}s" if heures > 0 else f"{minutes}m {secondes}s"

        return {
            "nb_bateaux": nb_bateaux, "bois": int(bois_total), "pierre": int(pierre_total), 
            "argent": int(argent_total), "temps_str": temps_formate, "or_detail_str": or_detail_str,
            "max_entrepot": max_entrepot, "files_str": files_str
        }

    def generer_embed(self) -> discord.Embed:
        res = self.calculer_resultats()
        def emoji(val):
            return "✅" if str(val).lower() in ["oui", "o", "yes", "y"] else "❌" if val else "❌"

        embed = discord.Embed(
            title="SIMULATEUR DE PRODUCTION -\nBATEAU-FEU", 
            description="Veuillez renseigner vos informations via les boutons ci-dessous.", 
            color=discord.Color.from_rgb(41, 128, 185)
        )

        config_txt = (
            f"• **Niv Aristote :** `{self.data['aristote_niv'] if self.data['aristote_niv'] is not None else 'Non défini'}`\n"
            f"• **Niv Port :** `{self.data['port_lvl'] if self.data['port_lvl'] is not None else 'Non défini'}`\n"
            f"• **Population disponible :** `{self.data['pop_dispo'] if self.data['pop_dispo'] is not None else 'Non défini'}`\n"
            f"• **Taille de l'entrepôt :** `{self.data['entrepot_capa']:,}`\n" if self.data['entrepot_capa'] is not None else f"• **Taille de l'entrepôt :** `Non défini`\n"
        )
        config_txt += (
            f"• **Constructeur Naval :** {emoji(self.data['constructeur_naval'])}\n"
            f"• **Mathématique :** {emoji(self.data['mathematiques'])}\n"
            f"• **Sort Appel de la mer :** {emoji(self.data['appel_mer'])}\n"
            f"• **Recrutement Accéléré :** `{self.data['bonus_recrutement']}%`\n"
            f"• **Grand Armement :** {emoji(self.data['grand_armement'])}"
        )
        embed.add_field(name="Configuration", value=config_txt, inline=False)

        resultats_txt = (
            f"• **Bateaux-feux fabricables :** `{res['nb_bateaux']}`\n"
            f"• **BF par entrepôt plein :** `{res['max_entrepot']} BF`\n"
            f"• **Ordres à lancer :** `{res['files_str']}`\n"
            f"• **Bois nécessaire :** `{res['bois']:,}`\n"
            f"• **Pierre nécessaire :** `{res['pierre']:,}`\n"
            f"• **Argent nécessaire :** `{res['argent']:,}`\n"
            f"• **Temps total cumulé :** `{res['temps_str']}`\n"
            f"• **Coût total en Or :** `{res['or_detail_str']}`"
        )
        embed.add_field(name="Résultats des calculs", value=resultats_txt, inline=False)
        embed.set_thumbnail(url="https://cdn.discordapp.com/attachments/1539518086657605652/1539518112175497286/b49490599a56ca06edf6d66718d2a355.webp?ex=6a869b78&is=6a8549f8&hm=303ee4c71e75dd0bd80a34d970386f6107c5e8d27bac829d50b52100470b0b81&")
        embed.set_footer(text="Module Aristote • Grepolis fr184 (x3)")
        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user != self.author:
            await interaction.response.send_message("❌ Vous ne pouvez pas modifier cette configuration.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Configuration 1 (Ville & Héros)", style=discord.ButtonStyle.primary)
    async def btn_config1(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalAristotePrincipal(self))

    @discord.ui.button(label="Configuration 2 (Bonus & Recherches)", style=discord.ButtonStyle.secondary)
    async def btn_config2(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalAristoteBonus(self))


class DedaleView(View):
    def __init__(self, author):
        super().__init__(timeout=300)
        self.author = author
        self.data = {
            "dedale_niv": None, "port_lvl": None, "pop_dispo": None, "entrepot_capa": None,
            "constructeur_naval": "", "mathematiques": "", "appel_mer": "",
            "bonus_recrutement": "", "grand_armement": ""
        }

    def calculer_resultats(self) -> dict:
        if self.data["pop_dispo"] is None or self.data["port_lvl"] is None or self.data["dedale_niv"] is None or self.data["entrepot_capa"] is None:
            return {"nb_bateaux": 0, "bois": 0, "pierre": 0, "argent": 0, "temps_str": "0m 0s", "or_detail_str": "0 Or", "max_entrepot": 0, "files_str": "0"}

        pop = self.data["pop_dispo"]
        port_lvl = max(1, min(30, self.data["port_lvl"]))
        niv_dedale = self.data["dedale_niv"]
        entrepot_capa = max(1, min(30600, self.data["entrepot_capa"]))

        nb_bateaux = math.floor(pop / BIREME_POP)

        facteur_hero = 1.0 - ((22 + (min(20, max(1, niv_dedale)) - 1) * 2) / 100.0) if niv_dedale >= 1 else 1.0

        facteur_ressources = facteur_hero
        if str(self.data["mathematiques"]).lower() in ["oui", "o", "yes", "y"]:
            facteur_ressources *= 0.9

        cost_bois = BIREME_BOIS * facteur_ressources
        cost_pierre = BIREME_PIERRE * facteur_ressources
        cost_argent = BIREME_ARGENT * facteur_ressources

        bois_total = nb_bateaux * cost_bois
        pierre_total = nb_bateaux * cost_pierre
        argent_total = nb_bateaux * cost_argent

        max_b_bois = math.floor(entrepot_capa / cost_bois) if cost_bois > 0 else 0
        max_b_pierre = math.floor(entrepot_capa / cost_pierre) if cost_pierre > 0 else 0
        max_b_argent = math.floor(entrepot_capa / cost_argent) if cost_argent > 0 else 0
        max_entrepot = min(max_b_bois, max_b_pierre, max_b_argent)

        facteur_port = 1.05 ** (port_lvl - 1)
        temps_unit_sec = (BIREME_TEMPS_BASE * facteur_hero) / (VITESSE_MONDE * facteur_port)

        if str(self.data["constructeur_naval"]).lower() in ["oui", "o", "yes", "y"]:
            temps_unit_sec *= 0.9
        if str(self.data["appel_mer"]).lower() in ["oui", "o", "yes", "y"]:
            temps_unit_sec *= 0.5
        if str(self.data["grand_armement"]).lower() in ["oui", "o", "yes", "y"]:
            temps_unit_sec *= 0.5

        try:
            bonus_rec = float(self.data["bonus_recrutement"])
        except (ValueError, TypeError):
            bonus_rec = 0.0

        if bonus_rec > 0:
            temps_unit_sec = temps_unit_sec / (1.0 + (bonus_rec / 100.0))

        or_total = 0
        or_detail_str = "0 Or"

        if max_entrepot > 0 and nb_bateaux > 0:
            nb_full = nb_bateaux // max_entrepot
            reste = nb_bateaux % max_entrepot
            total_files = nb_full + (1 if reste > 0 else 0)

            if reste > 0 and nb_full > 0:
                files_str = f"{total_files} file(s) ({nb_full}x {max_entrepot} Birèmes + 1x {reste} Birèmes)"
            elif nb_full > 0:
                files_str = f"{nb_full} file(s) ({nb_full}x {max_entrepot} Birèmes)"
            else:
                files_str = f"1 file ({reste} Birèmes)"

            temps_full_sec = temps_unit_sec * max_entrepot
            or_full = calculer_or_par_file(temps_full_sec)
            or_total += nb_full * or_full

            if reste > 0:
                temps_reste_sec = temps_unit_sec * reste
                or_reste = calculer_or_par_file(temps_reste_sec)
                or_total += or_reste

                if nb_full > 0:
                    or_detail_str = f"~{or_total} Or ({nb_full}x {or_full} Or + 1x {or_reste} Or)"
                else:
                    or_detail_str = f"~{or_total} Or ({or_reste} Or)"
            else:
                or_detail_str = f"~{or_total} Or ({nb_full}x {or_full} Or)"
        else:
            files_str = "0"

        temps_total_sec = temps_unit_sec * nb_bateaux
        heures, rest = divmod(int(temps_total_sec), 3600)
        minutes, secondes = divmod(rest, 60)
        temps_formate = f"{heures}h {minutes}m {secondes}s" if heures > 0 else f"{minutes}m {secondes}s"

        return {
            "nb_bateaux": nb_bateaux, "bois": int(bois_total), "pierre": int(pierre_total), 
            "argent": int(argent_total), "temps_str": temps_formate, "or_detail_str": or_detail_str,
            "max_entrepot": max_entrepot, "files_str": files_str
        }

    def generer_embed(self) -> discord.Embed:
        res = self.calculer_resultats()
        def emoji(val):
            return "✅" if str(val).lower() in ["oui", "o", "yes", "y"] else "❌" if val else "❌"

        embed = discord.Embed(
            title="SIMULATEUR DE PRODUCTION -\nBIRÈME", 
            description="Veuillez renseigner vos informations via les boutons ci-dessous.", 
            color=discord.Color.from_rgb(41, 128, 185)
        )

        config_txt = (
            f"• **Niv Dédale :** `{self.data['dedale_niv'] if self.data['dedale_niv'] is not None else 'Non défini'}`\n"
            f"• **Niv Port :** `{self.data['port_lvl'] if self.data['port_lvl'] is not None else 'Non défini'}`\n"
            f"• **Population disponible :** `{self.data['pop_dispo'] if self.data['pop_dispo'] is not None else 'Non défini'}`\n"
            f"• **Taille de l'entrepôt :** `{self.data['entrepot_capa']:,}`\n" if self.data['entrepot_capa'] is not None else f"• **Taille de l'entrepôt :** `Non défini`\n"
        )
        config_txt += (
            f"• **Constructeur Naval :** {emoji(self.data['constructeur_naval'])}\n"
            f"• **Mathématique :** {emoji(self.data['mathematiques'])}\n"
            f"• **Sort Appel de la mer :** {emoji(self.data['appel_mer'])}\n"
            f"• **Recrutement Accéléré :** `{self.data['bonus_recrutement']}%`\n"
            f"• **Grand Armement :** {emoji(self.data['grand_armement'])}"
        )
        embed.add_field(name="Configuration", value=config_txt, inline=False)

        resultats_txt = (
            f"• **Birèmes fabricables :** `{res['nb_bateaux']}`\n"
            f"• **Birèmes par entrepôt plein :** `{res['max_entrepot']} Birèmes`\n"
            f"• **Ordres à lancer :** `{res['files_str']}`\n"
            f"• **Bois nécessaire :** `{res['bois']:,}`\n"
            f"• **Pierre nécessaire :** `{res['pierre']:,}`\n"
            f"• **Argent nécessaire :** `{res['argent']:,}`\n"
            f"• **Temps total cumulé :** `{res['temps_str']}`\n"
            f"• **Coût total en Or :** `{res['or_detail_str']}`"
        )
        embed.add_field(name="Résultats des calculs", value=resultats_txt, inline=False)
        embed.set_thumbnail(url="https://cdn.discordapp.com/attachments/1539518086657605652/1539522056176148500/2254d8294c63bcb9719ccc7e825fca1a.webp?ex=6a869f25&is=6a854da5&hm=2011fdabba64f336ac3258494fc5e02a2c07700dce186222e9dbd7aa81d9c7cd&")
        embed.set_footer(text="Module Dédale • Grepolis fr184 (x3)")
        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user != self.author:
            await interaction.response.send_message("❌ Vous ne pouvez pas modifier cette configuration.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Configuration 1 (Ville & Héros)", style=discord.ButtonStyle.primary)
    async def btn_config1(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalDedalePrincipal(self))

    @discord.ui.button(label="Configuration 2 (Bonus & Recherches)", style=discord.ButtonStyle.secondary)
    async def btn_config2(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalDedaleBonus(self))


class EurybieView(View):
    def __init__(self, author):
        super().__init__(timeout=300)
        self.author = author
        self.data = {
            "eurybie_niv": None, "port_lvl": None, "pop_dispo": None, "entrepot_capa": None,
            "constructeur_naval": "", "mathematiques": "", "appel_mer": "",
            "bonus_recrutement": "", "grand_armement": ""
        }

    def calculer_resultats(self) -> dict:
        if self.data["pop_dispo"] is None or self.data["port_lvl"] is None or self.data["eurybie_niv"] is None or self.data["entrepot_capa"] is None:
            return {"nb_bateaux": 0, "bois": 0, "pierre": 0, "argent": 0, "temps_str": "0m 0s", "or_detail_str": "0 Or", "max_entrepot": 0, "files_str": "0"}

        pop = self.data["pop_dispo"]
        port_lvl = max(1, min(30, self.data["port_lvl"]))
        niv_eurybie = self.data["eurybie_niv"]
        entrepot_capa = max(1, min(30600, self.data["entrepot_capa"]))

        nb_bateaux = math.floor(pop / TRIERE_POP)

        facteur_hero = 1.0 - ((22 + (min(20, max(1, niv_eurybie)) - 1) * 2) / 100.0) if niv_eurybie >= 1 else 1.0

        facteur_ressources = facteur_hero
        if str(self.data["mathematiques"]).lower() in ["oui", "o", "yes", "y"]:
            facteur_ressources *= 0.9

        cost_bois = TRIERE_BOIS * facteur_ressources
        cost_pierre = TRIERE_PIERRE * facteur_ressources
        cost_argent = TRIERE_ARGENT * facteur_ressources

        bois_total = nb_bateaux * cost_bois
        pierre_total = nb_bateaux * cost_pierre
        argent_total = nb_bateaux * cost_argent

        max_b_bois = math.floor(entrepot_capa / cost_bois) if cost_bois > 0 else 0
        max_b_pierre = math.floor(entrepot_capa / cost_pierre) if cost_pierre > 0 else 0
        max_b_argent = math.floor(entrepot_capa / cost_argent) if cost_argent > 0 else 0
        max_entrepot = min(max_b_bois, max_b_pierre, max_b_argent)

        facteur_port = 1.05 ** (port_lvl - 1)
        temps_unit_sec = (TRIERE_TEMPS_BASE * facteur_hero) / (VITESSE_MONDE * facteur_port)

        if str(self.data["constructeur_naval"]).lower() in ["oui", "o", "yes", "y"]:
            temps_unit_sec *= 0.9
        if str(self.data["appel_mer"]).lower() in ["oui", "o", "yes", "y"]:
            temps_unit_sec *= 0.5
        if str(self.data["grand_armement"]).lower() in ["oui", "o", "yes", "y"]:
            temps_unit_sec *= 0.5

        try:
            bonus_rec = float(self.data["bonus_recrutement"])
        except (ValueError, TypeError):
            bonus_rec = 0.0

        if bonus_rec > 0:
            temps_unit_sec = temps_unit_sec / (1.0 + (bonus_rec / 100.0))

        or_total = 0
        or_detail_str = "0 Or"

        if max_entrepot > 0 and nb_bateaux > 0:
            nb_full = nb_bateaux // max_entrepot
            reste = nb_bateaux % max_entrepot
            total_files = nb_full + (1 if reste > 0 else 0)

            if reste > 0 and nb_full > 0:
                files_str = f"{total_files} file(s) ({nb_full}x {max_entrepot} Trières + 1x {reste} Trières)"
            elif nb_full > 0:
                files_str = f"{nb_full} file(s) ({nb_full}x {max_entrepot} Trières)"
            else:
                files_str = f"1 file ({reste} Trières)"

            temps_full_sec = temps_unit_sec * max_entrepot
            or_full = calculer_or_par_file(temps_full_sec)
            or_total += nb_full * or_full

            if reste > 0:
                temps_reste_sec = temps_unit_sec * reste
                or_reste = calculer_or_par_file(temps_reste_sec)
                or_total += or_reste

                if nb_full > 0:
                    or_detail_str = f"~{or_total} Or ({nb_full}x {or_full} Or + 1x {or_reste} Or)"
                else:
                    or_detail_str = f"~{or_total} Or ({or_reste} Or)"
            else:
                or_detail_str = f"~{or_total} Or ({nb_full}x {or_full} Or)"
        else:
            files_str = "0"

        temps_total_sec = temps_unit_sec * nb_bateaux
        heures, rest = divmod(int(temps_total_sec), 3600)
        minutes, secondes = divmod(rest, 60)
        temps_formate = f"{heures}h {minutes}m {secondes}s" if heures > 0 else f"{minutes}m {secondes}s"

        return {
            "nb_bateaux": nb_bateaux, "bois": int(bois_total), "pierre": int(pierre_total), 
            "argent": int(argent_total), "temps_str": temps_formate, "or_detail_str": or_detail_str,
            "max_entrepot": max_entrepot, "files_str": files_str
        }

    def generer_embed(self) -> discord.Embed:
        res = self.calculer_resultats()
        def emoji(val):
            return "✅" if str(val).lower() in ["oui", "o", "yes", "y"] else "❌" if val else "❌"

        embed = discord.Embed(
            title="SIMULATEUR DE PRODUCTION -\nTRIÈRE", 
            description="Veuillez renseigner vos informations via les boutons ci-dessous.", 
            color=discord.Color.from_rgb(41, 128, 185)
        )

        config_txt = (
            f"• **Niv Eurybie :** `{self.data['eurybie_niv'] if self.data['eurybie_niv'] is not None else 'Non défini'}`\n"
            f"• **Niv Port :** `{self.data['port_lvl'] if self.data['port_lvl'] is not None else 'Non défini'}`\n"
            f"• **Population disponible :** `{self.data['pop_dispo'] if self.data['pop_dispo'] is not None else 'Non défini'}`\n"
            f"• **Taille de l'entrepôt :** `{self.data['entrepot_capa']:,}`\n" if self.data['entrepot_capa'] is not None else f"• **Taille de l'entrepôt :** `Non défini`\n"
        )
        config_txt += (
            f"• **Constructeur Naval :** {emoji(self.data['constructeur_naval'])}\n"
            f"• **Mathématique :** {emoji(self.data['mathematiques'])}\n"
            f"• **Sort Appel de la mer :** {emoji(self.data['appel_mer'])}\n"
            f"• **Recrutement Accéléré :** `{self.data['bonus_recrutement']}%`\n"
            f"• **Grand Armement :** {emoji(self.data['grand_armement'])}"
        )
        embed.add_field(name="Configuration", value=config_txt, inline=False)

        resultats_txt = (
            f"• **Trières fabricables :** `{res['nb_bateaux']}`\n"
            f"• **Trières par entrepôt plein :** `{res['max_entrepot']} Trières`\n"
            f"• **Ordres à lancer :** `{res['files_str']}`\n"
            f"• **Bois nécessaire :** `{res['bois']:,}`\n"
            f"• **Pierre nécessaire :** `{res['pierre']:,}`\n"
            f"• **Argent nécessaire :** `{res['argent']:,}`\n"
            f"• **Temps total cumulé :** `{res['temps_str']}`\n"
            f"• **Coût total en Or :** `{res['or_detail_str']}`"
        )
        embed.add_field(name="Résultats des calculs", value=resultats_txt, inline=False)
        embed.set_thumbnail(url="https://cdn.discordapp.com/attachments/1539518086657605652/1539522069526749238/a50cdb506d0946551007ffa0022f80c8.webp?ex=6a869f28&is=6a854da8&hm=b8a27057d554fea3a566738074b33ed4fd74d3dbba3d691dc1b234893881251f&")
        embed.set_footer(text="Module Eurybie • Grepolis fr184 (x3)")
        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user != self.author:
            await interaction.response.send_message("❌ Vous ne pouvez pas modifier cette configuration.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Configuration 1 (Ville & Héros)", style=discord.ButtonStyle.primary)
    async def btn_config1(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalEurybiePrincipal(self))

    @discord.ui.button(label="Configuration 2 (Bonus & Recherches)", style=discord.ButtonStyle.secondary)
    async def btn_config2(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalEurybieBonus(self))


# ==============================================================================
# 5. COG DISCORD (Commandes /aristote, /dedale et /eurybie)
# ==============================================================================

class ProdCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="aristote", description="Calculer la production de bateaux-feux avec le héros Aristote")
    async def aristote(self, interaction: discord.Interaction):
        view = AristoteView(interaction.user)
        await interaction.response.send_message(embed=view.generer_embed(), view=view)

    @app_commands.command(name="dedale", description="Calculer la production de birèmes avec le héros Dédale")
    async def dedale(self, interaction: discord.Interaction):
        view = DedaleView(interaction.user)
        await interaction.response.send_message(embed=view.generer_embed(), view=view)

    @app_commands.command(name="eurybie", description="Calculer la production de trières avec le héros Eurybie")
    async def eurybie(self, interaction: discord.Interaction):
        view = EurybieView(interaction.user)
        await interaction.response.send_message(embed=view.generer_embed(), view=view)


async def setup(bot):
    await bot.add_cog(ProdCog(bot))
