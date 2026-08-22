import re
from datetime import datetime, timedelta
import discord
from discord import app_commands
from discord.ext import commands
from discord.ui import View, Button, Modal, TextInput

# ==============================================================================
# FONCTIONS UTILITAIRES
# ==============================================================================

def calculer_fin_p2(date_debut_str: str) -> tuple[str, str]:
    """Calcule le début et la fin de P2 (+12h)."""
    match = re.search(r'(\d{1,2})/(\d{1,2})/(\d{2,4})\s*(?:à|a|\s)?\s*(\d{1,2}):(\d{1,2})(?::(\d{1,2}))?', date_debut_str)
    if not match:
        return date_debut_str, "Non spécifiée (+12h)"

    jour, mois, annee, heure, minute, seconde = match.groups()
    seconde = seconde if seconde else "00"
    annee_int = int(annee) + (2000 if int(annee) < 100 else 0)

    try:
        dt_debut = datetime(annee_int, int(mois), int(jour), int(heure), int(minute), int(seconde))
        dt_fin = dt_debut + timedelta(hours=12)
        return dt_debut.strftime("%d/%m/%Y à %H:%M:%S"), dt_fin.strftime("%d/%m/%Y à %H:%M:%S")
    except ValueError:
        return date_debut_str, "Date invalide"


def additionner_troupes_structurees(liste_soutiens_dict):
    """Calcule le total par type d'unité de défense demandé à partir des dictionnaires de soutien."""
    totaux = {
        "Combattants à l'épée": 0,
        "Archers": 0,
        "Hoplites": 0,
        "Chars": 0,
        "Birèmes": 0,
        "Trières": 0
    }

    for soutien in liste_soutiens_dict.values():
        for unite, qte_str in soutien.items():
            if not qte_str:
                continue
            match = re.search(r'\d+', qte_str)
            if match:
                qte = int(match.group(0))
                if unite in totaux:
                    totaux[unite] += qte

    lignes = [f"`{qte} {unite}`" for unite, qte in totaux.items() if qte > 0]
    if not lignes:
        return "`Aucune troupe enregistrée`"
    return ", ".join(lignes)


def recuperer_infos_completes_ville(bot, town_input: str) -> dict:
    """Extraie automatiquement la ville, le joueur, l'alliance et les coords depuis l'API Grepolis."""
    match = re.search(r'\d+', town_input)
    info = {
        "town_id": match.group(0) if match else "00000",
        "name": "Inconnue",
        "points": "N/A",
        "coords": "N/A",
        "player": "Inconnu",
        "alliance": "Sans alliance"
    }

    if not match:
        return info

    town_id = match.group(0)
    grepo_cog = bot.get_cog("GrepolisAPI")
    
    if grepo_cog:
        towns_data = grepo_cog._get_data("towns")
        players_data = grepo_cog._get_data("players")
        alliances_data = grepo_cog._get_data("alliances")

        if towns_data:
            import urllib.parse
            for row in towns_data:
                if len(row) >= 7 and row[0] == town_id:
                    player_id = row[1]
                    info["name"] = urllib.parse.unquote_plus(row[2])
                    
                    try:
                        x, y = int(row[3]), int(row[4])
                        mer = f"M{x // 100}{y // 100}"
                        info["coords"] = f"{mer} ({x}/{y})"
                    except (ValueError, IndexError):
                        info["coords"] = "N/A"

                    info["points"] = row[6] if len(row) > 6 else "N/A"

                    if players_data and player_id:
                        for p_row in players_data:
                            if len(p_row) >= 3 and p_row[0] == player_id:
                                info["player"] = urllib.parse.unquote_plus(p_row[1])
                                ally_id = p_row[2]
                                
                                if ally_id and ally_id != "0" and alliances_data:
                                    for a_row in alliances_data:
                                        if len(a_row) >= 2 and a_row[0] == ally_id:
                                            info["alliance"] = urllib.parse.unquote_plus(a_row[1])
                                            break
                                break
                    break
    return info


# ==============================================================================
# 1. MODALS
# ==============================================================================

class ModalPage1(Modal, title="Page 1/3 : Cible & Horaires"):
    def __init__(self, setup_view):
        super().__init__()
        self.setup_view = setup_view

        self.ville = TextInput(
            label="BBCode ou ID de la Ville :", 
            placeholder="Ex: [town]3075[/town] ou 3075", 
            default=setup_view.data["ville_raw"] or None,
            required=True
        )
        self.p2_debut = TextInput(
            label="Début P2 (JJ/MM/AA HH:MM:SS) :", 
            placeholder="Ex: 08/08/26 11:34:56", 
            default=setup_view.data["p2_debut_raw"] or None,
            required=True
        )

        self.add_item(self.ville)
        self.add_item(self.p2_debut)

    async def on_submit(self, interaction: discord.Interaction):
        self.setup_view.data["ville_raw"] = self.ville.value
        
        api_info = recuperer_infos_completes_ville(interaction.client, self.ville.value)
        self.setup_view.data["town_id"] = api_info["town_id"]
        self.setup_view.data["town_name"] = api_info["name"]
        self.setup_view.data["town_points"] = api_info["points"]
        self.setup_view.data["coords"] = api_info["coords"]
        self.setup_view.data["joueur"] = api_info["player"]
        self.setup_view.data["alliance"] = api_info["alliance"]

        self.setup_view.data["p2_debut_raw"] = self.p2_debut.value
        p1, p2 = calculer_fin_p2(self.p2_debut.value)
        self.setup_view.data["p2_debut"] = p1
        self.setup_view.data["p2_fin"] = p2

        await interaction.response.edit_message(embed=self.setup_view.generer_embed_preview(), view=self.setup_view)


class ModalPage2(Modal, title="Page 2/3 : Défense & Bâtiments"):
    def __init__(self, setup_view):
        super().__init__()
        self.setup_view = setup_view

        rempart_def = str(setup_view.data["rempart"]) if setup_view.page2_filled else None
        tour_def = setup_view.data["tour"] if setup_view.page2_filled else None
        belier_def = setup_view.data["belier"] if setup_view.page2_filled else None
        phalange_def = setup_view.data["phalange"] if setup_view.page2_filled else None

        self.rempart = TextInput(label="Niveau du Rempart :", placeholder="Ex: 20", default=rempart_def, required=True)
        self.tour = TextInput(label="Tour (Oui / Non) :", placeholder="Ex: Non", default=tour_def, required=True)
        self.belier = TextInput(label="Bélier (Oui / Non) :", placeholder="Ex: Oui", default=belier_def, required=True)
        self.phalange = TextInput(label="Phalange (Oui / Non) :", placeholder="Ex: Oui", default=phalange_def, required=True)

        self.add_item(self.rempart)
        self.add_item(self.tour)
        self.add_item(self.belier)
        self.add_item(self.phalange)

    async def on_submit(self, interaction: discord.Interaction):
        self.setup_view.page2_filled = True
        try:
            self.setup_view.data["rempart"] = int(self.rempart.value)
        except ValueError:
            self.setup_view.data["rempart"] = 20

        self.setup_view.data["tour"] = self.tour.value
        self.setup_view.data["belier"] = self.belier.value
        self.setup_view.data["phalange"] = self.phalange.value

        await interaction.response.edit_message(embed=self.setup_view.generer_embed_preview(), view=self.setup_view)


class ModalPage3(Modal, title="Page 3/3 : Divinité, Héros & Besoins"):
    def __init__(self, setup_view):
        super().__init__()
        self.setup_view = setup_view

        divinite_def = setup_view.data["divinite"] if setup_view.page3_filled else None
        heros_def = setup_view.data["heros"] if setup_view.page3_filled else None
        besoin_ter_def = setup_view.data["besoin_ter"] if setup_view.page3_filled else None
        besoin_nav_def = setup_view.data["besoin_nav"] if setup_view.page3_filled else None

        self.divinite = TextInput(label="Divinité :", placeholder="Ex: Athéna", default=divinite_def, required=True)
        self.heros = TextInput(label="Héros & Niveau :", placeholder="Ex: Léonidas Niv 20 ou Aucun", default=heros_def, required=True)
        self.besoin_ter = TextInput(label="Besoin Terrestre (Oui / Non) :", placeholder="Ex: Oui", default=besoin_ter_def, required=True)
        self.besoin_nav = TextInput(label="Besoin Naval (Oui / Non) :", placeholder="Ex: Oui", default=besoin_nav_def, required=True)

        self.add_item(self.divinite)
        self.add_item(self.heros)
        self.add_item(self.besoin_ter)
        self.add_item(self.besoin_nav)

    async def on_submit(self, interaction: discord.Interaction):
        self.setup_view.page3_filled = True
        self.setup_view.data["divinite"] = self.divinite.value
        self.setup_view.data["heros"] = self.heros.value
        self.setup_view.data["besoin_ter"] = self.besoin_ter.value
        self.setup_view.data["besoin_nav"] = self.besoin_nav.value

        await interaction.response.edit_message(embed=self.setup_view.generer_embed_preview(), view=self.setup_view)


# ==============================================================================
# 2. VUE DE CONFIGURATION PAR ÉTAPES
# ==============================================================================

class SetupRevolteView(View):
    def __init__(self, author):
        super().__init__(timeout=300)
        self.author = author
        self.page2_filled = False
        self.page3_filled = False

        self.data = {
            "joueur": "Auto-détecté",
            "alliance": "Auto-détectée",
            "ville_raw": "",
            "town_id": "00000",
            "town_name": "Non renseignée",
            "town_points": "0",
            "coords": "Non renseignées",
            "p2_debut_raw": "",
            "p2_debut": "Non renseigné",
            "p2_fin": "Non renseigné",
            "rempart": 20,
            "tour": "Non",
            "belier": "Oui",
            "phalange": "Oui",
            "divinite": "Athéna",
            "heros": "Aucun",
            "besoin_ter": "Oui",
            "besoin_nav": "Oui"
        }

    def generer_embed_preview(self) -> discord.Embed:
        def emoji(val):
            return "✅" if val.lower() == "oui" else "❌" if val.lower() == "non" else f"`{val}`"

        embed = discord.Embed(
            title="CONFIGURATION DE LA RÉVOLTE P2", 
            description="Entrez l'ID ou le BBCode de la ville dans la Page 1 pour charger automatiquement le joueur et l'alliance.", 
            color=discord.Color.blue()
        )
        
        page1_txt = (
            f"**BBCode / ID Ville :** `{self.data['ville_raw'] or 'Non renseigné'}`\n"
            f"**Joueur détecté :** `{self.data['joueur']}`\n"
            f"**Alliance détectée :** `{self.data['alliance']}`\n"
            f"**Date début P2 :** `{self.data['p2_debut']}`\n"
            f"**Date fin P2 :** `{self.data['p2_fin']}`"
        )
        embed.add_field(name="Page 1 : Cible & Horaires", value=page1_txt, inline=False)

        embed.add_field(
            name="Page 2 : Défense & Bâtiments", 
            value=(
                f"**Rempart :** `{self.data['rempart']}`\n"
                f"**Tour :** {emoji(self.data['tour'])}\n"
                f"**Bélier :** {emoji(self.data['belier'])}\n"
                f"**Phalange :** {emoji(self.data['phalange'])}"
            ), 
            inline=False
        )
        embed.add_field(
            name="Page 3 : Divinité, Héros & Besoins", 
            value=(
                f"**Divinité :** `{self.data['divinite']}`\n"
                f"**Héros :** `{self.data['heros']}`\n"
                f"**Besoin Terrestre :** {emoji(self.data['besoin_ter'])}\n"
                f"**Besoin Naval :** {emoji(self.data['besoin_nav'])}"
            ), 
            inline=False
        )
        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user != self.author:
            await interaction.response.send_message("Vous ne pouvez pas modifier cette configuration.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Page 1: Cible", style=discord.ButtonStyle.secondary, row=0)
    async def btn_page1(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalPage1(self))

    @discord.ui.button(label="Page 2: Défense", style=discord.ButtonStyle.secondary, row=0)
    async def btn_page2(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalPage2(self))

    @discord.ui.button(label="Page 3: Divinité & Besoins", style=discord.ButtonStyle.secondary, row=0)
    async def btn_page3(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalPage3(self))

    @discord.ui.button(label="PUBLIER L'ALERTE", style=discord.ButtonStyle.success, row=1)
    async def btn_publier(self, interaction: discord.Interaction, button: Button):
        view_finale = RevolteFinaleView(self.data)
        await interaction.channel.send(embed=view_finale.generer_embed(), view=view_finale)
        await interaction.response.send_message("✅ Votre alerte de révolte a été publiée dans le salon !", ephemeral=True)


# ==============================================================================
# 3. VUE INTERACTIVE FINALE
# ==============================================================================

class ModalSoutienTerrestre(Modal, title="Soutien Terrestre"):
    def __init__(self, finale_view):
        super().__init__()
        self.finale_view = finale_view

        self.epee = TextInput(label="Combattants à l'épée", placeholder="Ex: 500", required=False)
        self.archer = TextInput(label="Archers", placeholder="Ex: 300", required=False)
        self.hoplite = TextInput(label="Hoplites", placeholder="Ex: 400", required=False)
        self.char = TextInput(label="Chars", placeholder="Ex: 50", required=False)

        self.add_item(self.epee)
        self.add_item(self.archer)
        self.add_item(self.hoplite)
        self.add_item(self.char)

    async def on_submit(self, interaction: discord.Interaction):
        user_id = interaction.user.id
        user_tag = interaction.user.mention

        if user_id not in self.finale_view.soutiens:
            self.finale_view.soutiens[user_id] = {
                "tag": user_tag,
                "Combattants à l'épée": "",
                "Archers": "",
                "Hoplites": "",
                "Chars": "",
                "Birèmes": "",
                "Trières": ""
            }

        self.finale_view.soutiens[user_id]["Combattants à l'épée"] = self.epee.value
        self.finale_view.soutiens[user_id]["Archers"] = self.archer.value
        self.finale_view.soutiens[user_id]["Hoplites"] = self.hoplite.value
        self.finale_view.soutiens[user_id]["Chars"] = self.char.value

        await interaction.response.edit_message(embed=self.finale_view.generer_embed(), view=self.finale_view)


class ModalSoutienNaval(Modal, title="Soutien Naval"):
    def __init__(self, finale_view):
        super().__init__()
        self.finale_view = finale_view

        self.birieme = TextInput(label="Birèmes", placeholder="Ex: 200", required=False)
        self.triere = TextInput(label="Trières", placeholder="Ex: 50", required=False)

        self.add_item(self.birieme)
        self.add_item(self.triere)

    async def on_submit(self, interaction: discord.Interaction):
        user_id = interaction.user.id
        user_tag = interaction.user.mention

        if user_id not in self.finale_view.soutiens:
            self.finale_view.soutiens[user_id] = {
                "tag": user_tag,
                "Combattants à l'épée": "",
                "Archers": "",
                "Hoplites": "",
                "Chars": "",
                "Birèmes": "",
                "Trières": ""
            }

        self.finale_view.soutiens[user_id]["Birèmes"] = self.birieme.value
        self.finale_view.soutiens[user_id]["Trières"] = self.triere.value

        await interaction.response.edit_message(embed=self.finale_view.generer_embed(), view=self.finale_view)


class RevolteFinaleView(View):
    def __init__(self, data):
        super().__init__(timeout=None)
        self.data = data
        self.soutiens = {}  # Dictionnaire stockant par user_id

    def generer_embed(self) -> discord.Embed:
        def emoji(val):
            return "✅" if val.lower() == "oui" else "❌" if val.lower() == "non" else f"`{val}`"

        embed = discord.Embed(title="DEMANDE DE SOUTIEN - RÉVOLTE P2", color=discord.Color.red())

        cible_txt = (
            f"**Nom du joueur :** `{self.data['joueur']}`\n"
            f"**Nom de l'alliance :** `{self.data['alliance']}`\n"
            f"**Ville :** `[town]{self.data['town_id']}[/town]` {self.data['town_name']} ({self.data['town_points']} pts)\n"
            f"**Coords :** `{self.data['coords']}`\n"
            f"**Date début P2 :** `{self.data['p2_debut']}`\n"
            f"**Date fin P2 :** `{self.data['p2_fin']}`"
        )
        embed.add_field(name="Informations Cible", value=cible_txt, inline=False)

        def_txt = (
            f"**Rempart :** `{self.data['rempart']}`\n"
            f"**Tour :** {emoji(self.data['tour'])}\n"
            f"**Bélier :** {emoji(self.data['belier'])}\n"
            f"**Phalange :** {emoji(self.data['phalange'])}"
        )
        embed.add_field(name="Configuration Défensive", value=def_txt, inline=False)

        div_txt = (
            f"**Divinité :** `{self.data['divinite']}`\n"
            f"**Héros :** `{self.data['heros']}`\n"
            f"**Besoin Terrestre :** {emoji(self.data['besoin_ter'])}\n"
            f"**Besoin Naval :** {emoji(self.data['besoin_nav'])}"
        )
        embed.add_field(name="Divinités & Besoins", value=div_txt, inline=False)

        if self.soutiens:
            soutien_txt = ""
            for data_user in self.soutiens.values():
                details_lignes = [f"{unite}: {qte}" for unite, qte in data_user.items() if unite != "tag" and qte]
                details_str = " | ".join(details_lignes) if details_lignes else "Aucune saisie"
                soutien_txt += f"• {data_user['tag']} ➔ `{details_str}`\n"
        else:
            soutien_txt = "*Aucun soutien enregistré pour le moment.*"

        embed.add_field(name=f"Soutiens envoyés par l'alliance ({len(self.soutiens)})", value=soutien_txt, inline=False)

        totaux_txt = additionner_troupes_structurees(self.soutiens)
        embed.add_field(name="TOTAL DE TOUTES LES TROUPES SUR LA VILLE", value=totaux_txt, inline=False)

        return embed

    @discord.ui.button(label="Rempart -1", style=discord.ButtonStyle.danger, row=0)
    async def rempart_moins(self, interaction: discord.Interaction, button: Button):
        self.data["rempart"] = max(0, self.data["rempart"] - 1)
        await interaction.response.edit_message(embed=self.generer_embed(), view=self)

    @discord.ui.button(label="Rempart +1", style=discord.ButtonStyle.success, row=0)
    async def rempart_plus(self, interaction: discord.Interaction, button: Button):
        self.data["rempart"] = min(25, self.data["rempart"] + 1)
        await interaction.response.edit_message(embed=self.generer_embed(), view=self)

    @discord.ui.button(label="Soutien Terrestre", style=discord.ButtonStyle.primary, row=1)
    async def btn_soutien_terrestre(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalSoutienTerrestre(self))

    @discord.ui.button(label="Soutien Naval", style=discord.ButtonStyle.primary, row=1)
    async def btn_soutien_naval(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(ModalSoutienNaval(self))


# ==============================================================================
# 4. COMMANDES DU COG
# ==============================================================================

class RevolteCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="revolte", description="Configurer et publier une alerte de révolte P2")
    async def revolte(self, interaction: discord.Interaction):
        setup_view = SetupRevolteView(interaction.user)
        await interaction.response.send_message(
            embed=setup_view.generer_embed_preview(), 
            view=setup_view, 
            ephemeral=True
        )

    @commands.command(name="carte", aliases=["map"])
    async def carte(self, ctx, alliance1: str, alliance2: str = None):
        async with ctx.typing():
            api_cog = self.bot.get_cog("GrepolisAPI")
            if not api_cog or not hasattr(api_cog, "generer_carte_alliances"):
                await ctx.send("❌ Module carte indisponible dans l'API.")
                return

            img_buffer = api_cog.generer_carte_alliances(alliance1, alliance2)
            if not img_buffer:
                await ctx.send("❌ Alliance non trouvée ou erreur de génération.")
                return

            file = discord.File(fp=img_buffer, filename="carte_grepolis.png")
            embed = discord.Embed(
                title=f"🗺️ Carte : {alliance1}" + (f" vs {alliance2}" if alliance2 else ""),
                description="🔴 **Rouge** : " + f"`{alliance1}`" + (f"\n🔵 **Bleu** : `{alliance2}`" if alliance2 else ""),
                color=discord.Color.gold()
            )
            embed.set_image(url="attachment://carte_grepolis.png")
            embed.set_footer(text="Généré via API Grepolis • fr184")

            await ctx.send(embed=embed, file=file)


async def setup(bot):
    await bot.add_cog(RevolteCog(bot))
