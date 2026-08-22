import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

# Charge les variables cachées depuis le fichier .env
load_dotenv()


# ==============================================================================
# INITIALISATION DU BOT
# ==============================================================================

class MonBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        # Liste de toutes les extensions (SANS l'extension .py à la fin !)
        extensions = [
            "api", 
            "simulateur", 
            "ope", 
            "revolte", 
            "prod_nav",
            "prod_nav_spe", 
            "prod_ter",
            "prod_ter_spe",
            "prod_myth",
            "recap"
        ]

        for ext in extensions:
            try:
                await self.load_extension(ext)
                print(f"✅ Extension {ext} chargée avec succès.")
            except Exception as e:
                print(f"⚠️ Erreur lors du chargement de {ext} : {e}")

    async def on_ready(self):
        print(f"✅ Bot connecté avec succès en tant que : {self.user.name}")
        
        # Synchronise toutes les commandes Slash auprès de Discord
        try:
            synced = await self.tree.sync()
            print(f"✅ {len(synced)} commande(s) Slash synchronisée(s).")
        except Exception as e:
            print(f"⚠️ Erreur lors de la synchronisation des commandes Slash : {e}")

# ==============================================================================
# LANCEMENT DU BOT
# ==============================================================================
if __name__ == "__main__":
    TOKEN = os.getenv("DISCORD_TOKEN")
    
    if not TOKEN:
        print("⚠️ ERREUR CRITIQUE : Aucun token trouvé. Vérifiez votre fichier .env !")
    else:
        bot = MonBot()
        bot.run(TOKEN)
