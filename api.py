import datetime
import gzip
import io
import json
import os
import time
import urllib.parse
import discord
from discord.ext import commands, tasks
import requests
from PIL import Image, ImageDraw

CACHE_TTL = 3600
DATA_FILE = "tracker_data.json"

# ------------------------------------------------------------------
# MENU INTERACTIF (PAGINATION) POUR LA COMMANDE !CONFIG
# ------------------------------------------------------------------
class ConfigPaginator(discord.ui.View):
    def __init__(self, embeds):
        super().__init__(timeout=180)
        self.embeds = embeds
        self.current_page = 0
        self.update_buttons()

    def update_buttons(self):
        self.btn_prev.disabled = self.current_page == 0
        self.btn_next.disabled = self.current_page == len(self.embeds) - 1

    @discord.ui.button(label="◀️ Précédent", style=discord.ButtonStyle.blurple, custom_id="prev")
    async def btn_prev(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.current_page -= 1
        self.update_buttons()
        await interaction.response.edit_message(embed=self.embeds[self.current_page], view=self)

    @discord.ui.button(label="Suivant ▶️", style=discord.ButtonStyle.blurple, custom_id="next")
    async def btn_next(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.current_page += 1
        self.update_buttons()
        await interaction.response.edit_message(embed=self.embeds[self.current_page], view=self)


# ------------------------------------------------------------------
# CLASSE PRINCIPALE DU BOT
# ------------------------------------------------------------------
class GrepolisAPI(commands.Cog):
    """Module de commandes Grepolis Multi-Salons et Multi-Mondes."""

    def __init__(self, bot):
        self.bot = bot
        self._cache = {}

        # Configuration par défaut du monde
        self.world = "fr184"
        self.world_name = "Rixandros"

        # Configuration multi-salons
        self.channel_alertes = None
        self.channel_bilan = None
        self.channel_mer = None
        self.channel_top = None

        # Configuration des cibles
        self.tracked_players = []
        self.tracked_alliances = []
        self.bilan_ally_id = None
        self.target_ocean = None
        self.ignored_alliances = []

        # Mémoires tampons
        self.known_town_ids = set()

        # Historiques et états journaliers
        self.daily_stats = {}
        self.ocean_daily_stats = {}
        self.previous_day_raw = {} 

        self._load_config()
        self.last_conquer_time = time.time()

        self.conquer_tracker_loop.start()
        self.daily_summary_loop.start()

    def cog_unload(self):
        self.conquer_tracker_loop.cancel()
        self.daily_summary_loop.cancel()

    # ------------------------------------------------------------------
    # GESTION DU STOCKAGE JSON
    # ------------------------------------------------------------------
    def _save_config(self):
        data = {
            "world": self.world,
            "world_name": self.world_name,
            "channel_alertes": self.channel_alertes,
            "channel_bilan": self.channel_bilan,
            "channel_mer": self.channel_mer,
            "channel_top": self.channel_top,
            "tracked_players": self.tracked_players,
            "tracked_alliances": self.tracked_alliances,
            "bilan_ally_id": self.bilan_ally_id,
            "target_ocean": self.target_ocean,
            "ignored_alliances": self.ignored_alliances,
            "daily_stats": self.daily_stats,
            "ocean_daily_stats": self.ocean_daily_stats,
            "previous_day_raw": self.previous_day_raw,
        }
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def _load_config(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.world = data.get("world", "fr184")
                    self.world_name = data.get("world_name", "Rixandros")
                    self.channel_alertes = data.get("channel_alertes")
                    self.channel_bilan = data.get("channel_bilan")
                    self.channel_mer = data.get("channel_mer")
                    self.channel_top = data.get("channel_top")
                    self.tracked_players = data.get("tracked_players", [])
                    self.tracked_alliances = data.get("tracked_alliances", [])
                    self.bilan_ally_id = data.get("bilan_ally_id")
                    self.target_ocean = data.get("target_ocean")
                    self.ignored_alliances = data.get("ignored_alliances", [])
                    self.daily_stats = data.get("daily_stats", {})
                    self.ocean_daily_stats = data.get("ocean_daily_stats", {})
                    self.previous_day_raw = data.get("previous_day_raw", {})
            except Exception as e:
                print(f"[Storage Error] Erreur de chargement : {e}")

    # ------------------------------------------------------------------
    # LECTURE API GREPOLIS
    # ------------------------------------------------------------------
    def _get_data(self, endpoint: str):
        cache_key = f"{self.world}_{endpoint}"
        now = time.time()
        if endpoint not in ["conquers", "towns"] and cache_key in self._cache:
            if now - self._cache[cache_key]["timestamp"] < CACHE_TTL:
                return self._cache[cache_key]["data"]

        url = f"https://{self.world}.grepolis.com/data/{endpoint}.txt.gz"
        try:
            response = requests.get(url, timeout=10)
            if response.status_code != 200: return None
            with gzip.GzipFile(fileobj=io.BytesIO(response.content)) as gz:
                content = gz.read().decode("utf-8")
            lines = content.strip().split("\n")
            parsed_data = [line.split(",") for line in lines if line]
            if endpoint not in ["conquers", "towns"]:
                self._cache[cache_key] = {"timestamp": now, "data": parsed_data}
            return parsed_data
        except Exception as e:
            print(f"[Grepolis API Error] Erreur sur {url} : {e}")
            return None

    @staticmethod
    def get_ocean(x: int, y: int) -> int:
        return (int(y) // 100 * 10) + (int(x) // 100)

    # ------------------------------------------------------------------
    # TRACKER 1 : CONQUÊTES & FONDATIONS (Toutes les 15 min)
    # ------------------------------------------------------------------
    @tasks.loop(minutes=15)
    async def conquer_tracker_loop(self):
        if not self.channel_alertes or (not self.tracked_players and not self.tracked_alliances):
            return
        channel = self.bot.get_channel(self.channel_alertes)
        if not channel: return

        conquers_data = self._get_data("conquers")
        towns_data = self._get_data("towns")
        players_data = self._get_data("players")
        alliances_data = self._get_data("alliances")

        if not towns_data or not players_data: return

        players_dict = {row[0]: {"name": urllib.parse.unquote_plus(row[1]), "ally_id": row[2]} for row in players_data if len(row) >= 3}
        alliances_dict = {row[0]: urllib.parse.unquote_plus(row[1]) for row in alliances_data if len(row) >= 2} if alliances_data else {}
        current_towns_dict = {row[0]: row for row in towns_data if len(row) >= 7}
        conquered_town_ids = set()
        new_max_time = self.last_conquer_time

        if conquers_data:
            for row in conquers_data:
                if len(row) < 7: continue
                town_id, timestamp, new_player_id, _, new_ally_id, _, points = row[0], int(row[1]), row[2], row[3], row[4], row[5], row[6]
                conquered_town_ids.add(town_id)

                if timestamp > self.last_conquer_time:
                    if timestamp > new_max_time: new_max_time = timestamp
                    if new_player_id in self.tracked_players or new_ally_id in self.tracked_alliances:
                        player_name = players_dict.get(new_player_id, {}).get("name", "Joueur Inconnu")
                        ally_name = alliances_dict.get(new_ally_id, "Sans Alliance")
                        town_info = current_towns_dict.get(town_id)
                        
                        if town_info:
                            town_name = urllib.parse.unquote_plus(town_info[2])
                            pos_x, pos_y, island_id = town_info[3], town_info[4], town_info[5]
                            ocean = self.get_ocean(int(pos_x), int(pos_y))
                            msg = (f"⚔️ **Colo détectée !**\nLe joueur **{player_name}** de l'alliance **{ally_name}** vient de colo la ville **{town_name}** ([town]{town_id}[/town]).\n"
                                   f"• **Points :** {int(points):,}\n• **Emplacement :** ({pos_x}/{pos_y}) — **Mer {ocean}**\n• **Île :** [island]{island_id}[/island]")
                            await channel.send(msg)
            self.last_conquer_time = new_max_time

        if self.known_town_ids:
            for town_id, town_info in current_towns_dict.items():
                if town_id not in self.known_town_ids and town_id not in conquered_town_ids:
                    owner_id = town_info[1]
                    owner_info = players_dict.get(owner_id)
                    if owner_info:
                        owner_ally_id = owner_info["ally_id"]
                        if owner_id in self.tracked_players or owner_ally_id in self.tracked_alliances:
                            player_name = owner_info["name"]
                            ally_name = alliances_dict.get(owner_ally_id, "Sans Alliance")
                            town_name = urllib.parse.unquote_plus(town_info[2])
                            pos_x, pos_y, island_id, points = town_info[3], town_info[4], town_info[5], town_info[6]
                            ocean = self.get_ocean(int(pos_x), int(pos_y))
                            msg = (f"🏗️ **Fondation terminée !**\nLe joueur **{player_name}** de l'alliance **{ally_name}** vient de fonder la ville **{town_name}** ([town]{town_id}[/town]).\n"
                                   f"• **Points :** {int(points):,}\n• **Emplacement :** ({pos_x}/{pos_y}) — **Mer {ocean}**\n• **Île :** [island]{island_id}[/island]")
                            await channel.send(msg)

        self.known_town_ids = set(current_towns_dict.keys())

    @conquer_tracker_loop.before_loop
    async def before_tracker(self):
        await self.bot.wait_until_ready()

    # ------------------------------------------------------------------
    # BILANS ET CLASSEMENTS AUTOMATIQUES DE MINUIT
    # ------------------------------------------------------------------
    @tasks.loop(time=datetime.time(hour=0, minute=0))
    async def daily_summary_loop(self):
        players_data = self._get_data("players")
        if not players_data: return
        alliances_data = self._get_data("alliances")
        towns_data = self._get_data("towns")
        conquers_data = self._get_data("conquers")
        player_killatt = self._get_data("player_killatt")
        player_killdef = self._get_data("player_killdef")

        alliances_dict = {row[0]: urllib.parse.unquote_plus(row[1]) for row in alliances_data if len(row) >= 2} if alliances_data else {}
        players_dict = {row[0]: {"name": urllib.parse.unquote_plus(row[1]), "ally_id": row[2]} for row in players_data if len(row) >= 3}
        att_dict = {row[1]: int(row[2]) for row in player_killatt if len(row) >= 3} if player_killatt else {}
        def_dict = {row[1]: int(row[2]) for row in player_killdef if len(row) >= 3} if player_killdef else {}

        # 1. BILAN ALLIANCE
        chan_bilan = self.bot.get_channel(self.channel_bilan) if self.channel_bilan else None
        if self.bilan_ally_id and chan_bilan:
            ally_name = alliances_dict.get(self.bilan_ally_id, "Alliance")
            members = [row for row in players_data if len(row) >= 6 and row[2] == self.bilan_ally_id]
            if members:
                summary_lines = [f"📊 **Bilan fin de journée - Alliance {ally_name}**\n"]
                new_daily_stats = {}
                for row in members:
                    p_id, p_name = row[0], urllib.parse.unquote_plus(row[1])
                    curr_points, curr_towns, curr_att, curr_def = int(row[3]), int(row[5]), att_dict.get(p_id, 0), def_dict.get(p_id, 0)
                    old_data = self.daily_stats.get(p_id)
                    if old_data:
                        diff_points = curr_points - old_data.get("points", curr_points)
                        diff_towns = curr_towns - old_data.get("towns", curr_towns)
                        diff_att = curr_att - old_data.get("att_points", curr_att)
                        diff_def = curr_def - old_data.get("def_points", curr_def)
                    else:
                        diff_points = diff_towns = diff_att = diff_def = 0

                    emoji = "🔴" if diff_towns < 0 or (diff_points < 0 and diff_towns <= 0) else "🟢" if diff_points > 0 or diff_towns > 0 or diff_att > 0 or diff_def > 0 else "🔵"
                    summary_lines.append(f"{emoji} **{p_name}** | +{diff_points:,} pts | +{diff_towns} villes | +{diff_att:,} PC | +{diff_def:,} PD")
                    new_daily_stats[p_id] = {"points": curr_points, "towns": curr_towns, "att_points": curr_att, "def_points": curr_def}

                self.daily_stats = new_daily_stats
                await self._send_chunked_messages(chan_bilan, summary_lines)

        # 2. TOP 15 MER
        chan_mer = self.bot.get_channel(self.channel_mer) if self.channel_mer else None
        if self.target_ocean is not None and chan_mer and towns_data:
            player_ocean_towns, player_ocean_points = {}, {}
            for t in towns_data:
                if len(t) >= 7:
                    p_id, x, y, pts = t[1], int(t[3]), int(t[4]), int(t[6])
                    if players_dict.get(p_id, {}).get("ally_id", "0") in self.ignored_alliances: continue
                    if self.get_ocean(x, y) == self.target_ocean:
                        player_ocean_towns[p_id] = player_ocean_towns.get(p_id, 0) + 1
                        player_ocean_points[p_id] = player_ocean_points.get(p_id, 0) + pts

            ocean_diffs, new_ocean_stats = [], {}
            for p_id, curr_pts in player_ocean_points.items():
                curr_towns, curr_att, curr_def = player_ocean_towns.get(p_id, 0), att_dict.get(p_id, 0), def_dict.get(p_id, 0)
                old_data = self.ocean_daily_stats.get(p_id)
                diff_pts = curr_pts - old_data.get("ocean_pts", curr_pts) if old_data else 0
                prev_diff = old_data.get("prev_diff", 0) if old_data else 0

                emoji = "↗️" if diff_pts > prev_diff else "↘️" if diff_pts < prev_diff else "🟰"
                ocean_diffs.append({"p_id": p_id, "diff_pts": diff_pts, "emoji": emoji, "diff_towns": curr_towns - old_data.get("ocean_towns", curr_towns) if old_data else 0, "diff_att": curr_att - old_data.get("att_points", curr_att) if old_data else 0, "diff_def": curr_def - old_data.get("def_points", curr_def) if old_data else 0})
                new_ocean_stats[p_id] = {"ocean_pts": curr_pts, "ocean_towns": curr_towns, "att_points": curr_att, "def_points": curr_def, "prev_diff": diff_pts}

            self.ocean_daily_stats = new_ocean_stats
            ocean_diffs.sort(key=lambda x: x["diff_pts"], reverse=True)
            ocean_lines = [f"🌊 **Top 15 Progression du jour - Mer {self.target_ocean}**\n"]
            for idx, item in enumerate(ocean_diffs[:15], start=1):
                p_info = players_dict.get(item["p_id"], {"name": "Inconnu", "ally_id": "0"})
                ocean_lines.append(f"{idx}. {item['emoji']} **{p_info['name']}** | {alliances_dict.get(p_info['ally_id'], 'Sans Ally')} | +{item['diff_pts']:,} pts | +{item['diff_towns']} villes | +{item['diff_att']:,} PC | +{item['diff_def']:,} PD")
            await self._send_chunked_messages(chan_mer, ocean_lines)

        # 3. TOPS GLOBAUX
        chan_top = self.bot.get_channel(self.channel_top) if self.channel_top else None
        if chan_top:
            prev_att, prev_def, prev_town_owners = self.previous_day_raw.get("att", {}), self.previous_day_raw.get("def", {}), self.previous_day_raw.get("town_owners", {})
            current_town_owners = {row[0]: row[1] for row in towns_data if len(row) >= 2}
            gained_towns, founded_towns, lost_towns, conquered_today = {}, {}, {}, set()

            if conquers_data:
                for row in conquers_data:
                    if len(row) >= 3:
                        t_id, new_p_id = row[0], row[2]
                        conquered_today.add(t_id)
                        gained_towns[new_p_id] = gained_towns.get(new_p_id, 0) + 1
                        if prev_town_owners.get(t_id): lost_towns[prev_town_owners[t_id]] = lost_towns.get(prev_town_owners[t_id], 0) + 1

            for t_id, curr_p_id in current_town_owners.items():
                if t_id not in prev_town_owners and t_id not in conquered_today:
                    founded_towns[curr_p_id] = founded_towns.get(curr_p_id, 0) + 1

            player_gains_att = {p: v - prev_att.get(p, v) for p, v in att_dict.items() if v - prev_att.get(p, v) > 0}
            player_gains_def = {p: v - prev_def.get(p, v) for p, v in def_dict.items() if v - prev_def.get(p, v) > 0}
            player_colofo = {p: gained_towns.get(p, 0) + founded_towns.get(p, 0) for p in set(list(gained_towns.keys()) + list(founded_towns.keys()))}

            ally_att, ally_def, ally_colofo, ally_lost = {}, {}, {}, {}
            for p, v in player_gains_att.items(): ally_att[players_dict.get(p, {}).get("ally_id", "0")] = ally_att.get(players_dict.get(p, {}).get("ally_id", "0"), 0) + v
            for p, v in player_gains_def.items(): ally_def[players_dict.get(p, {}).get("ally_id", "0")] = ally_def.get(players_dict.get(p, {}).get("ally_id", "0"), 0) + v
            for p, v in player_colofo.items(): ally_colofo[players_dict.get(p, {}).get("ally_id", "0")] = ally_colofo.get(players_dict.get(p, {}).get("ally_id", "0"), 0) + v
            for p, v in lost_towns.items(): ally_lost[players_dict.get(p, {}).get("ally_id", "0")] = ally_lost.get(players_dict.get(p, {}).get("ally_id", "0"), 0) + v

            def render(title, d, is_ally=False, is_loss=False, label="points"):
                lines = [f"{title}\n"]
                for i, (id_val, val) in enumerate(sorted(d.items(), key=lambda x: x[1], reverse=True)[:20], 1):
                    sign = "-" if is_loss else "+"
                    if is_ally: lines.append(f"{i}. **{alliances_dict.get(id_val, 'Sans Alliance')}** | {sign}{val:,} {label}")
                    else: lines.append(f"{i}. **{players_dict.get(id_val, {'name':'Inconnu'})['name']}** | {alliances_dict.get(players_dict.get(id_val, {}).get('ally_id','0'), 'Sans Ally')} | {sign}{val:,} {label}")
                return lines

            await self._send_chunked_messages(chan_top, render("⚔️ **Top 20 Joueurs - Attaque**", player_gains_att, label="PC"))
            await self._send_chunked_messages(chan_top, render("🛡️ **Top 20 Joueurs - Défense**", player_gains_def, label="PD"))
            await self._send_chunked_messages(chan_top, render("🏰 **Top 20 Joueurs - Villes acquises**", player_colofo, label="villes"))
            await self._send_chunked_messages(chan_top, render("💥 **Top 20 Joueurs - Villes perdues**", lost_towns, is_loss=True, label="villes"))
            
            await self._send_chunked_messages(chan_top, render("🏛️⚔️ **Top 20 Alliances - Attaque**", ally_att, True, label="PC"))
            await self._send_chunked_messages(chan_top, render("🏛️🛡️ **Top 20 Alliances - Défense**", ally_def, True, label="PD"))
            await self._send_chunked_messages(chan_top, render("🏛️🏰 **Top 20 Alliances - Villes acquises**", ally_colofo, True, label="villes"))
            await self._send_chunked_messages(chan_top, render("🏛️💥 **Top 20 Alliances - Villes perdues**", ally_lost, True, True, label="villes"))

        self.previous_day_raw = {"att": {k: int(v) for k, v in att_dict.items()}, "def": {k: int(v) for k, v in def_dict.items()}, "town_owners": current_town_owners}
        self._save_config()

    async def _send_chunked_messages(self, channel, lines):
        msg = ""
        for line in lines:
            if len(msg) + len(line) + 1 > 1900:
                await channel.send(msg); msg = line + "\n"
            else: msg += line + "\n"
        if msg: await channel.send(msg)

    @daily_summary_loop.before_loop
    async def before_daily_summary(self):
        await self.bot.wait_until_ready()

    # ------------------------------------------------------------------
    # MENU D'AIDE ET CONFIGURATION DISCORD
    # ------------------------------------------------------------------
    @commands.command(name="config", aliases=["setup", "aide"])
    async def cmd_config(self, ctx):
        embeds = []

        # Page 1 : Les Salons & Le Monde
        e1 = discord.Embed(title="⚙️ 1. Configuration Globale", description=f"Monde actuel ciblé : **{self.world_name} ({self.world.upper()})**", color=discord.Color.dark_gold())
        e1.add_field(name="`!set_world <code_monde> [Nom]`", value="└ Change le monde cible (ex: `!set_world fr185 Emporion`). *⚠️ Réinitialise les trackers !*", inline=False)
        e1.add_field(name="`!set_salon_alertes`", value="└ Reçoit les alertes de Colos/Fondas en direct.", inline=False)
        e1.add_field(name="`!set_salon_bilan`", value="└ Reçoit le bilan quotidien de l'alliance (à 00h00).", inline=False)
        e1.add_field(name="`!set_salon_mer`", value="└ Reçoit le Top 15 progression d'une mer (à 00h00).", inline=False)
        e1.add_field(name="`!set_salon_top`", value="└ Reçoit les Top 20 globaux Joueurs & Alliances (à 00h00).", inline=False)
        embeds.append(e1)

        # Page 2 : Tracker Temps Réel
        e2 = discord.Embed(title="🎯 2. Suivi en direct (Alertes)", description="Ajoute des joueurs ou alliances pour recevoir une alerte à chaque fois qu'ils prennent/fondent une ville.", color=discord.Color.dark_gold())
        e2.add_field(name="`!track_joueur <Pseudo>`", value="└ Démarre le suivi du joueur.", inline=False)
        e2.add_field(name="`!untrack_joueur <Pseudo>`", value="└ Stoppe le suivi du joueur.", inline=False)
        e2.add_field(name="`!track_ally <Nom>`", value="└ Démarre le suivi de tous les membres de l'alliance.", inline=False)
        e2.add_field(name="`!untrack_ally <Nom>`", value="└ Stoppe le suivi de l'alliance.", inline=False)
        embeds.append(e2)

        # Page 3 : Paramètres Bilans et Mers
        e3 = discord.Embed(title="📊 3. Paramétrage des Bilans de Minuit", description="Cible les éléments à analyser dans les bilans de fin de journée.", color=discord.Color.dark_gold())
        e3.add_field(name="`!set_bilan_ally <Nom>`", value="└ Définit l'alliance dont le bilan sera envoyé chaque soir.", inline=False)
        e3.add_field(name="`!set_mer <Num>`", value="└ Définit la mer ciblée pour le Top 15 progression (ex: `!set_mer 45`).", inline=False)
        e3.add_field(name="`!ignore_ally <Nom>`", value="└ Exclut une alliance du classement Top 15 Mer.", inline=False)
        e3.add_field(name="`!unignore_ally <Nom>`", value="└ Réintègre une alliance dans le classement de la mer.", inline=False)
        embeds.append(e3)

        # Page 4 : Commandes Utilitaires
        e4 = discord.Embed(title="🛠️ 4. Commandes Système", description="Commandes diverses de renseignement et de debug.", color=discord.Color.dark_gold())
        e4.add_field(name="`!joueur <Pseudo>`", value="└ Affiche la fiche de statistiques d'un joueur.", inline=False)
        e4.add_field(name="`!alliance <Nom>`", value="└ Affiche la fiche de statistiques d'une alliance.", inline=False)
        e4.add_field(name="`!force_bilan`", value="└ ⚠️ Déclenche IMMÉDIATEMENT tous les rapports de minuit sur les salons configurés.", inline=False)
        embeds.append(e4)

        view = ConfigPaginator(embeds)
        await ctx.send(embed=embeds[0], view=view)

    # ------------------------------------------------------------------
    # COMMANDES DE CONFIGURATION DU MONDE ET DES SALONS
    # ------------------------------------------------------------------
    @commands.command(name="set_world", aliases=["set_monde"])
    async def cmd_set_world(self, ctx, monde: str, *, nom: str = ""):
        """Modifie le monde surveillé par le bot et efface les anciens suivis."""
        self.world = monde.lower()
        self.world_name = nom if nom else monde.upper()

        # RAZ des trackers car les IDs vont changer avec le nouveau monde
        self.tracked_players = []
        self.tracked_alliances = []
        self.ignored_alliances = []
        self.bilan_ally_id = None
        self.daily_stats = {}
        self.ocean_daily_stats = {}
        self.previous_day_raw = {}
        self.known_town_ids = set()
        self._cache = {}

        self._save_config()
        await ctx.send(f"🌍 Le bot est maintenant configuré sur le monde **{self.world_name}** (`{self.world}`).\n⚠️ *Tous les trackers ont été réinitialisés pour éviter les conflits d'IDs.*")

    @commands.command(name="set_salon_alertes")
    async def cmd_set_salon_alertes(self, ctx):
        self.channel_alertes = ctx.channel.id; self._save_config()
        await ctx.send(f"✅ Salon {ctx.channel.mention} configuré pour recevoir les **alertes en direct**.")

    @commands.command(name="set_salon_bilan")
    async def cmd_set_salon_bilan(self, ctx):
        self.channel_bilan = ctx.channel.id; self._save_config()
        await ctx.send(f"✅ Salon {ctx.channel.mention} configuré pour recevoir le **bilan quotidien de l'alliance**.")

    @commands.command(name="set_salon_mer")
    async def cmd_set_salon_mer(self, ctx):
        self.channel_mer = ctx.channel.id; self._save_config()
        await ctx.send(f"✅ Salon {ctx.channel.mention} configuré pour recevoir le **Top 15 de la Mer**.")

    @commands.command(name="set_salon_top")
    async def cmd_set_salon_top(self, ctx):
        self.channel_top = ctx.channel.id; self._save_config()
        await ctx.send(f"✅ Salon {ctx.channel.mention} configuré pour recevoir les **Top 20 Globaux**.")

    # ------------------------------------------------------------------
    # AUTRES COMMANDES DE CONFIGURATION
    # ------------------------------------------------------------------
    @commands.command(name="set_mer")
    async def cmd_set_mer(self, ctx, mer: int):
        self.target_ocean = mer; self._save_config(); await ctx.send(f"🌊 Suivi configuré pour la **Mer {mer}**.")

    @commands.command(name="set_bilan_ally")
    async def cmd_set_bilan_ally(self, ctx, *, nom_alliance: str):
        for row in (self._get_data("alliances") or []):
            if len(row) >= 2 and urllib.parse.unquote_plus(row[1]).lower() == nom_alliance.lower():
                self.bilan_ally_id = row[0]; self._save_config()
                return await ctx.send(f"📊 Bilan configuré pour l'alliance **{urllib.parse.unquote_plus(row[1])}**.")
        await ctx.send("❌ Alliance introuvable.")

    @commands.command(name="track_joueur")
    async def cmd_track_joueur(self, ctx, *, nom: str):
        for row in (self._get_data("players") or []):
            if len(row) >= 2 and urllib.parse.unquote_plus(row[1]).lower() == nom.lower():
                if row[0] not in self.tracked_players: self.tracked_players.append(row[0]); self._save_config()
                return await ctx.send(f"🎯 Joueur **{urllib.parse.unquote_plus(row[1])}** suivi !")
        await ctx.send("❌ Introuvable.")

    @commands.command(name="untrack_joueur")
    async def cmd_untrack_joueur(self, ctx, *, nom: str):
        for row in (self._get_data("players") or []):
            if len(row) >= 2 and urllib.parse.unquote_plus(row[1]).lower() == nom.lower() and row[0] in self.tracked_players:
                self.tracked_players.remove(row[0]); self._save_config(); return await ctx.send("🗑️ Retiré.")

    @commands.command(name="track_ally")
    async def cmd_track_ally(self, ctx, *, nom: str):
        for row in (self._get_data("alliances") or []):
            if len(row) >= 2 and urllib.parse.unquote_plus(row[1]).lower() == nom.lower():
                if row[0] not in self.tracked_alliances: self.tracked_alliances.append(row[0]); self._save_config()
                return await ctx.send(f"🏛️ Alliance **{urllib.parse.unquote_plus(row[1])}** suivie !")
        await ctx.send("❌ Introuvable.")

    @commands.command(name="untrack_ally")
    async def cmd_untrack_ally(self, ctx, *, nom: str):
        for row in (self._get_data("alliances") or []):
            if len(row) >= 2 and urllib.parse.unquote_plus(row[1]).lower() == nom.lower() and row[0] in self.tracked_alliances:
                self.tracked_alliances.remove(row[0]); self._save_config(); return await ctx.send("🗑️ Retirée.")

    @commands.command(name="ignore_ally")
    async def cmd_ignore_ally(self, ctx, *, nom: str):
        for row in (self._get_data("alliances") or []):
            if len(row) >= 2 and urllib.parse.unquote_plus(row[1]).lower() == nom.lower():
                if row[0] not in self.ignored_alliances: self.ignored_alliances.append(row[0]); self._save_config()
                return await ctx.send(f"🚫 L'alliance **{urllib.parse.unquote_plus(row[1])}** est ignorée du classement Mer.")
        await ctx.send("❌ Introuvable.")

    @commands.command(name="unignore_ally")
    async def cmd_unignore_ally(self, ctx, *, nom: str):
        for row in (self._get_data("alliances") or []):
            if len(row) >= 2 and urllib.parse.unquote_plus(row[1]).lower() == nom.lower() and row[0] in self.ignored_alliances:
                self.ignored_alliances.remove(row[0]); self._save_config(); return await ctx.send("✅ Alliance réintégrée.")

    @commands.command(name="force_bilan")
    async def cmd_force_bilan(self, ctx):
        await ctx.send("🔄 Génération manuelle des bilans (cela enverra les messages dans les différents salons configurés)...")
        await self.daily_summary_loop()

    # ------------------------------------------------------------------
    # COMMANDES INFORMATIVES (Joueur / Ally)
    # ------------------------------------------------------------------
    @commands.command(name="joueur", aliases=["player"])
    async def cmd_joueur(self, ctx, *, nom_joueur: str):
        async with ctx.typing():
            players_data = self._get_data("players")
            if not players_data: return await ctx.send("❌ Impossible d'accéder aux données API.")
            joueur_trouve = next((row for row in players_data if len(row) >= 5 and urllib.parse.unquote_plus(row[1]).lower() == nom_joueur.lower()), None)
            if not joueur_trouve: return await ctx.send(f"❌ Joueur introuvable sur {self.world_name}.")
            alliances_data = self._get_data("alliances")
            nom_alliance = "Aucune"
            if joueur_trouve[2] != "0" and alliances_data:
                nom_alliance = next((urllib.parse.unquote_plus(r[1]) for r in alliances_data if r[0] == joueur_trouve[2]), "Aucune")
            embed = discord.Embed(title=f"🛡️ {self.world_name} : {urllib.parse.unquote_plus(joueur_trouve[1])}", color=discord.Color.gold())
            embed.add_field(name="Rang", value=f"#{joueur_trouve[4]}", inline=True)
            embed.add_field(name="Points", value=f"{int(joueur_trouve[3]):,}", inline=True)
            embed.add_field(name="Villes", value=joueur_trouve[5] if len(joueur_trouve) > 5 else "N/A", inline=True)
            embed.add_field(name="Alliance", value=nom_alliance, inline=False)
            await ctx.send(embed=embed)

    @commands.command(name="alliance", aliases=["ally"])
    async def cmd_alliance(self, ctx, *, nom_alliance: str):
        async with ctx.typing():
            alliances_data = self._get_data("alliances")
            if not alliances_data: return await ctx.send("❌ Impossible d'accéder aux données API.")
            ally = next((row for row in alliances_data if len(row) >= 5 and urllib.parse.unquote_plus(row[1]).lower() == nom_alliance.lower()), None)
            if not ally: return await ctx.send(f"❌ Alliance introuvable sur {self.world_name}.")
            embed = discord.Embed(title=f"🏛️ {self.world_name} : Alliance {urllib.parse.unquote_plus(ally[1])}", color=discord.Color.blue())
            embed.add_field(name="Rang", value=f"#{ally[5] if len(ally) > 5 else 'N/A'}", inline=True)
            embed.add_field(name="Points Totaux", value=f"{int(ally[2]):,}", inline=True)
            embed.add_field(name="Membres", value=ally[4], inline=True)
            embed.add_field(name="Villes", value=ally[3], inline=True)
            await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(GrepolisAPI(bot))
