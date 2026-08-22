import math
import discord
from discord import app_commands
from discord.ext import commands
from discord.ui import View, Button, Modal, TextInput, Select

# ==============================================================================
# DONNÉES DE CONFIGURATION GÉNÉRALES ET PAR UNITÉ MYTHIQUE
# ==============================================================================
VITESSE_MONDE = 3.0  # Monde x3
IMAGE_URL_ANYSIA = "https://cdn.discordapp.com/attachments/1539518086657605652/1539684171318820894/bb1f1ce38998f37467fcc36f743bdd6e.webp?ex=6a873620&is=6a85e4a0&hm=6c027dfd71fb2f0fce824133a8b93d2fb5fa57602f13059ffc3927c66b1f4fc8&"

# Base des données pour l'ensemble des unités mythiques (terrestres et navales)
UNITES_MYTHIQUES = {
    # Mythiques Terrestres (Caserne)
    "Envoyé Divin": {"type": "terrestre", "bois": 0, "pierre": 0, "argent": 0, "pop": 3, "temps": 900, "faveur": 12},
    "Minotaure": {"type": "terrestre", "bois": 1400, "pierre": 600, "argent": 3100, "pop": 30, "temps": 7200, "faveur": 180},
    "Manticore": {"type": "terrestre", "bois": 4400, "pierre": 3000, "argent": 3400, "pop": 45, "temps": 14400, "faveur": 270},
    "Cyclope": {"type": "terrestre", "bois": 2000, "pierre": 4200, "argent": 3400, "pop": 30, "temps": 10800, "faveur": 240},
    "Centaure": {"type": "terrestre", "bois": 1700, "pierre": 1000, "argent": 1500, "pop": 12, "temps": 3600, "faveur": 70},
    "Pégase": {"type": "terrestre", "bois": 2800, "pierre": 3600, "argent": 800, "pop": 20, "temps": 5400, "faveur": 120},
    "Méduse": {"type": "terrestre", "bois": 1600, "pierre": 1200, "argent": 2200, "pop": 18, "temps": 5400, "faveur": 110},
    "Cerbère": {"type": "terrestre", "bois": 1250, "pierre": 1500, "argent": 3000, "pop": 30, "temps": 9000, "faveur": 180},
    "Érinye": {"type": "terrestre", "bois": 2500, "pierre": 2200, "argent": 4100, "pop": 55, "temps": 18000, "faveur": 330},
    "Griffon": {"type": "terrestre", "bois": 2200, "pierre": 3800, "argent": 2000, "pop": 30, "temps": 9000, "faveur": 230},
    "Sanglier de Calydon": {"type": "terrestre", "bois": 1200, "pierre": 1000, "argent": 2600, "pop": 20, "temps": 5400, "faveur": 120},
    "Satyre": {"type": "terrestre", "bois": 1800, "pierre": 2200, "argent": 1400, "pop": 16, "temps": 4500, "faveur": 95},
    "Spartoï": {"type": "terrestre", "bois": 1200, "pierre": 2100, "argent": 1800, "pop": 15, "temps": 4500, "faveur": 60},
    "Ladon": {"type": "terrestre", "bois": 4500, "pierre": 4200, "argent": 5000, "pop": 60, "temps": 21600, "faveur": 490},
    # Mythiques Navales (Port)
    "Hydre": {"type": "naval", "bois": 2000, "pierre": 1200, "argent": 800, "pop": 50, "temps": 14400, "faveur": 400},
    "Sirène": {"type": "naval", "bois": 1600, "pierre": 800, "argent": 1200, "pop": 16, "temps": 5400, "faveur": 80},
    "Kraken": {"type": "naval", "bois": 5200, "pierre": 2000, "argent": 3500, "pop": 70, "temps": 21600, "faveur": 400},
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
# MODALS DE CONFIGURATION ANYSIA
# ==============================================================================

class ModalAnysiaPrincipal(Modal, title="Configuration 1 : Ville & Héros"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent
        def_anysia = str(view_parent.data["anysia_niv"]) if view_parent.data["anysia_niv"] is not None else ""
        def_caserne = str(view_parent.data["caserne_lvl"]) if view_parent.data["caserne_lvl"] is not None else ""
        def_port = str(view_parent.data["port_lvl"]) if view_parent.data["port_lvl"] is not None else ""
        def_pop = str(view_parent.data["pop_dispo"]) if view_parent.data["pop_dispo"] is not None else ""
        def_entrepot = str(view_parent.data["entrepot_capa"]) if view_parent.data["entrepot_capa"] is not None else ""

        self.anysia_niv = TextInput(label="Niv Anysia", placeholder="0 à 20", default=def_anysia, required=True)
        self.caserne_lvl = TextInput(label="Niv Caserne", placeholder="1 à 30", default=def_caserne, required=True)
        self.port_lvl = TextInput(label="Niv Port", placeholder="1 à 30", default=def_port, required=True)
        self.pop_dispo = TextInput(label="Population Disponible", placeholder="Ex: 2400", default=def_pop, required=True)
        self.entrepot_capa = TextInput(label="Taille de l'Entrepôt", placeholder="Capacité max (max 30600)", default=def_entrepot, required=True)

        self.add_item(self.anysia_niv)
        self.add_item(self.caserne_lvl)
        self.add_item(self.port_lvl)
        self.add_item(self.pop_dispo)
        self.add_item(self.entrepot_capa)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            anysia = int(self.anysia_niv.value)
            caserne = int(self.caserne_lvl.value)
            port = int(self.port_lvl.value)
            pop = int(self.pop_dispo.value)
            entrepot = int(self.entrepot_capa.value)
        except ValueError:
            await interaction.response.send_message("❌ Erreur : Veuillez entrer uniquement des chiffres valides.", ephemeral=True)
            return

        if not (0 <= anysia <= 20) or not (1 <= caserne <= 30) or not (1 <= port <= 30) or not (1 <= entrepot <= 30600):
            await interaction.response.send_message("❌ Erreur : Valeurs hors limites.", ephemeral=True)
            return

        self.view_parent.data["anysia_niv"] = anysia
        self.view_parent.data["caserne_lvl"] = caserne
        self.view_parent.data["port_lvl"] = port
        self.view_parent.data["pop_dispo"] = pop
        self.view_parent.data["entrepot_capa"] = entrepot
        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


class ModalAnysiaRecherches(Modal, title="Configuration 2 : Recherches"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent
        def_recherche1 = str(view_parent.data["instructeur_maths"]) if view_parent.data["instructeur_maths"] not in [None, "Non"] else ""
        def_recherche2 = str(view_parent.data["conscription_navale"]) if view_parent.data["conscription_navale"] not in [None, "Non"] else ""

        self.instructeur_maths = TextInput(label="Instructeur / Constructeur Navale", placeholder="Oui / Non", default=def_recherche1, required=True)
        self.conscription_navale = TextInput(label="Conscription / Mathématiques", placeholder="Oui / Non", default=def_recherche2, required=True)

        self.add_item(self.instructeur_maths)
        self.add_item(self.conscription_navale)

    async def on_submit(self, interaction: discord.Interaction):
        r1 = self.instructeur_maths.value.strip().lower()
        r2 = self.conscription_navale.value.strip().lower()
        if r1 not in ["oui", "non", "o", "n", "yes", "no", "y"] or r2 not in ["oui", "non", "o", "n", "yes", "no", "y"]:
            await interaction.response.send_message("❌ Erreur : Répondez par Oui ou Non.", ephemeral=True)
            return

        self.view_parent.data["instructeur_maths"] = self.instructeur_maths.value.strip()
        self.view_parent.data["conscription_navale"] = self.conscription_navale.value.strip()
        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


class ModalAnysiaBonus(Modal, title="Configuration 3 : Bonus & Sorts"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent
        def_sort = str(view_parent.data["sort_recrutement"]) if view_parent.data["sort_recrutement"] not in [None, "Non"] else ""
        def_spartiate = str(view_parent.data["entrainement_spartiate"]) if view_parent.data["entrainement_spartiate"] not in [None, "Non"] else ""
        def_fureur = str(view_parent.data["fureur"]) if view_parent.data["fureur"] not in [None, 0] else ""
        def_recr = str(view_parent.data["bonus_recrutement"]) if view_parent.data["bonus_recrutement"] not in [None, 0.0] else ""
        def_grand_armement = str(view_parent.data["grand_armement"]) if view_parent.data["grand_armement"] not in [None, "Non"] else ""

        self.sort_recrutement = TextInput(label="Naissances / Appel de la Mer", placeholder="Oui / Non", default=def_sort, required=True)
        self.entrainement_spartiate = TextInput(label="Entraînement de Spartiate (si terre)", placeholder="Oui / Non", default=def_spartiate, required=True)
        self.fureur = TextInput(label="Fureurs en stock", placeholder="Ex: 357", default=def_fureur, required=True)
        self.bonus_recrutement = TextInput(label="Recrutement Accéléré", placeholder="Le % de votre sort", default=def_recr, required=True)
        self.grand_armement = TextInput(label="Grand Armement", placeholder="Oui / Non", default=def_grand_armement, required=True)

        self.add_item(self.sort_recrutement)
        self.add_item(self.entrainement_spartiate)
        self.add_item(self.fureur)
        self.add_item(self.bonus_recrutement)
        self.add_item(self.grand_armement)

    async def on_submit(self, interaction: discord.Interaction):
        self.view_parent.data["sort_recrutement"] = self.sort_recrutement.value.strip()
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
# MENU DÉROULANT DE SÉLECTION D'UNITÉ MYTHIQUE
# ==============================================================================

class SelectUniteMythique(Select):
    def __init__(self, view_parent):
        options = [
            discord.SelectOption(
                label=u, 
                value=u, 
                description=f"Type: {UNITES_MYTHIQUES[u]['type'].capitalize()} • Faveur: {UNITES_MYTHIQUES[u]['faveur']}",
                default=(u == view_parent.data["unite_nom"])
            )
            for u in UNITES_MYTHIQUES.keys()
        ]
        super().__init__(placeholder="Choisissez l'unité mythique...", min_values=1, max_values=1, options=options)
        self.view_parent = view_parent

    async def callback(self, interaction: discord.Interaction):
        self.view_parent.data["unite_nom"] = self.values[0]
        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


# ==============================================================================
# VUE PRINCIPALE ANYSIA
# ==============================================================================

class AnysiaView(View):
    def __init__(self, author):
        super().__init__(timeout=300)
        self.author = author
        self.data = {
            "unite_nom": "Manticore",
            "anysia_niv": None, "caserne_lvl": None, "port_lvl": None, "pop_dispo": None, "entrepot_capa": None,
            "instructeur_maths": "Non", "conscription_navale": "Non", "grand_armement": "Non",
            "sort_recrutement": "Non", "entrainement_spartiate": "Non", 
            "fureur": 0, "bonus_recrutement": 0.0
        }
        self.add_item(SelectUniteMythique(self))

    def calculer_resultats(self) -> dict:
        if self.data["pop_dispo"] is None or self.data["anysia_niv"] is None or self.data["entrepot_capa"] is None:
            return {
                "nb_unites": 0, "bois": 0, "pierre": 0, "argent": 0, "faveur": 0, "faveur_par_unite": 0, "recharges_faveur": 0,
                "temps_str": "0m 0s", "or_detail_str": "0 Or", "max_par_ordre": 0, "files_str": "0", "reduction_faveur_pct": 0.0
            }

        unite_info = UNITES_MYTHIQUES[self.data["unite_nom"]]
        is_terrestre = (unite_info["type"] == "terrestre")
        batiment_lvl = self.data["caserne_lvl"] if is_terrestre else self.data["port_lvl"]
        
        if batiment_lvl is None:
            batiment_lvl = 1

        pop_unite = unite_info["pop"]
        faveur_base = unite_info["faveur"]
        pop = self.data["pop_dispo"]
        batiment_lvl = max(1, min(30, batiment_lvl))
        niv_anysia = self.data["anysia_niv"]
        entrepot_capa = max(1, min(30600, self.data["entrepot_capa"]))
        
        nb_unites = math.floor(pop / pop_unite)

        # Réduction du coût en Faveur Divine par Anysia (10% au Niv 1 -> 30% au Niv 20)
        pourcentage_reduction_faveur = 0.0 if niv_anysia == 0 else (10.0 + (20.0 / 19.0) * (niv_anysia - 1))
        cost_faveur_unite = math.ceil(faveur_base * (1.0 - (pourcentage_reduction_faveur / 100.0)))

        cost_bois = unite_info["bois"]
        cost_pierre = unite_info["pierre"]
        cost_argent = unite_info["argent"]

        bois_total = nb_unites * cost_bois
        pierre_total = nb_unites * cost_pierre
        argent_total = nb_unites * cost_argent
        faveur_total = nb_unites * cost_faveur_unite

        # Limite par ordre selon ressources entrepôt ET stock max de 500 faveurs
        max_u_bois = math.floor(entrepot_capa / cost_bois) if cost_bois > 0 else float('inf')
        max_u_pierre = math.floor(entrepot_capa / cost_pierre) if cost_pierre > 0 else float('inf')
        max_u_argent = math.floor(entrepot_capa / cost_argent) if cost_argent > 0 else float('inf')
        max_u_faveur = math.floor(500 / cost_faveur_unite) if cost_faveur_unite > 0 else float('inf')

        max_par_ordre = min(max_u_bois, max_u_pierre, max_u_argent, max_u_faveur)
        if max_par_ordre == float('inf'):
            max_par_ordre = nb_unites

        # Calcul du temps
        temps_unit_sec = unite_info["temps"]
        facteur_batiment = 1.25 ** (batiment_lvl - 1)
        temps_final_par_unite_sec = temps_unit_sec / (VITESSE_MONDE * facteur_batiment)

        if str(self.data["instructeur_maths"]).lower() in ["oui", "o", "yes", "y"]:
            temps_final_par_unite_sec *= 0.9
        if str(self.data["conscription_navale"]).lower() in ["oui", "o", "yes", "y"]:
            temps_final_par_unite_sec *= 0.9
        if str(self.data["grand_armement"]).lower() in ["oui", "o", "yes", "y"]:
            temps_final_par_unite_sec *= 0.9
        if str(self.data["sort_recrutement"]).lower() in ["oui", "o", "yes", "y"]:
            temps_final_par_unite_sec *= 0.5
        if is_terrestre and str(self.data["entrainement_spartiate"]).lower() in ["oui", "o", "yes", "y"]:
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
            "argent": int(argent_total), "faveur": int(faveur_total), "faveur_par_unite": cost_faveur_unite,
            "recharges_faveur": recharges_faveur, "temps_str": temps_formate, "or_detail_str": or_detail_str, 
            "max_par_ordre": int(max_par_ordre), "files_str": files_str,
            "reduction_faveur_pct": round(pourcentage_reduction_faveur, 1)
        }

    def generer_embed(self) -> discord.Embed:
        res = self.calculer_resultats()
        def emoji(val): return "✅" if str(val).lower() in ["oui", "o", "yes", "y"] else "❌"

        unite_info = UNITES_MYTHIQUES[self.data["unite_nom"]]
        type_str = "Terrestre (Caserne)" if unite_info["type"] == "terrestre" else "Naval (Port)"

        embed = discord.Embed(
            title=f"SIMULATEUR ANYSIA -\n{self.data['unite_nom'].upper()} [{type_str.upper()}]", 
            description="Sélectionnez l'unité mythique et renseignez vos paramètres.", 
            color=discord.Color.from_rgb(155, 89, 182)
        )
        embed.set_thumbnail(url=IMAGE_URL_ANYSIA)
        
        config_txt = (
            f"• **Unité choisie :** `{self.data['unite_nom']}` ({type_str})\n"
            f"• **Niv Anysia :** `{self.data['anysia_niv'] if self.data['anysia_niv'] is not None else 'Non défini'}` (`-{res['reduction_faveur_pct']}%` faveur)\n"
            f"• **Niv Caserne :** `{self.data['caserne_lvl'] if self.data['caserne_lvl'] is not None else 'Non défini'}`\n"
            f"• **Niv Port :** `{self.data['port_lvl'] if self.data['port_lvl'] is not None else 'Non défini'}`\n"
            f"• **Population disponible :** `{self.data['pop_dispo'] if self.data['pop_dispo'] is not None else 'Non défini'}`\n"
            f"• **Taille de l'entrepôt :** `{self.data['entrepot_capa']:,}`\n" if self.data['entrepot_capa'] is not None else f"• **Taille de l'entrepôt :** `Non défini`\n"
        )
        config_txt += (
            f"• **Instructeur / Constructeur Navale :** {emoji(self.data['instructeur_maths'])}\n"
            f"• **Conscription / Mathématiques :** {emoji(self.data['conscription_navale'])}\n"
            f"• **Sort Naissances / Appel de la Mer :** {emoji(self.data['sort_recrutement'])}\n"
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
            f"• **Faveur par unité :** `{res['faveur_par_unite']}` *(au lieu de {unite_info['faveur']})*\n"
            f"• **Faveur divine totale :** `{res['faveur']:,}` *({res['recharges_faveur']} recharge(s) de 500 max)*\n"
            f"• **Temps total cumulé :** `{res['temps_str']}`\n"
            f"• **Coût total en Or :** `{res['or_detail_str']}`"
        )
        embed.add_field(name="Résultats des calculs", value=resultats_txt, inline=False)
        embed.set_footer(text="Module Anysia • Grepolis fr184 (x3)")
        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user != self.author:
            await interaction.response.send_message("❌ Vous ne pouvez pas modifier cette configuration.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Configuration 1 (Ville & Héros)", style=discord.ButtonStyle.primary, row=1)
    async def btn_config1(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalAnysiaPrincipal(self))

    @discord.ui.button(label="Configuration 2 (Recherches)", style=discord.ButtonStyle.secondary, row=1)
    async def btn_config2(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalAnysiaRecherches(self))

    @discord.ui.button(label="Configuration 3 (Bonus & Sorts)", style=discord.ButtonStyle.secondary, row=1)
    async def btn_config3(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalAnysiaBonus(self))


# ==============================================================================
# COG DISCORD (COMMANDE /anysia)
# ==============================================================================

class ProdMythCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="anysia", description="Calculer le temps et coût de production mythique avec Anysia")
    async def anysia(self, interaction: discord.Interaction):
        view = AnysiaView(interaction.user)
        await interaction.response.send_message(embed=view.generer_embed(), view=view)


async def setup(bot):
    await bot.add_cog(ProdMythCog(bot))
