import discord
from discord.ext import commands
from discord.ui import View, Button, Modal, TextInput, Select

# ==============================================================================
# 1. BASES DE DONNÉES COMPLÈTES (UNITÉS & HÉROS GREPOLIS)
# ==============================================================================

UNITES_TERRESTRES = {
    "Combattant à l'épée": {"att": 10, "def": 30, "pillage": 16, "pop": 1},
    "Frondeur":            {"att": 23, "def": 7,  "pillage": 8,  "pop": 1},
    "Archer":              {"att": 10, "def": 25, "pillage": 24, "pop": 1},
    "Hoplite":             {"att": 18, "def": 18, "pillage": 8,  "pop": 1},
    "Cavalier":            {"att": 60, "def": 18, "pillage": 72, "pop": 3},
    "Char":                {"att": 56, "def": 60, "pillage": 64, "pop": 4},
    "Catapulte":           {"att": 100,"def": 10, "pillage": 0,  "pop": 15},
    "Envoyé divin":        {"att": 35, "def": 35, "pillage": 20, "pop": 3},
}

UNITES_MYTHIQUES = {
    "Minotaure":           {"att": 420, "def": 560, "pillage": 600, "pop": 30},
    "Manticore":           {"att": 945, "def": 170, "pillage": 405, "pop": 45},
    "Cyclope":             {"att": 756, "def": 810, "pillage": 360, "pop": 40},
    "Harpie":              {"att": 266, "def": 105, "pillage": 210, "pop": 14},
    "Méduse":              {"att": 420, "def": 625, "pillage": 400, "pop": 18},
    "Centaure":            {"att": 154, "def": 150, "pillage": 210, "pop": 12},
    "Pégase":              {"att": 100, "def": 900, "pillage": 120, "pop": 20},
    "Cerbère":             {"att": 210, "def": 1100,"pillage": 240, "pop": 30},
    "Érinye":              {"att": 1210,"def": 475, "pillage": 380, "pop": 55},
    "Gorgone":             {"att": 320, "def": 380, "pillage": 250, "pop": 20},
    "Sirene":              {"att": 280, "def": 190, "pillage": 180, "pop": 16},
    "Ladon":               {"att": 1400,"def": 600, "pillage": 500, "pop": 60},
}

UNITES_NAVALES = {
    "Bateau de feu (BF)":  {"att": 200, "def": 20,  "pillage": 0, "pop": 10},
    "Birième":             {"att": 20,  "def": 160, "pillage": 0, "pop": 8},
    "Trière":              {"att": 180, "def": 230, "pillage": 0, "pop": 16},
    "Bateau de colonisation": {"att": 0, "def": 500,"pillage": 0, "pop": 170},
    "Hydre":               {"att": 1000,"def": 1000,"pillage": 0, "pop": 50},
    "Brûlot":              {"att": 0,   "def": 200, "pillage": 0, "pop": 8},
}

HEROS_ATTAQUE = {
    "Aucun": {"bonus": 0.0, "desc": "Aucun héros"},
    "Zuretha": {"bonus": 0.15, "desc": "+15% Unités navales"},
    "Ulysse": {"bonus": 0.15, "desc": "+15% Hoplites"},
    "Thalestris": {"bonus": 0.15, "desc": "+15% Cavaliers"},
    "Atalante": {"bonus": 0.15, "desc": "+15% Archers"},
    "Lysippe": {"bonus": 0.15, "desc": "+15% Frondeurs"},
    "Pélops": {"bonus": 0.15, "desc": "+15% Chars & Hop. de guerre"},
    "Jason": {"bonus": 0.60, "desc": "+60% Pillage"},
    "Thésée": {"bonus": 0.15, "desc": "+15% Minotaures"},
    "Achille": {"bonus": 0.15, "desc": "+15% Unités de mêlée"},
    "Agamemnon": {"bonus": 0.15, "desc": "+15% Hoplites & Archers"},
    "Épaminondas": {"bonus": 0.15, "desc": "+15% Mythiques terre"},
    "Médée": {"bonus": 0.15, "desc": "+15% Unités de jet"},
    "Persée": {"bonus": 0.15, "desc": "+15% Pénétration défense"},
    "Alexandre": {"bonus": 0.15, "desc": "+15% Cavalerie lourde"},
    "Héraclès": {"bonus": 0.15, "desc": "+15% Attaque terrestre"},
}

HEROS_DEFENSE = {
    "Aucun": {"bonus": 0.0, "desc": "Aucun héros"},
    "Léonidas": {"bonus": 0.15, "desc": "+15% Défense globale"},
    "Héraclès": {"bonus": 0.15, "desc": "+15% Défense terrestre"},
    "Andromède": {"bonus": 0.15, "desc": "+15% Production & Défense"},
    "Dédale": {"bonus": 0.15, "desc": "-15% Coût défense"},
    "Télémaque": {"bonus": 0.15, "desc": "+15% Defense Archers"},
    "Hector": {"bonus": 0.15, "desc": "+15% Defense Hoplites/Chars"},
    "Chiron": {"bonus": 0.15, "desc": "+15% Defense Cavalerie"},
    "Artemis": {"bonus": 0.15, "desc": "+15% Defense Mythiques"},
    "Orphée": {"bonus": 0.15, "desc": "+15% Chance défense"},
    "Philoctète": {"bonus": 0.15, "desc": "+15% Defense Frondeurs"},
    "Argos": {"bonus": 0.15, "desc": "-15% Coût de construction naval"},
}

# ==============================================================================
# 2. MODALS DE SAISIE DE TROUPES
# ==============================================================================

class ModalSaisieClassiqueAtt(Modal, title="⚔️ Troupes Terrestres Attaque"):
    def __init__(self):
        super().__init__()
        self.frondeurs = TextInput(label="Frondeurs", default="0", required=False)
        self.cavaliers = TextInput(label="Cavaliers", default="0", required=False)
        self.hoplites = TextInput(label="Hoplites", default="0", required=False)
        self.catapultes = TextInput(label="Catapultes", default="0", required=False)

        self.add_item(self.frondeurs)
        self.add_item(self.cavaliers)
        self.add_item(self.hoplites)
        self.add_item(self.catapultes)

    async def on_submit(self, interaction: discord.Interaction):
        p = lambda v: int(v) if v.isdigit() else 0
        self.view.troupes_att.update({
            "Frondeur": p(self.frondeurs.value),
            "Cavalier": p(self.cavaliers.value),
            "Hoplite": p(self.hoplites.value),
            "Catapulte": p(self.catapultes.value)
        })
        await interaction.response.edit_message(embed=self.view.generer_embed(), view=self.view)

class ModalSaisieMythique(Modal, title="🦄 Mythiques & Naval Attaque"):
    def __init__(self):
        super().__init__()
        self.manticore = TextInput(label="Manticores", default="0", required=False)
        self.harpie = TextInput(label="Harpies", default="0", required=False)
        self.minotaure = TextInput(label="Minotaures", default="0", required=False)
        self.bf = TextInput(label="Bateaux de Feu (BF)", default="0", required=False)

        self.add_item(self.manticore)
        self.add_item(self.harpie)
        self.add_item(self.minotaure)
        self.add_item(self.bf)

    async def on_submit(self, interaction: discord.Interaction):
        p = lambda v: int(v) if v.isdigit() else 0
        self.view.troupes_att.update({
            "Manticore": p(self.manticore.value),
            "Harpie": p(self.harpie.value),
            "Minotaure": p(self.minotaure.value),
            "Bateau de feu (BF)": p(self.bf.value)
        })
        await interaction.response.edit_message(embed=self.view.generer_embed(), view=self.view)

class ModalSaisieDef(Modal, title="🛡️ Armée de Défense Complexe"):
    def __init__(self):
        super().__init__()
        self.epees = TextInput(label="Épées", default="0", required=False)
        self.archers = TextInput(label="Archers", default="0", required=False)
        self.pegase = TextInput(label="Pégases", default="0", required=False)
        self.cerbere = TextInput(label="Cerbères", default="0", required=False)
        self.birimes = TextInput(label="Birièmes", default="0", required=False)

        self.add_item(self.epees)
        self.add_item(self.archers)
        self.add_item(self.pegase)
        self.add_item(self.cerbere)
        self.add_item(self.birimes)

    async def on_submit(self, interaction: discord.Interaction):
        p = lambda v: int(v) if v.isdigit() else 0
        self.view.troupes_def.update({
            "Combattant à l'épée": p(self.epees.value),
            "Archer": p(self.archers.value),
            "Pégase": p(self.pegase.value),
            "Cerbère": p(self.cerbere.value),
            "Birième": p(self.birimes.value)
        })
        await interaction.response.edit_message(embed=self.view.generer_embed(), view=self.view)

# ==============================================================================
# 3. VUE PRINCIPALE ET INTERACTION
# ==============================================================================

class SelectHerosAttaque(Select):
    def __init__(self):
        options = [discord.SelectOption(label=n, description=d["desc"]) for n, d in list(HEROS_ATTAQUE.items())[:25]]
        super().__init__(placeholder="⚔️ Choisir Héros d'Attaque...", options=options, row=0)

    async def callback(self, interaction: discord.Interaction):
        self.view.heros_att = self.values[0]
        await interaction.response.edit_message(embed=self.view.generer_embed(), view=self.view)

class SelectHerosDefense(Select):
    def __init__(self):
        options = [discord.SelectOption(label=n, description=d["desc"]) for n, d in list(HEROS_DEFENSE.items())[:25]]
        super().__init__(placeholder="🛡️ Choisir Héros de Défense...", options=options, row=1)

    async def callback(self, interaction: discord.Interaction):
        self.view.heros_def = self.values[0]
        await interaction.response.edit_message(embed=self.view.generer_embed(), view=self.view)

class SimulateurView(View):
    def __init__(self):
        super().__init__(timeout=None)

        self.rempart = 20
        self.tour = False
        self.bonus_nuit = False
        self.moral = 100
        self.chance = 0

        self.heros_att = "Aucun"
        self.heros_def = "Aucun"

        self.troupes_att = {"Frondeur": 300, "Manticore": 10, "Bateau de feu (BF)": 30}
        self.troupes_def = {"Combattant à l'épée": 300, "Archer": 300, "Pégase": 10, "Birième": 20}

        self.add_item(SelectHerosAttaque())
        self.add_item(SelectHerosDefense())

    def calculer_puissance(self):
        all_units = {**UNITES_TERRESTRES, **UNITES_MYTHIQUES, **UNITES_NAVALES}

        att_raw = sum(count * all_units.get(u, {}).get("att", 0) for u, count in self.troupes_att.items())
        pillage_base = sum(count * all_units.get(u, {}).get("pillage", 0) for u, count in self.troupes_att.items())
        pop_att = sum(count * all_units.get(u, {}).get("pop", 1) for u, count in self.troupes_att.items())

        def_raw = sum(count * all_units.get(u, {}).get("def", 0) for u, count in self.troupes_def.items())
        pop_def = sum(count * all_units.get(u, {}).get("pop", 1) for u, count in self.troupes_def.items())

        coeff_att = (self.moral / 100.0) * (1.0 + (self.chance / 100.0))
        if self.heros_att in HEROS_ATTAQUE and self.heros_att != "Jason":
            coeff_att += HEROS_ATTAQUE[self.heros_att]["bonus"]

        coeff_def = 1.0 + (self.rempart * 0.037) + (0.15 if self.tour else 0.0) + (1.0 if self.bonus_nuit else 0.0)
        if self.heros_def in HEROS_DEFENSE:
            coeff_def += HEROS_DEFENSE[self.heros_def]["bonus"]

        return att_raw * coeff_att, def_raw * coeff_def, pillage_base, pop_att, pop_def

    def generer_embed(self) -> discord.Embed:
        att_total, def_total, pillage_base, pop_att, pop_def = self.calculer_puissance()

        ratio = att_total / def_total if def_total > 0 else 1.0
        if ratio >= 1.0:
            pertes_att_pct = min(1.0, (1.0 / ratio) ** 1.5)
            pertes_def_pct = 1.0
        else:
            pertes_att_pct = 1.0
            pertes_def_pct = min(1.0, ratio ** 1.5)

        pdc_att = int(pop_def * pertes_def_pct)
        pdc_def = int(pop_att * pertes_att_pct)

        if self.heros_att == "Jason":
            pillage_base *= 1.6

        pillage_effectif = int(pillage_base * (1.0 - pertes_att_pct))

        embed = discord.Embed(title="⚔️ SIMULATEUR GREPOLIS (TERRESTRE, NAVAL & MYTHIQUE)", color=discord.Color.dark_red())

        str_att = "\n".join([f"• {u}: `{c}`" for u, c in self.troupes_att.items() if c > 0]) or "Aucune"
        str_def = "\n".join([f"• {u}: `{c}`" for u, c in self.troupes_def.items() if c > 0]) or "Aucune"

        embed.add_field(name="⚔️ Troupes Attaque", value=str_att, inline=True)
        embed.add_field(name="🛡️ Troupes Défense", value=str_def, inline=True)

        info_env = (
            f"🏰 **Rempart:** Niv {self.rempart} | 🗼 **Tour:** {'Oui' if self.tour else 'Non'}\n"
            f"🧠 **Moral:** {self.moral}% | 🎲 **Chance:** {self.chance}% | 🌙 **Nuit:** {'Oui' if self.bonus_nuit else 'Non'}\n"
            f"🦸 **Héros Attaque:** `{self.heros_att}` | 🛡️ **Héros Défense:** `{self.heros_def}`"
        )
        embed.add_field(name="⚙️ Conditions de Combat", value=info_env, inline=False)

        res_txt = (
            f"🔥 **Attaque Effective:** `{int(att_total)}` | 🛡️ **Défense Effective:** `{int(def_total)}`\n"
            f"🏆 **PDC Gagnés Attaquant:** `{pdc_att} PDC` *(Pertes Def: {int(pertes_def_pct*100)}%)*\n"
            f"🛡️ **PDC Gagnés Défenseur:** `{pdc_def} PDC` *(Pertes Att: {int(pertes_att_pct*100)}%)*\n"
            f"💰 **Ressources Pillées:** `{pillage_effectif} / {int(pillage_base)}`"
        )
        embed.add_field(name="📊 Résultat du Combat", value=res_txt, inline=False)

        return embed

    @discord.ui.button(label="⚔️ Attaque Classique", style=discord.ButtonStyle.danger, row=2)
    async def btn_att_classique(self, interaction: discord.Interaction, button: Button):
        modal = ModalSaisieClassiqueAtt()
        modal.view = self
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="🦄 Mythiques / Navale Att", style=discord.ButtonStyle.secondary, row=2)
    async def btn_att_myth(self, interaction: discord.Interaction, button: Button):
        modal = ModalSaisieMythique()
        modal.view = self
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="🛡️ Armée Défense", style=discord.ButtonStyle.primary, row=2)
    async def btn_def(self, interaction: discord.Interaction, button: Button):
        modal = ModalSaisieDef()
        modal.view = self
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="🏰 Rempart +1", style=discord.ButtonStyle.secondary, row=3)
    async def rempart_plus(self, interaction: discord.Interaction, button: Button):
        self.rempart = min(25, self.rempart + 1)
        await interaction.response.edit_message(embed=self.generer_embed(), view=self)

    @discord.ui.button(label="🌙 Nuit", style=discord.ButtonStyle.secondary, row=3)
    async def toggle_nuit(self, interaction: discord.Interaction, button: Button):
        self.bonus_nuit = not self.bonus_nuit
        await interaction.response.edit_message(embed=self.generer_embed(), view=self)

# ==============================================================================
# 4. COMMANDE DISCORD
# ==============================================================================

class SimulateurCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="simu", aliases=["simulateur"])
    async def simu(self, ctx):
        view = SimulateurView()
        embed = view.generer_embed()
        await ctx.send(embed=embed, view=view)

async def setup(bot):
    await bot.add_cog(SimulateurCog(bot))
