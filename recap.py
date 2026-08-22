import discord
from discord import app_commands
from discord.ext import commands
from discord.ui import View, Button

# ==============================================================================
# SYSTÈME DE PAGINATION (BOUTONS)
# ==============================================================================

class PaginationView(View):
    def __init__(self, embeds):
        super().__init__(timeout=600)  # Le menu reste cliquable pendant 10 minutes
        self.embeds = embeds
        self.current_page = 0
        self.update_buttons()

    def update_buttons(self):
        # Désactive "Précédent" si on est sur la première page
        self.btn_prev.disabled = self.current_page == 0
        # Désactive "Suivant" si on est sur la dernière page
        self.btn_next.disabled = self.current_page == len(self.embeds) - 1

    @discord.ui.button(label="◀ Précédent", style=discord.ButtonStyle.primary)
    async def btn_prev(self, interaction: discord.Interaction, button: Button):
        self.current_page -= 1
        self.update_buttons()
        await interaction.response.edit_message(embed=self.embeds[self.current_page], view=self)

    @discord.ui.button(label="Suivant ▶", style=discord.ButtonStyle.primary)
    async def btn_next(self, interaction: discord.Interaction, button: Button):
        self.current_page += 1
        self.update_buttons()
        await interaction.response.edit_message(embed=self.embeds[self.current_page], view=self)

    async def on_timeout(self):
        # Désactive les boutons quand le temps est écoulé
        for item in self.children:
            item.disabled = True
        try:
            await self.message.edit(view=self)
        except Exception:
            pass


# ==============================================================================
# COG DISCORD (COMMANDE /recap)
# ==============================================================================

class RecapCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="recap",
        description="Affiche la liste complète et le guide d'utilisation de toutes les commandes du bot",
    )
    async def recap(self, interaction: discord.Interaction):
        couleur_embed = discord.Color.from_rgb(212, 175, 55)
        description_commune = "Les commandes de **Héros** vous permettent de simuler une production optimisée avec le Héros défini (calcul des files, coûts et temps)."
        footer_texte = "Bot Grepolis • fr184 (Monde x3) • Utilisez les boutons de chaque commande pour configurer"

        # ---------------------------------------------------------
        # PAGE 1 : UNITÉS TERRESTRES
        # ---------------------------------------------------------
        embed1 = discord.Embed(
            title="📜 GUIDE DES COMMANDES (1/3) — Terrestre",
            description=description_commune,
            color=couleur_embed
        )
        embed1.add_field(
            name="🛡️ Terrestre Spécialisée (Coût & Temps réduits)",
            value=(
                "• **`/ulysse`** : Simule la production de **Combattants à l'épée** avec réduction de temps et de ressources (-22% à -60%).\n"
                "• **`/chiron`** : Simule la production de **Hoplites** avec réduction de temps et de ressources (-22% à -60%).\n"
                "• **`/philoctete`** : Simule la production d'**Archers** avec réduction de temps et de ressources (-22% à -60%)."
            ),
            inline=False
        )
        embed1.add_field(
            name="⚔️ Terrestre Générale (Temps réduit)",
            value=(
                "• **`/ferkyon`** : Simule le recrutement de **toutes les unités terrestres** et mythiques de caserne "
                "avec accélération du temps (-16,5% à -45%)."
            ),
            inline=False
        )
        embed1.set_footer(text=f"Page 1/3 • {footer_texte}")

        # ---------------------------------------------------------
        # PAGE 2 : UNITÉS NAVALES ET MYTHIQUES
        # ---------------------------------------------------------
        embed2 = discord.Embed(
            title="📜 GUIDE DES COMMANDES (2/3) — Naval & Mythique",
            description=description_commune,
            color=couleur_embed
        )
        embed2.add_field(
            name="⚡ Production d'Unités Mythiques",
            value=(
                "• **`/anysia`** : Simule la production de **toutes les unités mythiques** (terrestres et navales) "
                "avec réduction du coût en Faveur divine (-10% à -30%) et gestion de la limite des 500 faveurs."
            ),
            inline=False
        )
        embed2.add_field(
            name="⚓ Production Navale",
            value=(
                "• **`/argos`** : Simule la production navale (classique et mythique) avec **réduction des ressources** (-22% à -60%).\n"
                "• **`/pariphaistes`** : Simule la production navale (classique et mythique) avec **réduction du temps** (-22% à -60%)."
            ),
            inline=False
        )
        embed2.set_footer(text=f"Page 2/3 • {footer_texte}")

        # ---------------------------------------------------------
        # PAGE 3 : OPÉRATIONS ET DÉFENSE
        # ---------------------------------------------------------
        embed3 = discord.Embed(
            title="📜 GUIDE DES COMMANDES (3/3) — Alliance",
            description="Outils pour coordonner les actions de l'alliance et planifier des stratégies.",
            color=couleur_embed
        )
        embed3.add_field(
            name="🚨 Organisation & Défense",
            value=(
                "• **`/revolte`** : Permet de créer une **fiche de P2 (révolte)** interactive pour centraliser "
                "les soutiens afin que les alliés puissent vous soutenir efficacement.\n"
                "• **`/ope`** : Outil de planification et de calage des opérations offensives / défensives."
            ),
            inline=False
        )
        embed3.set_footer(text=f"Page 3/3 • {footer_texte}")

        # Liste des embeds à paginer
        embeds = [embed1, embed2, embed3]
        
        # Création et envoi de la vue interactive
        view = PaginationView(embeds)
        await interaction.response.send_message(embed=embeds[0], view=view)
        
        # Récupération du message pour pouvoir bloquer les boutons à la fin du timeout (Optionnel mais propre)
        view.message = await interaction.original_response()


async def setup(bot):
    await bot.add_cog(RecapCog(bot))
