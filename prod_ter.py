import math
import discord
from discord import app_commands
from discord.ext import commands
from discord.ui import View, Button, Modal, TextInput, Select

# ==============================================================================
# DONNÉES DE CONFIGURATION GÉNÉRALES ET PAR UNITÉ
# ==============================================================================
VITESSE_MONDE = 3.0  # Monde x3
IMAGE_URL_FERKYON = "https://cdn.discordapp.com/attachments/1539518086657605652/1539522075654492220/b894d33fd925b1763543415931f339b1.webp?ex=6a869f29&is=6a854da9&hm=45d0983acd5a27b148d6ed240c31ad74d1c1e30f9c43d6e2f0d2453a0c7e3004&"

# Base des données pour les unités terrestres (classiques et mythiques de caserne)
UNITES_TERRESTRES = {
    # Unités terrestres classiques
    "Combattant à l'épée": {"bois": 95, "pierre": 0, "argent": 85, "pop": 1, "temps": 324, "faveur": 0},
    "Frondeur": {"bois": 55, "pierre": 100, "argent": 40, "pop": 1, "temps": 450, "faveur": 0},
    "Archer": {"bois": 75, "pierre": 0, "argent": 100, "pop": 1, "temps": 450, "faveur": 0},
    "Hoplite": {"bois": 0, "pierre": 75, "argent": 150, "pop": 1, "temps": 540, "faveur": 0},
    "Cavalier": {"bois": 240, "pierre": 120, "argent": 360, "pop": 3, "temps": 1800, "faveur": 0},
    "Char": {"bois": 440, "pierre": 440, "argent": 320, "pop": 4, "temps": 3600, "faveur": 0},
    "Catapulte": {"bois": 1200, "pierre": 1200, "argent": 800, "pop": 15, "temps": 9000, "faveur": 0},
    # Unités divines & mythiques de caserne
    "Envoyé Divin": {"bois": 0, "pierre": 0, "argent": 0, "pop": 3, "temps": 900, "faveur": 12},
    "Minotaure": {"bois": 1400, "pierre": 600, "argent": 3100, "pop": 30, "temps": 7200, "faveur": 180},
    "Manticore": {"bois": 4400, "pierre": 3000, "argent": 3400, "pop": 45, "temps": 14400, "faveur": 270},
    "Cyclope": {"bois": 2000, "pierre": 4200, "argent": 3400, "pop": 30, "temps": 10800, "faveur": 240},
    "Centaure": {"bois": 1700, "pierre": 1000, "argent": 1500, "pop": 12, "temps": 3600, "faveur": 70},
    "Pégase": {"bois": 2800, "pierre": 3600, "argent": 800, "pop": 20, "temps": 5400, "faveur": 120},
    "Méduse": {"bois": 1600, "pierre": 1200, "argent": 2200, "pop": 18, "temps": 5400, "faveur": 110},
    "Cerbère": {"bois": 1250, "pierre": 1500, "argent": 3000, "pop": 30, "temps": 9000, "faveur": 180},
    "Érinye": {"bois": 2500, "pierre": 2200, "argent": 4100, "pop": 55, "temps": 18000, "faveur": 330},
    "Griffon": {"bois": 2200, "pierre": 3800, "argent": 2000, "pop": 30, "temps": 9000, "faveur": 230},
    "Sanglier de Calydon": {"bois": 1200, "pierre": 1000, "argent": 2600, "pop": 20, "temps": 5400, "faveur": 120},
    "Satyre": {"bois": 1800, "pierre": 2200, "argent": 1400, "pop": 16, "temps": 4500, "faveur": 95},
    "Spartoï": {"bois": 1200, "pierre": 2100, "argent": 1800, "pop": 15, "temps": 4500, "faveur": 60},
    "Ladon": {"bois": 4500, "pierre": 4200, "argent": 5000, "pop": 60, "temps": 21600, "faveur": 490},
}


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
# MODALS DE CONFIGURATION FERKYON
# ==============================================================================

class ModalFerkyonPrincipal(Modal, title="Configuration 1 : Ville & Héros"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent
        def_ferkyon = str(view_parent.data["ferkyon_niv"]) if view_parent.data["ferkyon_niv"] is not None else ""
        def_caserne = str(view_parent.data["caserne_lvl"]) if view_parent.data["caserne_lvl"] is not None else ""
        def_pop = str(view_parent.data["pop_dispo"]) if view_parent.data["pop_dispo"] is not None else ""
        def_entrepot = str(view_parent.data["entrepot_capa"]) if view_parent.data["entrepot_capa"] is not None else ""

        self.ferkyon_niv = TextInput(label="Niv Ferkyon", placeholder="0 à 20", default=def_ferkyon, required=True)
        self.caserne_lvl = TextInput(label="Niv Caserne", placeholder="1 à 30", default=def_caserne, required=True)
        self.pop_dispo = TextInput(label="Population Disponible", placeholder="Ex: 2400", default=def_pop, required=True)
        self.entrepot_capa = TextInput(label="Taille de l'Entrepôt", placeholder="Capacité max (max 30600)", default=def_entrepot, required=True)

        self.add_item(self.ferkyon_niv)
        self.add_item(self.caserne_lvl)
        self.add_item(self.pop_dispo)
        self.add_item(self.entrepot_capa)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            ferkyon = int(self.ferkyon_niv.value)
            caserne = int(self.caserne_lvl.value)
            pop = int(self.pop_dispo.value)
            entrepot = int(self.entrepot_capa.value)
        except ValueError:
            await interaction.response.send_message("❌ Erreur : Veuillez entrer uniquement des chiffres valides.", ephemeral=True)
            return

        if not (0 <= ferkyon <= 20) or not (1 <= caserne <= 30) or not (1 <= entrepot <= 30600):
            await interaction.response.send_message("❌ Erreur : Valeurs hors limites.", ephemeral=True)
            return

        self.view_parent.data["ferkyon_niv"] = ferkyon
        self.view_parent.data["caserne_lvl"] = caserne
        self.view_parent.data["pop_dispo"] = pop
        self.view_parent.data["entrepot_capa"] = entrepot
        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


class ModalFerkyonRecherches(Modal, title="Configuration 2 : Recherches"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent
        def_instructeur = str(view_parent.data["instructeur"]) if view_parent.data["instructeur"] not in [None, "Non"] else ""
        def_conscription = str(view_parent.data["conscription"]) if view_parent.data["conscription"] not in [None, "Non"] else ""

        self.instructeur = TextInput(label="Recherche Instructeur", placeholder="Oui / Non", default=def_instructeur, required=True)
        self.conscription = TextInput(label="Recherche Conscription", placeholder="Oui / Non", default=def_conscription, required=True)

        self.add_item(self.instructeur)
        self.add_item(self.conscription)

    async def on_submit(self, interaction: discord.Interaction):
        instructeur = self.instructeur.value.strip().lower()
        conscription = self.conscription.value.strip().lower()
        if instructeur not in ["oui", "non", "o", "n", "yes", "no", "y"] or conscription not in ["oui", "non", "o", "n", "yes", "no", "y"]:
            await interaction.response.send_message("❌ Erreur : Répondez par Oui ou Non.", ephemeral=True)
            return

        self.view_parent.data["instructeur"] = self.instructeur.value.strip()
        self.view_parent.data["conscription"] = self.conscription.value.strip()
        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


class ModalFerkyonBonus(Modal, title="Configuration 3 : Bonus & Sorts"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent
        def_naissances = str(view_parent.data["augmentation_naissances"]) if view_parent.data["augmentation_naissances"] not in [None, "Non"] else ""
        def_spartiate = str(view_parent.data["entrainement_spartiate"]) if view_parent.data["entrainement_spartiate"] not in [None, "Non"] else ""
        def_fureur = str(view_parent.data["fureur"]) if view_parent.data["fureur"] not in [None, 0] else ""
        def_recr = str(view_parent.data["bonus_recrutement"]) if view_parent.data["bonus_recrutement"] not in [None, 0.0] else ""
        def_grand_armement = str(view_parent.data["grand_armement"]) if view_parent.data["grand_armement"] not in [None, "Non"] else ""

        self.augmentation_naissances = TextInput(label="Augmentation des Naissances", placeholder="Oui / Non", default=def_naissances, required=True)
        self.entrainement_spartiate = TextInput(label="Entraînement de Spartiate", placeholder="Oui / Non", default=def_spartiate, required=True)
        self.fureur = TextInput(label="Fureurs en stock", placeholder="Ex: 357", default=def_fureur, required=True)
        self.bonus_recrutement = TextInput(label="Recrutement Accéléré", placeholder="Le % de votre sort", default=def_recr, required=True)
        self.grand_armement = TextInput(label="Grand Armement", placeholder="Oui / Non", default=def_grand_armement, required=True)

        self.add_item(self.augmentation_naissances)
        self.add_item(self.entrainement_spartiate)
        self.add_item(self.fureur)
        self.add_item(self.bonus_recrutement)
        self.add_item(self.grand_armement)

    async def on_submit(self, interaction: discord.Interaction):
        self.view_parent.data["augmentation_naissances"] = self.augmentation_naissances.value.strip()
        self.view_parent.data["entrainement_spartiate"] = self.entrainement_spartiate.value.strip()
        self.view_parent.data["grand_armement"] = self.grand_armement.value.strip()
        try:
            self.view_parent.data["fureur"] = int(self.fureur.value)
        except ValueError:
            self.view_parent.data["fureur"] = 0
        try:
            self.view_parent.data["bonus_recrutement"] = float(self.bonus_recrutement.value)
        except ValueError:
            self.view_parent.data["bonus_recrutement"] = 0.0

        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


# ==============================================================================
# MENU DÉROULANT DE SÉLECTION D'UNITÉ
# ==============================================================================

class SelectUniteTerrestre(Select):
    def __init__(self, view_parent):
        options = [
            discord.SelectOption(label=u, value=u, default=(u == view_parent.data["unite_nom"]))
            for u in UNITES_TERRESTRES.keys()
        ]
        super().__init__(placeholder="Choisissez l'unité terrestre...", min_values=1, max_values=1, options=options)
        self.view_parent = view_parent

    async def callback(self, interaction: discord.Interaction):
        self.view_parent.data["unite_nom"] = self.values[0]
        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


# ==============================================================================
# VUE PRINCIPALE FERKYON
# ==============================================================================

class FerkyonView(View):
    def __init__(self, author):
        super().__init__(timeout=300)
        self.author = author
        self.data = {
            "unite_nom": "Combattant à l'épée",
            "ferkyon_niv": None, "caserne_lvl": None, "pop_dispo": None, "entrepot_capa": None,
            "instructeur": "Non", "conscription": "Non", "grand_armement": "Non",
            "augmentation_naissances": "Non", "entrainement_spartiate": "Non", 
            "fureur": 0, "bonus_recrutement": 0.0
        }
        self.add_item(SelectUniteTerrestre(self))

    def calculer_resultats(self) -> dict:
        if self.data["pop_dispo"] is None or self.data["caserne_lvl"] is None or self.data["ferkyon_niv"] is None or self.data["entrepot_capa"] is None:
            return {
                "nb_unites": 0, "bois": 0, "pierre": 0, "argent": 0, "faveur": 0, "recharges_faveur": 0,
                "temps_str": "0m 0s", "or_detail_str": "0 Or", "max_par_ordre": 0, "files_str": "0", "reduction_pct": 0.0
            }

        unite_info = UNITES_TERRESTRES[self.data["unite_nom"]]
        pop_unite = unite_info["pop"]
        cost_faveur = unite_info.get("faveur", 0)
        pop = self.data["pop_dispo"]
        caserne_lvl = max(1, min(30, self.data["caserne_lvl"]))
        niv_ferkyon = self.data["ferkyon_niv"]
        entrepot_capa = max(1, min(30600, self.data["entrepot_capa"]))
        
        nb_unites = math.floor(pop / pop_unite)

        cost_bois = unite_info["bois"]
        cost_pierre = unite_info["pierre"]
        cost_argent = unite_info["argent"]

        bois_total = nb_unites * cost_bois
        pierre_total = nb_unites * cost_pierre
        argent_total = nb_unites * cost_argent
        faveur_total = nb_unites * cost_faveur

        # Limite par ordre en fonction des ressources dans l'entrepôt ET des 500 faveurs max
        max_u_bois = math.floor(entrepot_capa / cost_bois) if cost_bois > 0 else float('inf')
        max_u_pierre = math.floor(entrepot_capa / cost_pierre) if cost_pierre > 0 else float('inf')
        max_u_argent = math.floor(entrepot_capa / cost_argent) if cost_argent > 0 else float('inf')
        max_u_faveur = math.floor(500 / cost_faveur) if cost_faveur > 0 else float('inf')

        max_par_ordre = min(max_u_bois, max_u_pierre, max_u_argent, max_u_faveur)
        if max_par_ordre == float('inf'):
            max_par_ordre = nb_unites

        # Réduction du temps de recrutement Ferkyon (16,5 % niv 1 -> 45 % niv 20)
        pourcentage_reduction_temps = 0.0 if niv_ferkyon == 0 else (16.5 + (1.5 * (niv_ferkyon - 1)))
        facteur_temps_hero = 1.0 - (pourcentage_reduction_temps / 100.0)

        temps_unit_sec = unite_info["temps"] * facteur_temps_hero
        facteur_caserne = 1.25 ** (caserne_lvl - 1)
        temps_final_par_unite_sec = temps_unit_sec / (VITESSE_MONDE * facteur_caserne)

        if str(self.data["instructeur"]).lower() in ["oui", "o", "yes", "y"]:
            temps_final_par_unite_sec *= 0.9
        if str(self.data["conscription"]).lower() in ["oui", "o", "yes", "y"]:
            temps_final_par_unite_sec *= 0.9
        if str(self.data["grand_armement"]).lower() in ["oui", "o", "yes", "y"]:
            temps_final_par_unite_sec *= 0.9
        if str(self.data["augmentation_naissances"]).lower() in ["oui", "o", "yes", "y"]:
            temps_final_par_unite_sec *= 0.5
        if str(self.data["entrainement_spartiate"]).lower() in ["oui", "o", "yes", "y"]:
            fureur_val = self.data.get("fureur", 0)
            facteur_spartiate = 1.0 - ((70 + (fureur_val // 100)) / 100.0)
            temps_final_par_unite_sec *= max(0.0, facteur_spartiate)

        try:
            bonus_rec = float(self.data["bonus_recrutement"])
        except (ValueError, TypeError):
            bonus_rec = 0.0

        if bonus_rec > 0:
            temps_final_par_unite_sec /= (1.0 + (bonus_rec / 100.0))

        or_total = 0
        or_detail_str = "0 Or"

        if max_par_ordre > 0 and nb_unites > 0:
            nb_full = nb_unites // max_par_ordre
            reste = nb_unites % max_par_ordre
            total_files = nb_full + (1 if reste > 0 else 0)
            nom_u = self.data["unite_nom"]

            files_str = f"{total_files} file(s) ({nb_full}x {max_par_ordre} {nom_u} + 1x {reste} {nom_u})" if (reste > 0 and nb_full > 0) else (f"{nb_full} file(s) ({nb_full}x {max_par_ordre} {nom_u})" if nb_full > 0 else f"1 file ({reste} {nom_u})")

            or_full = calculer_or_par_file(temps_final_par_unite_sec * max_par_ordre)
            or_total += nb_full * or_full

            if reste > 0:
                or_reste = calculer_or_par_file(temps_final_par_unite_sec * reste)
                or_total += or_reste
                or_detail_str = f"~{or_total} Or ({nb_full}x {or_full} Or + 1x {or_reste} Or)" if nb_full > 0 else f"~{or_total} Or ({or_reste} Or)"
            else:
                or_detail_str = f"~{or_total} Or ({nb_full}x {or_full} Or)"
        else:
            files_str = "0"

        temps_total_sec = temps_final_par_unite_sec * nb_unites
        heures, rest = divmod(int(temps_total_sec), 3600)
        minutes, secondes = divmod(rest, 60)
        temps_formate = f"{heures}h {minutes}m {secondes}s" if heures > 0 else f"{minutes}m {secondes}s"

        recharges_faveur = math.ceil(faveur_total / 500) if faveur_total > 0 else 0

        return {
            "nb_unites": nb_unites, "bois": int(bois_total), "pierre": int(pierre_total), 
            "argent": int(argent_total), "faveur": int(faveur_total), "recharges_faveur": recharges_faveur,
            "temps_str": temps_formate, "or_detail_str": or_detail_str, 
            "max_par_ordre": int(max_par_ordre), "files_str": files_str,
            "reduction_pct": pourcentage_reduction_temps
        }

    def generer_embed(self) -> discord.Embed:
        res = self.calculer_resultats()
        def emoji(val): return "✅" if str(val).lower() in ["oui", "o", "yes", "y"] else "❌"

        embed = discord.Embed(
            title=f"SIMULATEUR FERKYON -\n{self.data['unite_nom'].upper()}", 
            description="Sélectionnez l'unité et renseignez vos paramètres.", 
            color=discord.Color.from_rgb(192, 57, 43)
        )
        embed.set_thumbnail(url=IMAGE_URL_FERKYON)
        
        config_txt = (
            f"• **Unité choisie :** `{self.data['unite_nom']}`\n"
            f"• **Niv Ferkyon :** `{self.data['ferkyon_niv'] if self.data['ferkyon_niv'] is not None else 'Non défini'}` (`-{res['reduction_pct']}%` temps)\n"
            f"• **Niv Caserne :** `{self.data['caserne_lvl'] if self.data['caserne_lvl'] is not None else 'Non défini'}`\n"
            f"• **Population disponible :** `{self.data['pop_dispo'] if self.data['pop_dispo'] is not None else 'Non défini'}`\n"
            f"• **Taille de l'entrepôt :** `{self.data['entrepot_capa']:,}`\n" if self.data['entrepot_capa'] is not None else f"• **Taille de l'entrepôt :** `Non défini`\n"
        )
        config_txt += (
            f"• **Instructeur :** {emoji(self.data['instructeur'])}\n"
            f"• **Conscription :** {emoji(self.data['conscription'])}\n"
            f"• **Sort Augmentation des Naissances :** {emoji(self.data['augmentation_naissances'])}\n"
            f"• **Sort Entraînement Spartiate :** {emoji(self.data['entrainement_spartiate'])}\n"
            f"• **Fureur :** `{self.data['fureur']}`\n"
            f"• **Recrutement Accéléré :** `{self.data['bonus_recrutement']}%`\n"
            f"• **Grand Armement :** {emoji(self.data['grand_armement'])}"
        )
        embed.add_field(name="Configuration", value=config_txt, inline=False)

        resultats_txt = (
            f"• **Unités fabricables :** `{res['nb_unites']}`\n"
            f"• **Max unités par ordre :** `{res['max_par_ordre']}` *(limite entrepôt / 500 faveurs)*\n"
            f"• **Ordres à lancer :** `{res['files_str']}`\n"
            f"• **Bois nécessaire :** `{res['bois']:,}`\n"
            f"• **Pierre nécessaire :** `{res['pierre']:,}`\n"
            f"• **Argent nécessaire :** `{res['argent']:,}`\n"
        )
        if res['faveur'] > 0:
            resultats_txt += f"• **Faveur divine nécessaire :** `{res['faveur']:,}` *({res['recharges_faveur']} recharge(s) de 500 max)*\n"

        resultats_txt += (
            f"• **Temps total cumulé :** `{res['temps_str']}`\n"
            f"• **Coût total en Or :** `{res['or_detail_str']}`"
        )
        embed.add_field(name="Résultats des calculs", value=resultats_txt, inline=False)
        embed.set_footer(text="Module Ferkyon • Grepolis fr184 (x3)")
        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user != self.author:
            await interaction.response.send_message("❌ Vous ne pouvez pas modifier cette configuration.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Configuration 1 (Ville & Héros)", style=discord.ButtonStyle.primary, row=1)
    async def btn_config1(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalFerkyonPrincipal(self))

    @discord.ui.button(label="Configuration 2 (Recherches)", style=discord.ButtonStyle.secondary, row=1)
    async def btn_config2(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalFerkyonRecherches(self))

    @discord.ui.button(label="Configuration 3 (Bonus & Sorts)", style=discord.ButtonStyle.secondary, row=1)
    async def btn_config3(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalFerkyonBonus(self))


# ==============================================================================
# COG DISCORD (COMMANDE /ferkyon)
# ==============================================================================

class ProdTerCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ferkyon", description="Calculer le temps et coût de production terrestre avec Ferkyon")
    async def ferkyon(self, interaction: discord.Interaction):
        view = FerkyonView(interaction.user)
        await interaction.response.send_message(embed=view.generer_embed(), view=view)


async def setup(bot):
    await bot.add_cog(ProdTerCog(bot))
