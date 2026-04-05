import os
import sys
import time
import platform
import traceback
import asyncio
import types
from types import ModuleType
from typing import Dict, cast

# --- Fix audioop missing in Python 3.13+ ---
if sys.version_info >= (3, 13):
    fake_audioop = cast(ModuleType, types.ModuleType("audioop"))
    setattr(fake_audioop, "ratecv", lambda *args, **kwargs: (b"", (0, 0)))
    sys.modules["audioop"] = fake_audioop

# --- Fix frozen/exe path for imports ---
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
    sys.path.insert(0, BASE_DIR)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

import discord
import aiohttp
from colorama import Fore, Back, init as colorama_init, Style
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import (
    Progress,
    SpinnerColumn,
    TimeElapsedColumn,
    BarColumn,
    TextColumn
)
from rich.live import Live
from rich.text import Text
from rich.spinner import Spinner
from rich.align import Align
from rich import box
from pyfiglet import Figlet
from replicator import Clone

# === Colorama safe dim color (replaces BRIGHT_BLACK) ===
DIM = Style.DIM
RESET = Style.RESET_ALL

# === Init ===
colorama_init()
console = Console()
version = '2.0'
versao_python = sys.version.split()[0]
client = discord.Client()
SUPPORT_LINK = "https://discord.gg/xVpgjdJ2yD"
RESOURCES = os.path.join(BASE_DIR, 'resources')

# === Utility ===
def restart():
    if getattr(sys, 'frozen', False):
        os.execl(sys.executable, sys.executable)
    else:
        os.execl(sys.executable, sys.executable, *sys.argv)

# === Audio Player ===
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "1"
try:
    import pygame
    class AudioPlayer:
        def __init__(self, console):
            self.console = console
            try:
                pygame.mixer.init()
                self.initialized = True
            except Exception:
                self.initialized = False

        def play_audio(self, file: str, loop: bool = False):
            if not self.initialized:
                return
            full_path = os.path.join(RESOURCES, file)
            if os.path.exists(full_path):
                try:
                    sound = pygame.mixer.Sound(full_path)
                    sound.play(loops=-1 if loop else 0)
                except Exception:
                    pass

        def stop(self):
            if self.initialized:
                pygame.mixer.stop()

    audio_player = AudioPlayer(console)
except ImportError:
    class DummyAudioPlayer:
        def play_audio(self, *args, **kwargs): pass
        def stop(self): pass
    audio_player = DummyAudioPlayer()

# === UI Helpers ===
def clear_screen():
    os.system('cls' if platform.system() == 'Windows' else 'clear')

def ascii_banner(text: str, font: str = 'slant') -> str:
    return Figlet(font=font).renderText(text)

def print_logo():
    banner = ascii_banner("ZynmaX")
    sub    = ascii_banner("Clonner", font="small")
    console.print(Align.center(f"[bright_magenta]{banner}[/]"))
    console.print(Align.center(f"[blue]{sub}[/]"))
    console.print(Align.center("[dim]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/]"))
    console.print(Align.center(
        f"[dim cyan]  Discord Server Cloner  [/][dim]|[/][dim magenta]  Dev By : ! Mr.Zihuu  [/][dim]|[/][dim blue]  v{version}  [/]"
    ))
    console.print(Align.center("[dim]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/]"))
    console.print()

def print_status(text: str, color: str = "cyan"):
    console.print(f"  [{color}]◆  {text}[/]")

def section_header(title: str, color: str = "cyan"):
    console.print()
    pad = "─" * max(0, 50 - len(title))
    console.print(f"  [{color}]┌─ {title} {pad}┐[/]")
    console.print()

def section_footer(color: str = "cyan"):
    console.print(f"  [{color}]└{'─' * 57}┘[/]")
    console.print()

def big_loading_spinner(task_message: str, duration: float = 3.0):
    spinner = Spinner(name="dots12", style="bright_magenta", text=Text(f"  {task_message}...", style="cyan"))
    start_time = time.time()
    with Live(spinner, refresh_per_second=20):
        while time.time() - start_time < duration:
            time.sleep(0.05)
            elapsed = time.time() - start_time
            spinner.text = Text(f"  {task_message}  [{elapsed:.1f}s]", style="cyan")
        spinner.text = Text(f"  {task_message}  [done]", style="bright_green")
        time.sleep(0.4)

def show_progress_bar(task_message: str):
    with Progress(
        TextColumn("  [dim]▸[/]"),
        TextColumn("[cyan]{task.description}[/]"),
        BarColumn(
            bar_width=40,
            complete_style="bright_magenta",
            finished_style="bright_green",
            pulse_style="blue"
        ),
        TextColumn("[dim]{task.percentage:>3.0f}%[/]"),
        TimeElapsedColumn(),
        transient=True,
        expand=False
    ) as progress:
        task = progress.add_task(task_message, total=100)
        for _ in range(100):
            progress.update(task, advance=1)
            time.sleep(0.025)

# === YES/NO Prompt ===
def ask_yes_no(label: str, default: bool = True) -> bool:
    yes_str = f"{Fore.GREEN}Y{RESET}"
    no_str  = f"{Fore.RED}N{RESET}"
    hint    = f"[{yes_str}/{Fore.RED}n{RESET}]" if default else f"[{Fore.GREEN}y{RESET}/{no_str}]"

    while True:
        sys.stdout.write(f"  {DIM}▸{RESET}  {Fore.CYAN}{label:<40}{RESET}  {hint}  {DIM}:{RESET} ")
        sys.stdout.flush()
        raw = input().strip().lower()

        if raw in ("", "y", "yes"):
            result = True
        elif raw in ("n", "no"):
            result = False
        else:
            print_status("Enter Y or N", "yellow")
            continue

        tag  = f"{Fore.GREEN}YES{RESET}" if result else f"{Fore.RED}NO{RESET}"
        mark = f"{Fore.GREEN}✔{RESET}"   if result else f"{Fore.RED}✘{RESET}"
        sys.stdout.write(f"\r  {mark}  {Fore.CYAN}{label:<40}{RESET}  {tag}\n")
        sys.stdout.flush()
        return result

# === Preferences ===
def get_user_preferences() -> Dict[str, bool]:
    clear_screen()
    print_logo()

    console.print(Align.center("[dim]Configure what to clone from the source server[/]"))
    console.print(Align.center(f"[dim]Press {Fore.GREEN}Y{RESET} / {Fore.RED}N{RESET} or ENTER for default[/dim]"))
    console.print()

    section_header("SERVER", "magenta")
    guild_edit = ask_yes_no("Copy server name & icon?", default=True)
    section_footer("magenta")

    section_header("ROLES", "blue")
    roles_delete = ask_yes_no("Delete existing roles first?", default=True)
    roles_create = ask_yes_no("Copy roles from source?",      default=True)
    section_footer("blue")

    section_header("CHANNELS & CATEGORIES", "cyan")
    channels_delete   = ask_yes_no("Delete existing channels first?", default=True)
    categories_create = ask_yes_no("Copy categories?",                default=True)
    channels_create   = ask_yes_no("Copy channels?",                  default=True)
    section_footer("cyan")

    preferences = {
        'guild_edit':        guild_edit,
        'channels_delete':   channels_delete,
        'roles_delete':      roles_delete,
        'roles_create':      roles_create,
        'categories_create': categories_create,
        'channels_create':   channels_create,
    }

    # Summary table
    console.print()
    t = Table(
        box=box.SIMPLE_HEAD,
        border_style="dim",
        header_style="bold white",
        show_header=True,
        expand=False,
        padding=(0, 2),
    )
    t.add_column("Option", style="cyan",  justify="left")
    t.add_column("Status", justify="center")

    labels = {
        'guild_edit':        "Server name & icon",
        'roles_delete':      "Delete old roles",
        'roles_create':      "Copy roles",
        'channels_delete':   "Delete old channels",
        'categories_create': "Copy categories",
        'channels_create':   "Copy channels",
    }
    for key, lbl in labels.items():
        val    = preferences[key]
        status = "[bright_green]✔  YES[/]" if val else "[bright_red]✘  NO[/]"
        t.add_row(lbl, status)

    console.print(Align.center(t))
    console.print()

    while True:
        sys.stdout.write(f"  {Fore.YELLOW}Proceed with these settings?{RESET}  [{Fore.GREEN}Y{RESET}/{Fore.RED}n{RESET}]  {DIM}:{RESET} ")
        sys.stdout.flush()
        raw = input().strip().lower()
        if raw in ("", "y", "yes"):
            break
        elif raw in ("n", "no"):
            return get_user_preferences()
        else:
            print_status("Enter Y or N", "yellow")

    clear_screen()
    print_logo()
    return preferences

# === Documentation ===
def show_documentation():
    clear_screen()
    print_logo()
    console.print(Panel(
        f"""  [cyan]What gets cloned:[/]

  [white]•[/] [white]Roles[/]          [dim]— permissions, color, hoist[/]
  [white]•[/] [white]Categories[/]     [dim]— with permission overwrites[/]
  [white]•[/] [white]Text channels[/]  [dim]— topic, slowmode, nsfw, position[/]
  [white]•[/] [white]Voice channels[/] [dim]— bitrate, user limit, position[/]
  [white]•[/] [white]Server icon[/]    [dim]— and server name[/]

  [cyan]How to use:[/]

  [dim]1.[/] [white]Enter your user token[/]
  [dim]2.[/] [white]Enter source server ID[/]
  [dim]3.[/] [white]Enter destination server ID[/]
  [dim]4.[/] [white]Choose what to clone[/]

  [dim]Support:[/] [blue]{SUPPORT_LINK}[/]""",
        title="[white] DOCUMENTATION [/]",
        border_style="blue",
        padding=(1, 2),
    ))
    console.print()
    input(f"  {DIM}Press ENTER to go back...{RESET}")

# === Tips ===
def show_tips():
    clear_screen()
    print_logo()
    console.print(Panel(
        """  [cyan]Keys:[/]

  [white]Y / ENTER[/]   [dim]→[/] [white]Confirm / Yes[/]
  [white]N[/]           [dim]→[/] [white]No / Retry[/]
  [white]Ctrl+C[/]      [dim]→[/] [white]Force quit[/]

  [cyan]Requirements:[/]

  [white]•[/] [white]Your account must be in both servers[/]
  [white]•[/] [white]You need Manage Roles + Channels + Guild[/]
  [white]•[/] [white]Server IDs must be numeric[/]
  [white]•[/] [white]Token must be a valid user token[/]""",
        title="[white] TIPS & SHORTCUTS [/]",
        border_style="magenta",
        padding=(1, 2),
    ))
    console.print()
    input(f"  {DIM}Press ENTER to go back...{RESET}")

# === Main Menu ===
def show_main_menu():
    while True:
        clear_screen()
        print_logo()

        console.print(Panel(
            f"\n"
            f"  [{Fore.CYAN}1{RESET}]  [cyan]Start Cloner[/]         [dim]→ Clone a Discord server[/]\n\n"
            f"  [{Fore.MAGENTA}2{RESET}]  [magenta]Documentation[/]        [dim]→ How to use ZynmaX[/]\n\n"
            f"  [{Fore.BLUE}3{RESET}]  [blue]Tips & Shortcuts[/]     [dim]→ Helpful info[/]\n\n"
            f"  [{Fore.RED}4{RESET}]  [red]Exit[/]                 [dim]→ Close the program[/]\n",
            title="[white] MAIN MENU [/]",
            border_style="dim",
            padding=(0, 2),
        ))

        sys.stdout.write(f"  {DIM}Select option{RESET}  [{Fore.CYAN}1{RESET}-{Fore.RED}4{RESET}]  {DIM}:{RESET} ")
        sys.stdout.flush()
        choice = input().strip()

        if choice == '1':
            return
        elif choice == '2':
            show_documentation()
        elif choice == '3':
            show_tips()
        elif choice == '4':
            clear_screen()
            print_logo()
            print_status("Goodbye!", "red")
            time.sleep(1)
            sys.exit()
        else:
            print_status("Invalid choice — enter 1, 2, 3 or 4", "red")
            time.sleep(1.5)

# === Cloning ===
async def perform_cloning(guild_to: discord.Guild, guild_from: discord.Guild, preferences: Dict[str, bool]):
    try:
        audio_player.play_audio("cloning.mp3", loop=True)

        steps = []
        if preferences.get('channels_delete'):   steps.append(("Deleting existing channels",  Clone.channels_delete(guild_to)))
        if preferences.get('roles_delete'):      steps.append(("Deleting existing roles",     Clone.roles_delete(guild_to)))
        if preferences.get('roles_create'):      steps.append(("Cloning roles",               Clone.roles_create(guild_to, guild_from)))
        if preferences.get('categories_create'): steps.append(("Cloning categories",          Clone.categories_create(guild_to, guild_from)))
        if preferences.get('channels_create'):   steps.append(("Cloning channels",            Clone.channels_create(guild_to, guild_from)))
        if preferences.get('guild_edit'):        steps.append(("Updating server settings",    Clone.guild_edit(guild_to, guild_from)))

        total = len(steps)
        for i, (label, coro) in enumerate(steps, 1):
            console.print(f"  [dim][{i}/{total}][/]  [cyan]{label}[/]")
            show_progress_bar(label)
            try:
                await coro
            except discord.HTTPException as e:
                if e.status == 429:
                    retry_after = getattr(e, 'retry_after', 5)
                    print_status(f"Rate limited — waiting {retry_after}s", "yellow")
                    await asyncio.sleep(retry_after)
                    await coro
                else:
                    raise
            print_status(f"{label} — done", "bright_green")

        audio_player.stop()
        audio_player.play_audio("done.mp3")

    except Exception:
        audio_player.stop()
        raise

# === Entry Point ===
show_main_menu()
clear_screen()
print_logo()

while True:
    console.print(Panel(
        "[dim]Enter your credentials below[/]",
        title="[white] LOGIN [/]",
        border_style="dim",
        padding=(0, 2),
    ))
    console.print()

    sys.stdout.write(f"  {Fore.YELLOW}Token{RESET}                {DIM}:{RESET} ")
    sys.stdout.flush()
    token = input().strip()

    sys.stdout.write(f"  {Fore.YELLOW}Source Server ID{RESET}     {DIM}:{RESET} ")
    sys.stdout.flush()
    guild_s = input().strip()

    sys.stdout.write(f"  {Fore.YELLOW}Destination Server ID{RESET} {DIM}:{RESET} ")
    sys.stdout.flush()
    guild = input().strip()

    console.print()

    t = Table(box=box.SIMPLE, border_style="dim", show_header=False, padding=(0, 2))
    t.add_column("Field", style="dim",   justify="right")
    t.add_column("Value", style="white", justify="left")
    t.add_row("Token",       "*" * min(len(token), 24) + "...")
    t.add_row("Source ID",   guild_s)
    t.add_row("Destination", guild)
    console.print(Align.center(t))
    console.print()

    sys.stdout.write(f"  {Fore.YELLOW}Is this correct?{RESET}  [{Fore.GREEN}Y{RESET}/{Fore.RED}n{RESET}]  {DIM}:{RESET} ")
    sys.stdout.flush()
    confirm = input().strip().upper()

    if confirm in ("Y", "YES", ""):
        if not (guild_s.isnumeric() and guild.isnumeric()):
            print_status("Server IDs must be numbers!", "red")
            time.sleep(2)
            clear_screen()
            print_logo()
            continue
        break
    else:
        clear_screen()
        print_logo()

input_guild_id  = guild_s
output_guild_id = guild

@client.event
async def on_ready():
    try:
        clear_screen()
        print_logo()

        t = Table(
            box=box.SIMPLE_HEAD,
            border_style="dim",
            header_style="bold white",
            expand=False,
            padding=(0, 3),
        )
        t.add_column("Component",    style="cyan",    justify="left")
        t.add_column("Version",      style="magenta", justify="center")
        t.add_row("ZynmaX Clonner",  version)
        t.add_row("discord.py-self", discord.__version__)
        t.add_row("Python",          versao_python)
        console.print(Align.center(t))
        console.print()

        big_loading_spinner("Authenticating", 2)

        guild_from = client.get_guild(int(input_guild_id))
        guild_to   = client.get_guild(int(output_guild_id))
        if not guild_from or not guild_to:
            raise ValueError("Invalid server IDs — make sure you are in both servers.")

        console.print()
        console.print(Align.center(
            f"[dim]Source:[/]  [cyan]{guild_from.name}[/]"
            f"  [dim]→[/]  "
            f"[magenta]{guild_to.name}[/]  [dim]:Destination[/]"
        ))
        console.print()

        preferences = get_user_preferences()
        if not any(preferences.values()):
            preferences = {k: True for k in preferences}

        perms = guild_to.me.guild_permissions if guild_to.me else None
        if not perms or not (perms.manage_guild and perms.manage_roles and perms.manage_channels):
            print_status("Insufficient permissions — logging structure only.", "red")
            Clone.log_server_structure(guild_from)
        else:
            await perform_cloning(guild_to, guild_from, preferences)

        console.print()
        console.print(Panel(
            Align.center("[bright_green]Server cloned successfully![/]\n[dim]Window closes in 10 seconds...[/]"),
            title="[bright_green] COMPLETE [/]",
            border_style="bright_green",
            padding=(1, 4),
        ))
        await asyncio.sleep(10)
        await client.close()

    except Exception as e:
        audio_player.stop()
        console.print()
        console.print(Panel(
            f"  [red]{str(e)}[/]\n\n"
            f"  [dim]Support:[/] [blue]{SUPPORT_LINK}[/]",
            title="[red] ERROR [/]",
            border_style="red",
            padding=(1, 2),
        ))
        traceback.print_exc()
        console.print()
        input(f"  {DIM}Press ENTER to restart...{RESET}")
        restart()

try:
    client.run(token)
except discord.LoginFailure:
    audio_player.stop()
    console.print()
    console.print(Panel(
        "  [red]Invalid token — please check and try again.[/]",
        title="[red] LOGIN FAILED [/]",
        border_style="red",
        padding=(1, 2),
    ))
    console.print()
    input(f"  {DIM}Press ENTER to restart...{RESET}")
    restart()