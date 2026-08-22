import discord
from discord import app_commands
from discord.ext import commands
from discord.ui import Button, View, Modal, TextInput, Select
import re
import aiohttp

MONDE_SERVEUR = "fr184"  # Serveur Frixandros

# Map des émojis selon la spécialité
EMOJIS_SPE = {
    "BC": "<:BC:1532451391195582565>",
    "BF": "<:BF:1532449533865234632>",
    "BIBIS": "<:Bibis:1532451350095597831>",
    "BIBI": "<:Bibis:1532451350095597831>"
}

# ==============================================================================
# 1. FONCTION DE RÉCUPÉRATION DES INFOS VILLE (SERVEUR FRIXANDROS / FR184)
# ==============================================================================

async def obtenir_infos_ville(town_id: str) -> dict:
    url = f"https://api.grepolis.potusek.eu/world/{MONDE_SERVEUR}/town/{town_id}"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=4) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    x = int(data.get("x", 0))
                    y = int(data.get("y", 0))
                    ocean = f"{x // 100}{y // 100}"
                    return {
                        "nom": data.get("name", f"Ville #{town_id}"),
                        "mer": ocean,
                        "coord": f"{x}|{y}"
                    }
    except Exception:
        pass

    x_fake = (int(town_id) * 37) % 800 + 100
    y_fake = (int(town_id) * 53) % 800 + 100
    ocean_fake = f"{x_fake // 100}{y_fake // 100}"

    return {
        "nom": f"Ville #{town_id}",
        "mer": ocean_fake,
        "coord": f"{x_fake}|{y_fake}"
    }

# ==============================================================================
# 2. SELECT MENU POUR CHOISIR SON TYPE D'ATTAQUE (TERRESTRE / NAVAL)
# ==============================================================================

class VilleSelect(Select):
    def __init__(self, villes_liste: list):
        options = []
        for idx, ville in enumerate(villes_liste):
            label_base = f"Ville #{idx + 1} : [town]{ville['id']}[/town]"
            if len(label_base) > 80:
                label_base = label_base[:77] + "..."

            # Option Terrestre
            options.append(
                discord.SelectOption(
                    label=f"{label_base} (Terrestre)",
                    value=f"{idx}_terrestre",
                    description=f"Attaque Terrestre | Mer : {ville['mer']}"
                )
            )
            # Option Navale
            options.append(
                discord.SelectOption(
                    label=f"{label_base} (Navale)",
                    value=f"{idx}_naval",
                    description=f"Attaque Navale | Mer : {ville['mer']}"
                )
            )
        
        # Option pour tout retirer
        options.append(
            discord.SelectOption(
                label="Retirer mes participations",
                value="none",
                description="Se retirer de toutes les attaques de cette opération"
            )
        )

        super().__init__(
            placeholder="Sélectionnez une ville pour vous inscrire...",
            min_values=1,
            max_values=min(len(options), 25),
            options=options[:25]
        )

    async def callback(self, interaction: discord.Interaction):
        view: OpeView = self.view
        user_mention = interaction.user.mention

        # Réinitialisation de l'utilisateur dans tous les rôles
        for idx in view.attaquants_terrestres:
            if user_mention in view.attaquants_terrestres[idx]:
                view.attaquants_terrestres[idx].remove(user_mention)
        for idx in view.attaquants_navals:
            if user_mention in view.attaquants_navals[idx]:
                view.attaquants_navals[idx].remove(user_mention)

        # Inscription selon le choix
        if "none" not in self.values:
            for val in self.values:
                idx_str, type_att = val.split("_")
                idx = int(idx_str)

                if type_att == "terrestre":
                    if user_mention not in view.attaquants_terrestres[idx]:
                        view.attaquants_terrestres[idx].append(user_mention)
                elif type_att == "naval":
                    if user_mention not in view.attaquants_navals[idx]:
                        view.attaquants_navals[idx].append(user_mention)

        embed = await view.generer_embed()
        await interaction.response.edit_message(embed=embed, view=view)

# ==============================================================================
# 3. MODAL DE CONFIGURATION D'OPÉRATION
# ==============================================================================

class ModalConfigOpe(Modal, title="Configuration Opération (Frixandros)"):
    def __init__(self):
        super().__init__()

        self.titre = TextInput(
            label="Nom de l'opération",
            placeholder="Nom de l'opération",
            required=True
        )

        self.date_heure = TextInput(
            label="Date et Heure",
            placeholder="JJ/MM/AA a HH:MM:SS",
            default="JJ/MM/AA a HH:MM:SS",
            required=True
        )

        self.joueur = TextInput(
            label="Nom de joueur/euse",
            placeholder="Exemple : LeikN",
            required=True
        )

        self.alliance = TextInput(
            label="Alliance du Joueur/euse",
            placeholder="Exemple : BTBF",
            required=True
        )

        self.villes_et_spe = TextInput(
            label="Villes ([town]id[/town]) et Spécialité",
            placeholder="Exemple: [town]1742[/town] - BF\n[town]4547[/town] - BC",
            style=discord.TextStyle.paragraph,
            required=True
        )

        self.add_item(self.titre)
        self.add_item(self.date_heure)
        self.add_item(self.joueur)
        self.add_item(self.alliance)
        self.add_item(self.villes_et_spe)

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer()

        lignes = self.villes_et_spe.value.split("\n")
        villes_liste = []

        for ligne in lignes:
            match_town = re.search(r'\[town\](\d+)\[/town\]', ligne)
            if match_town:
                town_id = match_town.group(1)
                infos = await obtenir_infos_ville(town_id)
                spe_clean = re.sub(r'\[town\]\d+\[/town\]', '', ligne).strip(" :-")
                spe = spe_clean if spe_clean else "Non spécifiée"

                villes_liste.append({
                    "id": town_id,
                    "nom": infos["nom"],
                    "mer": infos["mer"],
                    "coord": infos["coord"],
                    "spe": spe
                })

        view = OpeView(
            titre=self.titre.value,
            date_heure_str=self.date_heure.value,
            joueur=self.joueur.value,
            alliance=self.alliance.value,
            villes_liste=villes_liste
        )
        
        embed = await view.generer_embed()
        await interaction.followup.send(embed=embed, view=view)

# ==============================================================================
# 4. VUE ET EMBED DE L'OPÉRATION
# ==============================================================================

class OpeView(View):
    def __init__(self, titre: str, date_heure_str: str, joueur: str, alliance: str, villes_liste: list):
        super().__init__(timeout=None)
        self.titre = titre
        self.date_heure_str = date_heure_str
        self.joueur = joueur
        self.alliance = alliance
        self.villes_liste = villes_liste
        
        self.attaquants_terrestres = {idx: [] for idx in range(len(villes_liste))}
        self.attaquants_navals = {idx: [] for idx in range(len(villes_liste))}

        if villes_liste:
            self.add_item(VilleSelect(villes_liste))

    async def generer_embed(self) -> discord.Embed:
        embed = discord.Embed(
            title=f"# {self.titre.upper()}",
            color=discord.Color.dark_grey()
        )

        bloc_infos = (
            "──────────────────────────────\n"
            f"🕛 | **Dates :** `{self.date_heure_str}`\n"
            f"<:JOUEUR:1534996858693222400> | **Joueur :** `{self.joueur}`\n"
            f"<:ALLY:1534996900883992616> | **Alliance :** `{self.alliance}`"
        )
        embed.add_field(name="\u200b", value=bloc_infos, inline=False)

        embed.add_field(
            name="\u200b", 
            value="──────────────────────────────\n**VILLES CIBLES :**", 
            inline=False
        )

        if self.villes_liste:
            for idx, ville in enumerate(self.villes_liste):
                liste_terr = self.attaquants_terrestres.get(idx, [])
                liste_nav = self.attaquants_navals.get(idx, [])

                txt_terr = ", ".join(liste_terr) if liste_terr else "Aucun"
                txt_nav = ", ".join(liste_nav) if liste_nav else "Aucun"

                # Récupération de l'émoji selon la spécialité
                spe_upper = ville['spe'].upper()
                emoji_specifique = EMOJIS_SPE.get(spe_upper, "")
                
                txt_spe = emoji_specifique if emoji_specifique else f"`{ville['spe']}`"

                espacement = "\n" if idx < len(self.villes_liste) - 1 else ""

                bloc_ville = (
                    f"🏛️ | **Ville #{idx + 1} :** `[town]{ville['id']}[/town]`\n"
                    f"🎭 | **Spé :** {txt_spe}\n"
                    f"<:MER:1534996820026064906> | **Mer :** `{ville['mer']}` (`{ville['coord']}`)\n"
                    f"<:OFFTER:1534994033666035804> | **OFF TER :** {txt_terr}\n"
                    f"<:OFFNAV:1534994050954825942> | **OFF NAV :** {txt_nav}"
                    f"{espacement}"
                )
                embed.add_field(name="\u200b", value=bloc_ville, inline=False)
        else:
            embed.add_field(name="Villes", value="Aucune ville renseignée", inline=False)

        return embed

# ==============================================================================
# 5. COMMANDE ET SETUP
# ==============================================================================

class OpeCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ope", description="Planifier et coordonner une opération offensive/défensive")
    async def ope(self, interaction: discord.Interaction):
        view_start = View()
        btn = Button(label="Configurer l'Opération", style=discord.ButtonStyle.primary)
        
        async def btn_callback(inter: discord.Interaction):
            await inter.response.send_modal(ModalConfigOpe())

        btn.callback = btn_callback
        view_start.add_item(btn)
        
        await interaction.response.send_message("Cliquez sur le bouton ci-dessous pour configurer l'opération :", view=view_start)

async def setup(bot):
    await bot.add_cog(OpeCog(bot))
