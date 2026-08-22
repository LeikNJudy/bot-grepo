import math
import discord
from discord import app_commands
from discord.ext import commands
from discord.ui import View, Button, Modal, TextInput

# ==============================================================================
# DONNÉES DE CONFIGURATION GÉNÉRALES ET PAR UNITÉ
# ==============================================================================
VITESSE_MONDE = 3.0  # Monde x3

# Ulysse / Combattant à l'épée
EPEE_BOIS = 95
EPEE_PIERRE = 0
EPEE_ARGENT = 85
EPEE_POP = 1
EPEE_TEMPS_BASE = 324
IMAGE_URL_ULYSSE = "https://cdn.discordapp.com/attachments/1539518086657605652/1539522079949455391/b1cd006264c3bcc3afdfa34fc688336c.webp?ex=6a869f2a&is=6a854daa&hm=bfb0938d951f35f2fe28d5152fde72fcf69156c603ac9fd0a837407774de0070&"

# Chiron / Hoplite
HOPLITE_BOIS = 0
HOPLITE_PIERRE = 75
HOPLITE_ARGENT = 150
HOPLITE_POP = 1
HOPLITE_TEMPS_BASE = 540
IMAGE_URL_CHIRON = "https://cdn.discordapp.com/attachments/1539518086657605652/1539522095002951711/5d9957050f60c16533000a047f100df1.webp?ex=6a869f2e&is=6a854dae&hm=e6b56407ca9f332490e5791f9ce185e1545c319f766f100a1640e0ddf592706e&"

# Philoctète / Archer
ARCHER_BOIS = 75
ARCHER_PIERRE = 0
ARCHER_ARGENT = 100
ARCHER_POP = 1
ARCHER_TEMPS_BASE = 450
IMAGE_URL_PHILOCTETE = "https://cdn.discordapp.com/attachments/1539518086657605652/1539522089969782835/b8b22fe2c3fe02c6a1b697cb33f8fd94.webp?ex=6a869f2d&is=6a854dad&hm=b390ba54fb312f78d3b8cdffa7a2f1ad2e0b45c19fb4eeb9a2f1751d9fadfade&"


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
# 1. SECTION ULYSSE (COMBATTANT À L'ÉPÉE)
# ==============================================================================

class ModalUlyssePrincipal(Modal, title="Configuration 1 : Ville & Héros"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent
        def_ulysse = str(view_parent.data["ulysse_niv"]) if view_parent.data["ulysse_niv"] is not None else ""
        def_caserne = str(view_parent.data["caserne_lvl"]) if view_parent.data["caserne_lvl"] is not None else ""
        def_pop = str(view_parent.data["pop_dispo"]) if view_parent.data["pop_dispo"] is not None else ""
        def_entrepot = str(view_parent.data["entrepot_capa"]) if view_parent.data["entrepot_capa"] is not None else ""

        self.ulysse_niv = TextInput(label="Niv Ulysse", placeholder="0 à 20", default=def_ulysse, required=True)
        self.caserne_lvl = TextInput(label="Niv Caserne", placeholder="1 à 30", default=def_caserne, required=True)
        self.pop_dispo = TextInput(label="Population Disponible", placeholder="Ex: 2400", default=def_pop, required=True)
        self.entrepot_capa = TextInput(label="Taille de l'Entrepôt", placeholder="Capacité max (max 30600)", default=def_entrepot, required=True)

        self.add_item(self.ulysse_niv)
        self.add_item(self.caserne_lvl)
        self.add_item(self.pop_dispo)
        self.add_item(self.entrepot_capa)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            ulysse = int(self.ulysse_niv.value)
            caserne = int(self.caserne_lvl.value)
            pop = int(self.pop_dispo.value)
            entrepot = int(self.entrepot_capa.value)
        except ValueError:
            await interaction.response.send_message("❌ Erreur : Veuillez entrer uniquement des chiffres valides.", ephemeral=True)
            return

        if not (0 <= ulysse <= 20) or not (1 <= caserne <= 30) or not (1 <= entrepot <= 30600):
            await interaction.response.send_message("❌ Erreur : Valeurs hors limites.", ephemeral=True)
            return

        self.view_parent.data["ulysse_niv"] = ulysse
        self.view_parent.data["caserne_lvl"] = caserne
        self.view_parent.data["pop_dispo"] = pop
        self.view_parent.data["entrepot_capa"] = entrepot
        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


class ModalUlysseRecherches(Modal, title="Configuration 2 : Recherches"):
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


class ModalUlysseBonus(Modal, title="Configuration 3 : Bonus & Sorts"):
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


class UlysseView(View):
    def __init__(self, author):
        super().__init__(timeout=300)
        self.author = author
        self.data = {
            "ulysse_niv": None, "caserne_lvl": None, "pop_dispo": None, "entrepot_capa": None,
            "instructeur": "Non", "conscription": "Non", "grand_armement": "Non",
            "augmentation_naissances": "Non", "entrainement_spartiate": "Non", 
            "fureur": 0, "bonus_recrutement": 0.0
        }

    def calculer_resultats(self) -> dict:
        if self.data["pop_dispo"] is None or self.data["caserne_lvl"] is None or self.data["ulysse_niv"] is None or self.data["entrepot_capa"] is None:
            return {"nb_unites": 0, "bois": 0, "pierre": 0, "argent": 0, "temps_str": "0m 0s", "or_detail_str": "0 Or", "max_entrepot": 0, "files_str": "0"}

        pop = self.data["pop_dispo"]
        caserne_lvl = max(1, min(30, self.data["caserne_lvl"]))
        niv_ulysse = self.data["ulysse_niv"]
        entrepot_capa = max(1, min(30600, self.data["entrepot_capa"]))
        
        nb_unites = math.floor(pop / EPEE_POP)
        pourcentage_reduction = 0 if niv_ulysse == 0 else (22 + (2 * (niv_ulysse - 1)))
        facteur_hero = 1.0 - (pourcentage_reduction / 100.0)

        cost_bois = EPEE_BOIS * facteur_hero
        cost_pierre = EPEE_PIERRE * facteur_hero
        cost_argent = EPEE_ARGENT * facteur_hero

        bois_total = nb_unites * cost_bois
        pierre_total = nb_unites * cost_pierre
        argent_total = nb_unites * cost_argent

        max_u_bois = math.floor(entrepot_capa / cost_bois) if cost_bois > 0 else float('inf')
        max_u_pierre = math.floor(entrepot_capa / cost_pierre) if cost_pierre > 0 else float('inf')
        max_u_argent = math.floor(entrepot_capa / cost_argent) if cost_argent > 0 else float('inf')
        max_entrepot = min(max_u_bois, max_u_pierre, max_u_argent)
        if max_entrepot == float('inf'):
            max_entrepot = nb_unites

        temps_unit_sec = EPEE_TEMPS_BASE * facteur_hero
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

        if max_entrepot > 0 and nb_unites > 0:
            nb_full = nb_unites // max_entrepot
            reste = nb_unites % max_entrepot
            total_files = nb_full + (1 if reste > 0 else 0)

            files_str = f"{total_files} file(s) ({nb_full}x {max_entrepot} Épées + 1x {reste} Épées)" if (reste > 0 and nb_full > 0) else (f"{nb_full} file(s) ({nb_full}x {max_entrepot} Épées)" if nb_full > 0 else f"1 file ({reste} Épées)")

            or_full = calculer_or_par_file(temps_final_par_unite_sec * max_entrepot)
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

        return {
            "nb_unites": nb_unites, "bois": int(bois_total), "pierre": int(pierre_total), 
            "argent": int(argent_total), "temps_str": temps_formate, 
            "or_detail_str": or_detail_str, "max_entrepot": max_entrepot, "files_str": files_str
        }

    def generer_embed(self) -> discord.Embed:
        res = self.calculer_resultats()
        def emoji(val): return "✅" if str(val).lower() in ["oui", "o", "yes", "y"] else "❌"

        embed = discord.Embed(title="SIMULATEUR DE PRODUCTION -\nCOMBATTANT À L'ÉPÉE", description="Veuillez renseigner vos informations via les boutons ci-dessous.", color=discord.Color.from_rgb(192, 57, 43))
        embed.set_thumbnail(url=IMAGE_URL_ULYSSE)
        
        config_txt = (
            f"• **Niv Ulysse :** `{self.data['ulysse_niv'] if self.data['ulysse_niv'] is not None else 'Non défini'}`\n"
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
            f"• **Combattants à l'épée fabricables :** `{res['nb_unites']}`\n"
            f"• **Épées par entrepôt plein :** `{res['max_entrepot']} Épées`\n"
            f"• **Ordres à lancer :** `{res['files_str']}`\n"
            f"• **Bois nécessaire :** `{res['bois']:,}`\n"
            f"• **Pierre nécessaire :** `{res['pierre']:,}`\n"
            f"• **Argent nécessaire :** `{res['argent']:,}`\n"
            f"• **Temps total cumulé :** `{res['temps_str']}`\n"
            f"• **Coût total en Or :** `{res['or_detail_str']}`"
        )
        embed.add_field(name="Résultats des calculs", value=resultats_txt, inline=False)
        embed.set_footer(text="Module Ulysse • Grepolis fr184 (x3)")
        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user != self.author:
            await interaction.response.send_message("❌ Vous ne pouvez pas modifier cette configuration.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Configuration 1 (Ville & Héros)", style=discord.ButtonStyle.primary)
    async def btn_config1(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalUlyssePrincipal(self))

    @discord.ui.button(label="Configuration 2 (Recherches)", style=discord.ButtonStyle.secondary)
    async def btn_config2(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalUlysseRecherches(self))

    @discord.ui.button(label="Configuration 3 (Bonus & Sorts)", style=discord.ButtonStyle.secondary)
    async def btn_config3(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalUlysseBonus(self))


# ==============================================================================
# 2. SECTION CHIRON (HOPLITE)
# ==============================================================================

class ModalChironPrincipal(Modal, title="Configuration 1 : Ville & Héros"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent
        def_chiron = str(view_parent.data["chiron_niv"]) if view_parent.data["chiron_niv"] is not None else ""
        def_caserne = str(view_parent.data["caserne_lvl"]) if view_parent.data["caserne_lvl"] is not None else ""
        def_pop = str(view_parent.data["pop_dispo"]) if view_parent.data["pop_dispo"] is not None else ""
        def_entrepot = str(view_parent.data["entrepot_capa"]) if view_parent.data["entrepot_capa"] is not None else ""

        self.chiron_niv = TextInput(label="Niv Chiron", placeholder="0 à 20", default=def_chiron, required=True)
        self.caserne_lvl = TextInput(label="Niv Caserne", placeholder="1 à 30", default=def_caserne, required=True)
        self.pop_dispo = TextInput(label="Population Disponible", placeholder="Ex: 2400", default=def_pop, required=True)
        self.entrepot_capa = TextInput(label="Taille de l'Entrepôt", placeholder="Capacité max (max 30600)", default=def_entrepot, required=True)

        self.add_item(self.chiron_niv)
        self.add_item(self.caserne_lvl)
        self.add_item(self.pop_dispo)
        self.add_item(self.entrepot_capa)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            chiron = int(self.chiron_niv.value)
            caserne = int(self.caserne_lvl.value)
            pop = int(self.pop_dispo.value)
            entrepot = int(self.entrepot_capa.value)
        except ValueError:
            await interaction.response.send_message("❌ Erreur : Veuillez entrer uniquement des chiffres valides.", ephemeral=True)
            return

        if not (0 <= chiron <= 20) or not (1 <= caserne <= 30) or not (1 <= entrepot <= 30600):
            await interaction.response.send_message("❌ Erreur : Valeurs hors limites.", ephemeral=True)
            return

        self.view_parent.data["chiron_niv"] = chiron
        self.view_parent.data["caserne_lvl"] = caserne
        self.view_parent.data["pop_dispo"] = pop
        self.view_parent.data["entrepot_capa"] = entrepot
        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


class ModalChironRecherches(Modal, title="Configuration 2 : Recherches"):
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


class ModalChironBonus(Modal, title="Configuration 3 : Bonus & Sorts"):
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


class ChironView(View):
    def __init__(self, author):
        super().__init__(timeout=300)
        self.author = author
        self.data = {
            "chiron_niv": None, "caserne_lvl": None, "pop_dispo": None, "entrepot_capa": None,
            "instructeur": "Non", "conscription": "Non", "grand_armement": "Non",
            "augmentation_naissances": "Non", "entrainement_spartiate": "Non", 
            "fureur": 0, "bonus_recrutement": 0.0
        }

    def calculer_resultats(self) -> dict:
        if self.data["pop_dispo"] is None or self.data["caserne_lvl"] is None or self.data["chiron_niv"] is None or self.data["entrepot_capa"] is None:
            return {"nb_unites": 0, "bois": 0, "pierre": 0, "argent": 0, "temps_str": "0m 0s", "or_detail_str": "0 Or", "max_entrepot": 0, "files_str": "0"}

        pop = self.data["pop_dispo"]
        caserne_lvl = max(1, min(30, self.data["caserne_lvl"]))
        niv_chiron = self.data["chiron_niv"]
        entrepot_capa = max(1, min(30600, self.data["entrepot_capa"]))
        
        nb_unites = math.floor(pop / HOPLITE_POP)
        pourcentage_reduction = 0 if niv_chiron == 0 else (22 + (2 * (niv_chiron - 1)))
        facteur_hero = 1.0 - (pourcentage_reduction / 100.0)

        cost_bois = HOPLITE_BOIS * facteur_hero
        cost_pierre = HOPLITE_PIERRE * facteur_hero
        cost_argent = HOPLITE_ARGENT * facteur_hero

        bois_total = nb_unites * cost_bois
        pierre_total = nb_unites * cost_pierre
        argent_total = nb_unites * cost_argent

        max_u_bois = math.floor(entrepot_capa / cost_bois) if cost_bois > 0 else float('inf')
        max_u_pierre = math.floor(entrepot_capa / cost_pierre) if cost_pierre > 0 else float('inf')
        max_u_argent = math.floor(entrepot_capa / cost_argent) if cost_argent > 0 else float('inf')
        max_entrepot = min(max_u_bois, max_u_pierre, max_u_argent)
        if max_entrepot == float('inf'):
            max_entrepot = nb_unites

        temps_unit_sec = HOPLITE_TEMPS_BASE * facteur_hero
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

        if max_entrepot > 0 and nb_unites > 0:
            nb_full = nb_unites // max_entrepot
            reste = nb_unites % max_entrepot
            total_files = nb_full + (1 if reste > 0 else 0)

            files_str = f"{total_files} file(s) ({nb_full}x {max_entrepot} Hoplites + 1x {reste} Hoplites)" if (reste > 0 and nb_full > 0) else (f"{nb_full} file(s) ({nb_full}x {max_entrepot} Hoplites)" if nb_full > 0 else f"1 file ({reste} Hoplites)")

            or_full = calculer_or_par_file(temps_final_par_unite_sec * max_entrepot)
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

        return {
            "nb_unites": nb_unites, "bois": int(bois_total), "pierre": int(pierre_total), 
            "argent": int(argent_total), "temps_str": temps_formate, 
            "or_detail_str": or_detail_str, "max_entrepot": max_entrepot, "files_str": files_str
        }

    def generer_embed(self) -> discord.Embed:
        res = self.calculer_resultats()
        def emoji(val): return "✅" if str(val).lower() in ["oui", "o", "yes", "y"] else "❌"

        embed = discord.Embed(title="SIMULATEUR DE PRODUCTION -\nHOPLITE", description="Veuillez renseigner vos informations via les boutons ci-dessous.", color=discord.Color.from_rgb(192, 57, 43))
        embed.set_thumbnail(url=IMAGE_URL_CHIRON)
        
        config_txt = (
            f"• **Niv Chiron :** `{self.data['chiron_niv'] if self.data['chiron_niv'] is not None else 'Non défini'}`\n"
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
            f"• **Hoplites fabricables :** `{res['nb_unites']}`\n"
            f"• **Hoplites par entrepôt plein :** `{res['max_entrepot']} Hoplites`\n"
            f"• **Ordres à lancer :** `{res['files_str']}`\n"
            f"• **Bois nécessaire :** `{res['bois']:,}`\n"
            f"• **Pierre nécessaire :** `{res['pierre']:,}`\n"
            f"• **Argent nécessaire :** `{res['argent']:,}`\n"
            f"• **Temps total cumulé :** `{res['temps_str']}`\n"
            f"• **Coût total en Or :** `{res['or_detail_str']}`"
        )
        embed.add_field(name="Résultats des calculs", value=resultats_txt, inline=False)
        embed.set_footer(text="Module Chiron • Grepolis fr184 (x3)")
        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user != self.author:
            await interaction.response.send_message("❌ Vous ne pouvez pas modifier cette configuration.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Configuration 1 (Ville & Héros)", style=discord.ButtonStyle.primary)
    async def btn_config1(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalChironPrincipal(self))

    @discord.ui.button(label="Configuration 2 (Recherches)", style=discord.ButtonStyle.secondary)
    async def btn_config2(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalChironRecherches(self))

    @discord.ui.button(label="Configuration 3 (Bonus & Sorts)", style=discord.ButtonStyle.secondary)
    async def btn_config3(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalChironBonus(self))


# ==============================================================================
# 3. SECTION PHILOCTÈTE (ARCHER)
# ==============================================================================

class ModalPhiloctetePrincipal(Modal, title="Configuration 1 : Ville & Héros"):
    def __init__(self, view_parent):
        super().__init__()
        self.view_parent = view_parent
        def_philoctete = str(view_parent.data["philoctete_niv"]) if view_parent.data["philoctete_niv"] is not None else ""
        def_caserne = str(view_parent.data["caserne_lvl"]) if view_parent.data["caserne_lvl"] is not None else ""
        def_pop = str(view_parent.data["pop_dispo"]) if view_parent.data["pop_dispo"] is not None else ""
        def_entrepot = str(view_parent.data["entrepot_capa"]) if view_parent.data["entrepot_capa"] is not None else ""

        self.philoctete_niv = TextInput(label="Niv Philoctète", placeholder="0 à 20", default=def_philoctete, required=True)
        self.caserne_lvl = TextInput(label="Niv Caserne", placeholder="1 à 30", default=def_caserne, required=True)
        self.pop_dispo = TextInput(label="Population Disponible", placeholder="Ex: 2400", default=def_pop, required=True)
        self.entrepot_capa = TextInput(label="Taille de l'Entrepôt", placeholder="Capacité max (max 30600)", default=def_entrepot, required=True)

        self.add_item(self.philoctete_niv)
        self.add_item(self.caserne_lvl)
        self.add_item(self.pop_dispo)
        self.add_item(self.entrepot_capa)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            philoctete = int(self.philoctete_niv.value)
            caserne = int(self.caserne_lvl.value)
            pop = int(self.pop_dispo.value)
            entrepot = int(self.entrepot_capa.value)
        except ValueError:
            await interaction.response.send_message("❌ Erreur : Veuillez entrer uniquement des chiffres valides.", ephemeral=True)
            return

        if not (0 <= philoctete <= 20) or not (1 <= caserne <= 30) or not (1 <= entrepot <= 30600):
            await interaction.response.send_message("❌ Erreur : Valeurs hors limites.", ephemeral=True)
            return

        self.view_parent.data["philoctete_niv"] = philoctete
        self.view_parent.data["caserne_lvl"] = caserne
        self.view_parent.data["pop_dispo"] = pop
        self.view_parent.data["entrepot_capa"] = entrepot
        await interaction.response.edit_message(embed=self.view_parent.generer_embed(), view=self.view_parent)


class ModalPhilocteteRecherches(Modal, title="Configuration 2 : Recherches"):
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


class ModalPhilocteteBonus(Modal, title="Configuration 3 : Bonus & Sorts"):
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


class PhilocteteView(View):
    def __init__(self, author):
        super().__init__(timeout=300)
        self.author = author
        self.data = {
            "philoctete_niv": None, "caserne_lvl": None, "pop_dispo": None, "entrepot_capa": None,
            "instructeur": "Non", "conscription": "Non", "grand_armement": "Non",
            "augmentation_naissances": "Non", "entrainement_spartiate": "Non", 
            "fureur": 0, "bonus_recrutement": 0.0
        }

    def calculer_resultats(self) -> dict:
        if self.data["pop_dispo"] is None or self.data["caserne_lvl"] is None or self.data["philoctete_niv"] is None or self.data["entrepot_capa"] is None:
            return {"nb_unites": 0, "bois": 0, "pierre": 0, "argent": 0, "temps_str": "0m 0s", "or_detail_str": "0 Or", "max_entrepot": 0, "files_str": "0"}

        pop = self.data["pop_dispo"]
        caserne_lvl = max(1, min(30, self.data["caserne_lvl"]))
        niv_philoctete = self.data["philoctete_niv"]
        entrepot_capa = max(1, min(30600, self.data["entrepot_capa"]))
        
        nb_unites = math.floor(pop / ARCHER_POP)
        pourcentage_reduction = 0 if niv_philoctete == 0 else (22 + (2 * (niv_philoctete - 1)))
        facteur_hero = 1.0 - (pourcentage_reduction / 100.0)

        cost_bois = ARCHER_BOIS * facteur_hero
        cost_pierre = ARCHER_PIERRE * facteur_hero
        cost_argent = ARCHER_ARGENT * facteur_hero

        bois_total = nb_unites * cost_bois
        pierre_total = nb_unites * cost_pierre
        argent_total = nb_unites * cost_argent

        max_u_bois = math.floor(entrepot_capa / cost_bois) if cost_bois > 0 else float('inf')
        max_u_pierre = math.floor(entrepot_capa / cost_pierre) if cost_pierre > 0 else float('inf')
        max_u_argent = math.floor(entrepot_capa / cost_argent) if cost_argent > 0 else float('inf')
        max_entrepot = min(max_u_bois, max_u_pierre, max_u_argent)
        if max_entrepot == float('inf'):
            max_entrepot = nb_unites

        temps_unit_sec = ARCHER_TEMPS_BASE * facteur_hero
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

        if max_entrepot > 0 and nb_unites > 0:
            nb_full = nb_unites // max_entrepot
            reste = nb_unites % max_entrepot
            total_files = nb_full + (1 if reste > 0 else 0)

            files_str = f"{total_files} file(s) ({nb_full}x {max_entrepot} Archers + 1x {reste} Archers)" if (reste > 0 and nb_full > 0) else (f"{nb_full} file(s) ({nb_full}x {max_entrepot} Archers)" if nb_full > 0 else f"1 file ({reste} Archers)")

            or_full = calculer_or_par_file(temps_final_par_unite_sec * max_entrepot)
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

        return {
            "nb_unites": nb_unites, "bois": int(bois_total), "pierre": int(pierre_total), 
            "argent": int(argent_total), "temps_str": temps_formate, 
            "or_detail_str": or_detail_str, "max_entrepot": max_entrepot, "files_str": files_str
        }

    def generer_embed(self) -> discord.Embed:
        res = self.calculer_resultats()
        def emoji(val): return "✅" if str(val).lower() in ["oui", "o", "yes", "y"] else "❌"

        embed = discord.Embed(title="SIMULATEUR DE PRODUCTION -\nARCHER", description="Veuillez renseigner vos informations via les boutons ci-dessous.", color=discord.Color.from_rgb(192, 57, 43))
        embed.set_thumbnail(url=IMAGE_URL_PHILOCTETE)
        
        config_txt = (
            f"• **Niv Philoctète :** `{self.data['philoctete_niv'] if self.data['philoctete_niv'] is not None else 'Non défini'}`\n"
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
            f"• **Archers fabricables :** `{res['nb_unites']}`\n"
            f"• **Archers par entrepôt plein :** `{res['max_entrepot']} Archers`\n"
            f"• **Ordres à lancer :** `{res['files_str']}`\n"
            f"• **Bois nécessaire :** `{res['bois']:,}`\n"
            f"• **Pierre nécessaire :** `{res['pierre']:,}`\n"
            f"• **Argent nécessaire :** `{res['argent']:,}`\n"
            f"• **Temps total cumulé :** `{res['temps_str']}`\n"
            f"• **Coût total en Or :** `{res['or_detail_str']}`"
        )
        embed.add_field(name="Résultats des calculs", value=resultats_txt, inline=False)
        embed.set_footer(text="Module Philoctète • Grepolis fr184 (x3)")
        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user != self.author:
            await interaction.response.send_message("❌ Vous ne pouvez pas modifier cette configuration.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Configuration 1 (Ville & Héros)", style=discord.ButtonStyle.primary)
    async def btn_config1(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalPhiloctetePrincipal(self))

    @discord.ui.button(label="Configuration 2 (Recherches)", style=discord.ButtonStyle.secondary)
    async def btn_config2(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalPhilocteteRecherches(self))

    @discord.ui.button(label="Configuration 3 (Bonus & Sorts)", style=discord.ButtonStyle.secondary)
    async def btn_config3(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalPhilocteteBonus(self))


# ==============================================================================
# COG DISCORD UNIQUE (COMMANDES /ulysse, /chiron, ET /philoctete)
# ==============================================================================

class ProdTerSpeCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ulysse", description="Calculer la production de combattants à l'épée avec le héros Ulysse")
    async def ulysse(self, interaction: discord.Interaction):
        view = UlysseView(interaction.user)
        await interaction.response.send_message(embed=view.generer_embed(), view=view)

    @app_commands.command(name="chiron", description="Calculer la production de hoplites avec le héros Chiron")
    async def chiron(self, interaction: discord.Interaction):
        view = ChironView(interaction.user)
        await interaction.response.send_message(embed=view.generer_embed(), view=view)

    @app_commands.command(name="philoctete", description="Calculer la production d'archers avec le héros Philoctète")
    async def philoctete(self, interaction: discord.Interaction):
        view = PhilocteteView(interaction.user)
        await interaction.response.send_message(embed=view.generer_embed(), view=view)


async def setup(bot):
    await bot.add_cog(ProdTerSpeCog(bot))
