import math
import discord
from discord import app_commands
from discord.ext import commands
from discord.ui import View, Button, Modal, TextInput, Select

# ==============================================================================
# DONNÉES DE CONFIGURATION GÉNÉRALES ET UNITÉS NAVALES
# ==============================================================================
VITESSE_MONDE = 3.0  # Monde x3
IMAGE_URL_ARGOS = "https://cdn.discordapp.com/attachments/1539518086657605652/1539522100883103834/f3063818e7c33b68b1bf0c29efc4f31a.webp?ex=6a869f2f&is=6a854daf&hm=42cd920d826ab6039829e2961f75049e3ba1b420cd145d682b3153ceff332ca1&"
IMAGE_URL_PARIPHAISTES = "https://cdn.discordapp.com/attachments/1539518086657605652/1539522084944875530/aa1e2ee0bf75c0e3ff3c45007b8321b7.webp?ex=6a869f2b&is=6a854dab&hm=fcff662ffe85a061e8c744a349e02080bf8b231b7e862328086eb31a2493fe49&"

# Unités Navales (Temps de base en secondes pour vitesse x1, Port niv. 1)
UNITES_NAVALES = {
    # Unités classiques
    "Bateau de feu": {"bois": 1300, "pierre": 300, "argent": 800, "pop": 10, "temps": 4320, "faveur": 0},
    "Birème": {"bois": 800, "pierre": 700, "argent": 180, "pop": 8, "temps": 2880, "faveur": 0},
    "Trière": {"bois": 2000, "pierre": 1300, "argent": 900, "pop": 16, "temps": 8640, "faveur": 0},
    "Bateau de transport rapide": {"bois": 500, "pierre": 50, "argent": 150, "pop": 5, "temps": 1080, "faveur": 0},
    "Bateau de transport": {"bois": 300, "pierre": 100, "argent": 500, "pop": 7, "temps": 1440, "faveur": 0},
    "Brûlot": {"bois": 500, "pierre": 700, "argent": 150, "pop": 8, "temps": 2160, "faveur": 0},
    "Bateau de colonisation": {"bois": 10000, "pierre": 10000, "argent": 10000, "pop": 170, "temps": 51840, "faveur": 0},
    # Unités mythiques navales
    "Hydre": {"bois": 2000, "pierre": 1200, "argent": 800, "pop": 50, "temps": 17280, "faveur": 400},
    "Sirène": {"bois": 1600, "pierre": 800, "argent": 1200, "pop": 16, "temps": 6480, "faveur": 80},
    "Kraken": {"bois": 5200, "pierre": 2000, "argent": 3500, "pop": 70, "temps": 25920, "faveur": 400},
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
# MODALS DE CONFIGURATION
# ==============================================================================

class ModalProdNavPrincipal(Modal):
    def __init__(self, view_parent):
        nom_heros = "Argos" if view_parent.heros_type == "argos" else "Pariphaïstes"
        super().__init__(title=f"Configuration 1 : Ville & {nom_heros}")
        self.view_parent = view_parent
        
        def_heros = str(view_parent.data["heros_niv"]) if view_parent.data["heros_niv"] is not None else ""
        def_port = str(view_parent.data["port_lvl"]) if view_parent.data["port_lvl"] is not None else ""
        def_pop = str(view_parent.data["pop_dispo"]) if view_parent.data["pop_dispo"] is not None else ""
        def_entrepot = str(view_parent.data["entrepot_capa"]) if view_parent.data["entrepot_capa"] is not None else ""

        label_heros = f"Niv {nom_heros} ({'-ressources' if view_parent.heros_type == 'argos' else '-temps'})"
        self.heros_niv = TextInput(label=label_heros, placeholder="0 à 20", default=def_heros, required=True)
        self.port_lvl = TextInput(label="Niv Port", placeholder="1 à 30", default=def_port, required=True)
        self.pop_dispo = TextInput(label="Population Disponible", placeholder="Ex: 2400", default=def_pop, required=True)
        self.entrepot_capa = TextInput(label="Taille de l'Entrepôt", placeholder="Capacité max (max 30600)", default=def_entrepot, required=True)

        self.add_item(self.heros_niv)
        self.add_item(self.port_lvl)
        self.add_item(self.pop_dispo)
        self.add_item(self.entrepot_capa)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            heros = int(self.heros_niv.value)
            port = int(self.port_lvl.value)
            pop = int(self.pop_dispo.value)
            entrepot = int(self.entrepot_capa.value)
        except ValueError:
            await interaction.response.send_message("❌ Erreur : Veuillez entrer uniquement des chiffres valides.", ephemeral=True)
            return

        if not (0 <= heros <= 20) or not (1 <= port <= 30) or not (1 <= entrepot <= 30600):
            await interaction.response.send_message("❌ Erreur : Valeurs hors limites.", ephemeral=True)
            return

        self.view_parent.data["heros_niv"] = heros
        self.view_parent.data["port_lvl"] = port
        self.view_parent.data["pop_dispo"] = pop
        self.view_parent.data["entrepot_capa"] = entrepot
        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


class ModalProdNavRecherches(Modal, title="Configuration 2 : Recherches"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent
        def_r1 = str(view_parent.data["constructeur_navale"]) if view_parent.data["constructeur_navale"] not in [None, "Non"] else ""
        def_r2 = str(view_parent.data["mathematiques"]) if view_parent.data["mathematiques"] not in [None, "Non"] else ""

        self.constructeur_navale = TextInput(label="Constructeur Navale (-10% temps)", placeholder="Oui / Non", default=def_r1, required=True)
        self.mathematiques = TextInput(label="Mathématiques (-10% coût ressources)", placeholder="Oui / Non", default=def_r2, required=True)

        self.add_item(self.constructeur_navale)
        self.add_item(self.mathematiques)

    async def on_submit(self, interaction: discord.Interaction):
        r1 = self.constructeur_navale.value.strip().lower()
        r2 = self.mathematiques.value.strip().lower()
        if r1 not in ["oui", "non", "o", "n", "yes", "no", "y"] or r2 not in ["oui", "non", "o", "n", "yes", "no", "y"]:
            await interaction.response.send_message("❌ Erreur : Répondez par Oui ou Non.", ephemeral=True)
            return

        self.view_parent.data["constructeur_navale"] = self.constructeur_navale.value.strip()
        self.view_parent.data["mathematiques"] = self.mathematiques.value.strip()
        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


class ModalProdNavBonus(Modal, title="Configuration 3 : Bonus & Sorts"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent
        def_sort = str(view_parent.data["appel_mer"]) if view_parent.data["appel_mer"] not in [None, "Non"] else ""
        def_recr = str(view_parent.data["bonus_recrutement"]) if view_parent.data["bonus_recrutement"] not in [None, 0.0] else ""
        def_grand_armement = str(view_parent.data["grand_armement"]) if view_parent.data["grand_armement"] not in [None, "Non"] else ""

        self.appel_mer = TextInput(label="Appel de la Mer (-50% temps)", placeholder="Oui / Non", default=def_sort, required=True)
        self.bonus_recrutement = TextInput(label="Recrutement Accéléré", placeholder="Le % de votre sort", default=def_recr, required=True)
        self.grand_armement = TextInput(label="Grand Armement (-10% temps)", placeholder="Oui / Non", default=def_grand_armement, required=True)

        self.add_item(self.appel_mer)
        self.add_item(self.bonus_recrutement)
        self.add_item(self.grand_armement)

    async def on_submit(self, interaction: discord.Interaction):
        self.view_parent.data["appel_mer"] = self.appel_mer.value.strip()
        self.view_parent.data["grand_armement"] = self.grand_armement.value.strip()
        try:
            self.view_parent.data["bonus_recrutement"] = float(self.bonus_recrutement.value)
        except ValueError:
            self.view_parent.data["bonus_recrutement"] = 0.0

        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


# ==============================================================================
# MENU DÉROULANT DE SÉLECTION D'UNITÉ NAVALE
# ==============================================================================

class SelectUniteNavale(Select):
    def __init__(self, view_parent):
        options = [
            discord.SelectOption(
                label=u, 
                value=u, 
                description=f"Pop: {UNITES_NAVALES[u]['pop']} • Faveur: {UNITES_NAVALES[u]['faveur']}",
                default=(u == view_parent.data["unite_nom"])
            )
            for u in UNITES_NAVALES.keys()
        ]
        super().__init__(placeholder="Choisissez l'unité navale...", min_values=1, max_values=1, options=options)
        self.view_parent = view_parent

    async def callback(self, interaction: discord.Interaction):
        self.view_parent.data["unite_nom"] = self.values[0]
        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


# ==============================================================================
# VUE PRINCIPALE PRODUCTION NAVALE (GÈRE ARGOS ET PARIPHAÏSTES SÉPARÉMENT)
# ==============================================================================

class ProdNavView(View):
    def __init__(self, author, heros_type: str = "argos"):
        super().__init__(timeout=300)
        self.author = author
        self.heros_type = heros_type  # "argos" ou "pariphaistes"
        self.data = {
            "unite_nom": "Bateau de feu",
            "heros_niv": None, "port_lvl": None, "pop_dispo": None, "entrepot_capa": None,
            "constructeur_navale": "Non", "mathematiques": "Non", "grand_armement": "Non",
            "appel_mer": "Non", "bonus_recrutement": 0.0
        }
        self.add_item(SelectUniteNavale(self))

    def calculer_resultats(self) -> dict:
        if self.data["pop_dispo"] is None or self.data["entrepot_capa"] is None:
            return {
                "nb_unites": 0, "bois": 0, "pierre": 0, "argent": 0, "faveur": 0, "recharges_faveur": 0,
                "temps_str": "0m 0s", "or_detail_str": "0 Or", "max_par_ordre": 0, "files_str": "0",
                "reduction_heros_pct": 0.0
            }

        unite_info = UNITES_NAVALES[self.data["unite_nom"]]
        port_lvl = max(1, min(30, self.data["port_lvl"] if self.data["port_lvl"] is not None else 1))
        pop_unite = unite_info["pop"]
        pop = self.data["pop_dispo"]
        niv_heros = self.data["heros_niv"] if self.data["heros_niv"] is not None else 0
        entrepot_capa = max(1, min(30600, self.data["entrepot_capa"]))
        
        nb_unites = math.floor(pop / pop_unite)
        cost_faveur_unite = unite_info["faveur"]

        # Calcul du % de réduction du héros (22% au Niv 1 -> 60% au Niv 20)
        pourcentage_reduction_heros = 0.0 if niv_heros == 0 else (22.0 + 2.0 * (niv_heros - 1))
        mult_heros = 1.0 - (pourcentage_reduction_heros / 100.0)

        # Application spécifique du multiplicateur selon le héros
        mult_argos = mult_heros if self.heros_type == "argos" else 1.0
        mult_pari = mult_heros if self.heros_type == "pariphaistes" else 1.0

        # Réduction Mathématiques (-10% ressources)
        mult_maths = 0.9 if str(self.data["mathematiques"]).lower() in ["oui", "o", "yes", "y"] else 1.0

        # Coût unitaire final en ressources
        cost_bois_unite = math.ceil(unite_info["bois"] * mult_argos * mult_maths)
        cost_pierre_unite = math.ceil(unite_info["pierre"] * mult_argos * mult_maths)
        cost_argent_unite = math.ceil(unite_info["argent"] * mult_argos * mult_maths)

        bois_total = nb_unites * cost_bois_unite
        pierre_total = nb_unites * cost_pierre_unite
        argent_total = nb_unites * cost_argent_unite
        faveur_total = nb_unites * cost_faveur_unite

        # Limite par ordre selon ressources entrepôt ET stock max 500 faveurs (si mythique)
        max_u_bois = math.floor(entrepot_capa / cost_bois_unite) if cost_bois_unite > 0 else float('inf')
        max_u_pierre = math.floor(entrepot_capa / cost_pierre_unite) if cost_pierre_unite > 0 else float('inf')
        max_u_argent = math.floor(entrepot_capa / cost_argent_unite) if cost_argent_unite > 0 else float('inf')
        max_u_faveur = math.floor(500 / cost_faveur_unite) if cost_faveur_unite > 0 else float('inf')

        max_par_ordre = min(max_u_bois, max_u_pierre, max_u_argent, max_u_faveur)
        if max_par_ordre == float('inf'):
            max_par_ordre = nb_unites

        # Calcul du temps de recrutement réel sur Monde x3
        temps_unit_sec = unite_info["temps"]
        facteur_port = 0.95 ** (port_lvl - 1)
        temps_final_par_unite_sec = (temps_unit_sec / VITESSE_MONDE) * facteur_port * mult_pari

        if str(self.data["constructeur_navale"]).lower() in ["oui", "o", "yes", "y"]:
            temps_final_par_unite_sec *= 0.9
        if str(self.data["grand_armement"]).lower() in ["oui", "o", "yes", "y"]:
            temps_final_par_unite_sec *= 0.9
        if str(self.data["appel_mer"]).lower() in ["oui", "o", "yes", "y"]:
            temps_final_par_unite_sec *= 0.5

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
            "argent": int(argent_total), "faveur": int(faveur_total),
            "recharges_faveur": recharges_faveur, "temps_str": temps_formate, "or_detail_str": or_detail_str, 
            "max_par_ordre": int(max_par_ordre), "files_str": files_str,
            "reduction_heros_pct": round(pourcentage_reduction_heros, 1)
        }

    def generer_embed(self) -> discord.Embed:
        res = self.calculer_resultats()
        def emoji(val): return "✅" if str(val).lower() in ["oui", "o", "yes", "y"] else "❌"

        unite_info = UNITES_NAVALES[self.data["unite_nom"]]
        is_myth = unite_info["faveur"] > 0

        is_argos = self.heros_type == "argos"
        nom_heros = "ARGOS" if is_argos else "PARIPHAÏSTES"
        image_url = IMAGE_URL_ARGOS if is_argos else IMAGE_URL_PARIPHAISTES
        effet_txt = "coût ressources" if is_argos else "temps de recrutement"

        embed = discord.Embed(
            title=f"SIMULATEUR {nom_heros} -\n{self.data['unite_nom'].upper()}", 
            description="Sélectionnez l'unité navale et renseignez vos paramètres.", 
            color=discord.Color.from_rgb(41, 128, 185)
        )
        embed.set_thumbnail(url=image_url)
        
        config_txt = (
            f"• **Unité choisie :** `{self.data['unite_nom']}`\n"
            f"• **Niv {nom_heros.capitalize()} :** `{self.data['heros_niv'] if self.data['heros_niv'] is not None else 'Non défini'}` (`-{res['reduction_heros_pct']}%` {effet_txt})\n"
            f"• **Niv Port :** `{self.data['port_lvl'] if self.data['port_lvl'] is not None else 'Non défini'}`\n"
            f"• **Population disponible :** `{self.data['pop_dispo'] if self.data['pop_dispo'] is not None else 'Non défini'}`\n"
            f"• **Taille de l'entrepôt :** `{self.data['entrepot_capa']:,}`\n" if self.data['entrepot_capa'] is not None else f"• **Taille de l'entrepôt :** `Non défini`\n"
        )
        config_txt += (
            f"• **Constructeur Navale :** {emoji(self.data['constructeur_navale'])}\n"
            f"• **Mathématiques :** {emoji(self.data['mathematiques'])}\n"
            f"• **Sort Appel de la Mer :** {emoji(self.data['appel_mer'])}\n"
            f"• **Recrutement Accéléré :** `{self.data['bonus_recrutement']}%`\n"
            f"• **Grand Armement :** {emoji(self.data['grand_armement'])}"
        )
        embed.add_field(name="Configuration", value=config_txt, inline=False)

        resultats_txt = (
            f"• **Unités fabricables :** `{res['nb_unites']}`\n"
            f"• **Max unités par ordre :** `{res['max_par_ordre']}` *(limite entrepôt)*\n"
            f"• **Ordres à lancer :** `{res['files_str']}`\n"
            f"• **Bois nécessaire :** `{res['bois']:,}`\n"
            f"• **Pierre nécessaire :** `{res['pierre']:,}`\n"
            f"• **Argent nécessaire :** `{res['argent']:,}`\n"
        )
        if is_myth:
            resultats_txt += f"• **Faveur divine totale :** `{res['faveur']:,}` *(non réduite par {nom_heros.capitalize()} - {res['recharges_faveur']} recharge(s))*\n"

        resultats_txt += (
            f"• **Temps total cumulé :** `{res['temps_str']}`\n"
            f"• **Coût total en Or :** `{res['or_detail_str']}`"
        )
        embed.add_field(name="Résultats des calculs", value=resultats_txt, inline=False)
        embed.set_footer(text=f"Module {nom_heros.capitalize()} • Grepolis fr184 (x3)")
        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user != self.author:
            await interaction.response.send_message("❌ Vous ne pouvez pas modifier cette configuration.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Configuration 1 (Ville & Héros)", style=discord.ButtonStyle.primary, row=1)
    async def btn_config1(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalProdNavPrincipal(self))

    @discord.ui.button(label="Configuration 2 (Recherches)", style=discord.ButtonStyle.secondary, row=1)
    async def btn_config2(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalProdNavRecherches(self))

    @discord.ui.button(label="Configuration 3 (Bonus & Sorts)", style=discord.ButtonStyle.secondary, row=1)
    async def btn_config3(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalProdNavBonus(self))


# ==============================================================================
# COG DISCORD (COMMANDES /argos ET /pariphaistes DISTINCTES)
# ==============================================================================

class ProdNavCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="argos", description="Calculer le temps et coût de production navale avec Argos (-ressources)")
    async def argos(self, interaction: discord.Interaction):
        view = ProdNavView(interaction.user, heros_type="argos")
        await interaction.response.send_message(embed=view.generer_embed(), view=view)

    @app_commands.command(name="pariphaistes", description="Calculer le temps et coût de production navale avec Pariphaïstes (-temps)")
    async def pariphaistes(self, interaction: discord.Interaction):
        view = ProdNavView(interaction.user, heros_type="pariphaistes")
        await interaction.response.send_message(embed=view.generer_embed(), view=view)


async def setup(bot):
    await bot.add_cog(ProdNavCog(bot))
