import discord
from discord.ext import commands
from discord import ui
import os

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

class ModalPatrulha(ui.Modal, title="Agendar Patrulhamento"):
    data = ui.TextInput(label="Data", placeholder="07/12/2026")
    horario = ui.TextInput(label="Horário", placeholder="20:00")
    local = ui.TextInput(label="Cidade / Local", placeholder="Cidade Alta")
    objetivo = ui.TextInput(label="Objetivo", style=discord.TextStyle.paragraph)
    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(title="🚔 Patrulhamento Agendado", color=0xFF0000)
        embed.add_field(name="Data", value=self.data.value, inline=True)
        embed.add_field(name="Horário", value=self.horario.value, inline=True)
        embed.add_field(name="Local", value=self.local.value, inline=False)
        embed.add_field(name="Objetivo", value=self.objetivo.value, inline=False)
        await interaction.response.send_message(embed=embed, view=PresencaView())

class PresencaView(ui.View):
    def __init__(self): super().__init__(timeout=None)
    @ui.button(label="Confirmar presença", style=discord.ButtonStyle.green, emoji="🫡", custom_id="presenca_sim")
    async def sim(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_message(f"🫡 {interaction.user.mention} confirmou presença.")
    @ui.button(label="Não vou", style=discord.ButtonStyle.secondary, custom_id="presenca_nao")
    async def nao(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_message(f"{interaction.user.mention} não vai.", ephemeral=True)

class BotaoPatrulha(ui.View):
    def __init__(self): super().__init__(timeout=None)
    @ui.button(label="Agendar Patrulhamento", style=discord.ButtonStyle.red, emoji="🚔", custom_id="botao_patrulha")
    async def marcar(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_modal(ModalPatrulha())

class FormAlistamento(ui.Modal, title="Alistamento - Equipe Delta"):
    nome = ui.TextInput(label="Nome / Nick")
    idade = ui.TextInput(label="Idade")
    id_jogo = ui.TextInput(label="ID no jogo")
    exp = ui.TextInput(label="Por que quer entrar?", style=discord.TextStyle.paragraph)
    async def on_submit(self, interaction: discord.Interaction):
        canal = discord.utils.get(interaction.guild.text_channels, name="📋-painel-adm")
        embed = discord.Embed(title="Novo alistamento", color=0xFFD700)
        embed.add_field(name="Candidato", value=interaction.user.mention, inline=False)
        embed.add_field(name="Nome", value=self.nome.value, inline=True)
        embed.add_field(name="Idade", value=self.idade.value, inline=True)
        embed.add_field(name="ID", value=self.id_jogo.value, inline=True)
        embed.add_field(name="Sobre", value=self.exp.value, inline=False)
        await canal.send(embed=embed, view=PainelADM(interaction.user))
        await interaction.response.send_message("Ficha enviada. Aguarde o Comando.", ephemeral=True)

class SelectCargo(ui.Select):
    def __init__(self, membro):
        self.membro = membro
        options = [discord.SelectOption(label="Membro Delta", emoji="🛡️"), discord.SelectOption(label="Recruta Elite", emoji="⭐"), discord.SelectOption(label="Patrulheiro Delta", emoji="🚔"), discord.SelectOption(label="Sub-Comando", emoji="⚔️")]
        super().__init__(placeholder="Definir cargo...", options=options, custom_id="select_cargo")
    async def callback(self, interaction: discord.Interaction):
        mapa = {"Membro Delta":"🛡️ Membro Delta", "Recruta Elite":"⭐ Recruta Elite", "Patrulheiro Delta":"🚔 Patrulheiro Delta", "Sub-Comando":"⚔️ Sub-Comando"}
        self.view.cargo_escolhido = mapa[self.values[0]]
        await interaction.response.send_message(f"Cargo: **{self.view.cargo_escolhido}**", ephemeral=True)

class PainelADM(ui.View):
    def __init__(self, membro):
        super().__init__(timeout=None)
        self.membro = membro
        self.cargo_escolhido = "🛡️ Membro Delta"
        self.add_item(SelectCargo(membro))
    @ui.button(label="Aprovar", style=discord.ButtonStyle.green, emoji="🔱", custom_id="aprovar_btn")
    async def aprovar(self, interaction: discord.Interaction, button: ui.Button):
        cargo = discord.utils.get(interaction.guild.roles, name=self.cargo_escolhido)
        await self.membro.add_roles(cargo)
        visitante = discord.utils.get(interaction.guild.roles, name="👀 Visitante")
        if visitante in self.membro.roles:
            await self.membro.remove_roles(visitante)
        await interaction.response.send_message(f"🔱 {self.membro.mention} aprovado como **{self.cargo_escolhido}**.")
    @ui.button(label="Recusar", style=discord.ButtonStyle.red, custom_id="recusar_btn")
    async def recusar(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_message(f"{self.membro.mention} não aprovado.", ephemeral=True)

class BotaoAlistar(ui.View):
    def __init__(self): super().__init__(timeout=None)
    @ui.button(label="Fazer Alistamento", style=discord.ButtonStyle.blurple, emoji="🔱", custom_id="botao_alistar")
    async def alistar(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_modal(FormAlistamento())

@bot.event
async def on_ready():
    print(f"DELTA ONLINE 24H: {bot.user}")
    bot.add_view(BotaoAlistar())
    bot.add_view(BotaoPatrulha())
    bot.add_view(PresencaView())
    for guild in bot.guilds:
        if guild.name == "Equipe Delta":
            canal_alist = discord.utils.get(guild.text_channels, name="📋-alistamento-delta")
            if canal_alist:
                async for msg in canal_alist.history(limit=5):
                    if msg.author == bot.user:
                        try: await msg.delete()
                        except: pass
                embed = discord.Embed(title="🔱 Equipe Delta", description="Seja bem-vindo.\n\nFaça seu alistamento abaixo e aguarde o retorno do Comando.", color=0xFFD700)
                await canal_alist.send(embed=embed, view=BotaoAlistar())
            canal_pat = discord.utils.get(guild.text_channels, name="🗓️-marcar-patrulhamento")
            if canal_pat:
                async for msg in canal_pat.history(limit=5):
                    if msg.author == bot.user:
                        try: await msg.delete()
                        except: pass
                embed2 = discord.Embed(title="🚔 Patrulhamento", description="Agende aqui os patrulhamentos da equipe.", color=0xFF0000)
                await canal_pat.send(embed=embed2, view=BotaoPatrulha())

@bot.event
async def on_member_join(member):
    cargo = discord.utils.get(member.guild.roles, name="👀 Visitante")
    if cargo:
        await member.add_roles(cargo)

TOKEN = os.getenv("TOKEN")
bot.run(TOKEN)
