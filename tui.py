import os
import sys
import time
from rich.console import Console
from rich.panel import Panel
from rich.align import Align
from rich.text import Text
from parser import parse_jadwal, parse_semester
from presenter import display_table, show_schedule
from scheduler import (
    build_schedule,
    ScheduleError,
    ScheduleConflictError,
    DuplicateCourseError,
    SKSExceededError,
)
from interactive_tui import launch_interactive_tui
from settings import load_settings, save_settings, DEFAULT_SETTINGS

DEFAULT_HTML_FILES = DEFAULT_SETTINGS["html_files"]
DEFAULT_CHOICES_PATH = DEFAULT_SETTINGS["choices_path"]
DEFAULT_SAVES_DIR = DEFAULT_SETTINGS["saves_dir"]


def get_html_sources(config):
    """
    Mendapatkan list path file HTML SLCM dari konfigurasi.
    """
    if "html_files" in config:
        sources = config["html_files"]
        if isinstance(sources, list):
            return sources
        elif isinstance(sources, str):
            return [sources]
    if "file_html" in config:
        val = config["file_html"]
        return [val] if isinstance(val, str) else list(val)
    return list(DEFAULT_HTML_FILES)


def clear_console():
    """
    Membersihkan tampilan konsol/terminal.
    """
    os.system("cls" if os.name == "nt" else "clear")


def get_key():
    """
    Membaca satu karakter masukan dari keyboard tanpa memerlukan penekanan tombol Enter.
    """
    if os.name == "nt":
        import msvcrt

        ch = msvcrt.getch()
        if ch == b"\x1b":
            return "ESC"
        elif ch == b"\x00" or ch == b"\xe0":
            msvcrt.getch()
            return None
        try:
            return ch.decode("utf-8", errors="ignore")
        except Exception:
            return None
    else:
        try:
            import tty
            import termios

            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                ch = sys.stdin.read(1)
                if ch == "\x1b":
                    return "ESC"
                return ch
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        except Exception:
            val = input()
            if val.strip().lower() in ("esc", "27"):
                return "ESC"
            return val[:1]


def render_main_menu(config):
    """
    Menampilkan menu utama aplikasi secara terpusat (centered) di konsol.
    """
    clear_console()
    console = Console()

    title_text = Text("SUSUN LARPWAL", style="bold #8aadf4", justify="center")
    subtitle_text = Text(
        "Aplikasi Penyusun Jadwal Kuliah SLCM", style="italic #a5adcb", justify="center"
    )

    menu_text = (
        "[bold #a6da95] [ 1 ]  Susun Jadwal Interaktif (Point & Click TUI)[/]\n"
        "[bold #8bd5ca] [ 2 ]  Susun Jadwal dari File Input (choices.txt / JSON)[/]\n"
        "[bold #eed49f] [ 3 ]  Lihat Seluruh Jadwal Matkul[/]\n"
        "[bold #f5bde6] [ 4 ]  Pengaturan & Tema[/]\n\n"
        "[dim white] [Esc]  Keluar Aplikasi[/]"
    )

    panel_content = Text.from_markup(
        f"{title_text.markup}\n{subtitle_text.markup}\n\n{menu_text}"
    )

    panel = Panel(
        Align.center(panel_content),
        title="[bold #f5a97f] MENU UTAMA [/]",
        border_style="#5b6078",
        padding=(1, 4),
        expand=False,
    )

    console.print("\n")
    console.print(Align.center(panel))
    console.print("\n")


def handle_view_all(config):
    """
    Menampilkan seluruh jadwal mata kuliah yang ada di file HTML SLCM.
    """
    clear_console()
    console = Console()

    html_sources = get_html_sources(config)
    existing_files = [p for p in html_sources if os.path.exists(p)]

    if not existing_files:
        console.print(
            f"[bold red][!] Tidak ada file HTML SLCM yang ditemukan pada path: {', '.join(html_sources)}[/]"
        )
        console.print(
            "[yellow]Silakan atur path relatif yang benar di menu Pengaturan.[/]"
        )
    else:
        semester = parse_semester(html_sources)
        data = parse_jadwal(html_sources)
        display_table(data, title=semester)

    console.print(
        "\n[dim white]Tekan [Esc] atau sembarang tombol untuk kembali ke Menu Utama...[/dim white]"
    )
    get_key()


def handle_interactive_tui(config):
    """
    Menjalankan TUI interaktif (point & click) untuk penyusunan jadwal.
    """
    html_sources = get_html_sources(config)
    choices_path = config["choices_path"]
    saves_dir = config.get("saves_dir", DEFAULT_SAVES_DIR)
    theme = config.get("theme", "catppuccin-macchiato")

    existing_files = [p for p in html_sources if os.path.exists(p)]
    if not existing_files:
        console = Console()
        clear_console()
        console.print(
            f"[bold red][!] Tidak ada file HTML SLCM yang ditemukan pada path: {', '.join(html_sources)}[/]"
        )
        console.print("[yellow]Silakan atur path yang benar di menu Pengaturan.[/]")
        console.print(
            "\n[dim white]Tekan [Esc] atau sembarang tombol untuk kembali...[/dim white]"
        )
        get_key()
        return

    launch_interactive_tui(
        html_sources, choices_path, saves_dir=saves_dir, theme=theme, load_choices=False
    )


def handle_build_schedule(config):
    """
    Menyusun dan menampilkan jadwal kelas pilihan pengguna berdasarkan file pilihan dan HTML.
    """
    clear_console()
    console = Console()

    html_sources = get_html_sources(config)
    choices_path = config["choices_path"]

    missing = []
    existing_files = [p for p in html_sources if os.path.exists(p)]
    if not existing_files:
        missing.append(f"HTML ({', '.join(html_sources)})")
    if not os.path.exists(choices_path):
        missing.append(f"Choices ({choices_path})")

    if missing:
        console.print(
            f"[bold red][!] File input berikut tidak ditemukan: {', '.join(missing)}[/]"
        )
        console.print("[yellow]Silakan sesuaikan path pada menu Pengaturan.[/]")
    else:
        try:
            schedule = build_schedule(html_sources, choices_path)
            time.sleep(0.5)
            clear_console()
            console = Console()
            show_schedule(schedule)
        except ScheduleError as e:
            console.print("\n")
            console.print(
                Panel(
                    Text.from_markup(str(e)),
                    title="[bold red] ERROR: GAGAL MENYUSUN JADWAL [/bold red]",
                    border_style="red",
                    padding=(1, 2),
                )
            )

    console.print(
        "\n[dim white]Tekan [Esc] atau sembarang tombol untuk kembali ke Menu Utama...[/dim white]"
    )
    get_key()


def prompt_path_input(title, current_val):
    """
    Meminta input path relatif atau absolut baru dengan dukungan tombol Esc.
    """
    console = Console()
    buf = []

    while True:
        clear_console()
        current_str = "".join(buf)

        content = (
            f"[bold #8aadf4]{title}[/]\n"
            f"[dim white]Path saat ini: [yellow]{current_val}[/][/dim white]\n\n"
            f"Path baru: [bold yellow]{current_str}[/][blink]_[/blink]\n\n"
            f"[dim white]Tekan [Enter] untuk menyimpan, atau [Esc] untuk membatalkan.[/dim white]"
        )

        panel = Panel(
            Align.center(Text.from_markup(content)),
            title="[bold #f5a97f] UBAH PATH [/]",
            border_style="#5b6078",
            padding=(1, 4),
            expand=False,
        )

        console.print("\n")
        console.print(Align.center(panel))
        console.print("\n")

        key = get_key()
        if key == "ESC" or key == "esc":
            return None
        elif key in ("\r", "\n"):
            path_str = "".join(buf).strip()
            if path_str:
                return path_str
            return None
        elif key in ("\x08", "\b"):
            if buf:
                buf.pop()
        elif key and len(key) == 1 and key.isprintable():
            buf.append(key)


def prompt_theme_input(current_theme):
    """
    Memilih tema/palet warna TUI (Textual).
    """
    themes = [
        ("1", "catppuccin-macchiato"),
        ("2", "catppuccin-mocha"),
        ("3", "dracula"),
        ("4", "nord"),
        ("5", "tokyo-night"),
        ("6", "monokai"),
        ("7", "gruvbox"),
        ("8", "textual-dark"),
        ("9", "textual-light"),
    ]

    console = Console()
    while True:
        clear_console()
        theme_list_str = "\n".join(
            f"[bold #eed49f] [ {num} ] {t_name}[/]"
            + (" [bold green](aktif)[/]" if t_name == current_theme else "")
            for num, t_name in themes
        )

        content = (
            f"[bold #8aadf4]Pilih Palet Warna TUI (Textual Theme):[/]\n"
            f"[dim white]Tema saat ini: [yellow]{current_theme}[/][/dim white]\n\n"
            f"{theme_list_str}\n\n"
            f"[dim white]Tekan nomor 1-9 untuk memilih, atau [Esc] untuk membatalkan.[/dim white]"
        )

        panel = Panel(
            Align.center(Text.from_markup(content)),
            title="[bold #f5a97f] PALET WARNA TUI [/]",
            border_style="#5b6078",
            padding=(1, 4),
            expand=False,
        )

        console.print("\n")
        console.print(Align.center(panel))
        console.print("\n")

        key = get_key()
        if key == "ESC" or key == "esc":
            return None
        for num, t_name in themes:
            if key == num:
                return t_name


def handle_settings(config):
    """
    Menampilkan dan mengelola menu pengaturan lokasi path/folder serta tema TUI.
    """
    console = Console()

    while True:
        clear_console()
        html_sources = get_html_sources(config)
        html_status_lines = []
        for idx, path_item in enumerate(html_sources, 1):
            st = (
                "[bold green]Ditemukan[/]"
                if os.path.exists(path_item)
                else "[bold red]Tidak Ditemukan[/]"
            )
            html_status_lines.append(
                f" 📄 HTML {idx}        : [yellow]{path_item}[/] ({st})"
            )

        html_status_str = "\n".join(html_status_lines)
        choices_status = (
            "[bold green]Ditemukan[/]"
            if os.path.exists(config["choices_path"])
            else "[bold red]Tidak Ditemukan[/]"
        )
        saves_status = (
            "[bold green]Ditemukan[/]"
            if os.path.exists(config["saves_dir"])
            else "[bold yellow]Siap Dibuat[/]"
        )
        theme_val = config.get("theme", "catppuccin-macchiato")

        content = (
            f"[bold #8aadf4]Pengaturan Aplikasi Saat Ini (Tersimpan di settings.json):[/]\n"
            f"{html_status_str}\n"
            f" 📝 Choices     : [yellow]{config['choices_path']}[/] ({choices_status})\n"
            f" 💾 Folder Save  : [yellow]{config['saves_dir']}[/] ({saves_status})\n"
            f" 🎨 Palet Warna  : [cyan]{theme_val}[/]\n\n"
            f"[bold #eed49f] [ 1 ]  Ubah Path File HTML SLCM (Pisahkan koma jika multiple)[/]\n"
            f"[bold #a6da95] [ 2 ]  Ubah Path File choices.txt[/]\n"
            f"[bold #8bd5ca] [ 3 ]  Ubah Folder Output Simpan (saves/)[/]\n"
            f"[bold #f5a97f] [ 4 ]  Ubah Palet Warna TUI (Textual Theme)[/]\n"
            f"[bold #f5bde6] [ 5 ]  Reset ke Pengaturan Default[/]\n\n"
            f"[dim white] [Esc]  Kembali ke Menu Utama[/]"
        )

        panel = Panel(
            Align.center(Text.from_markup(content)),
            title="[bold #f5a97f] PENGATURAN & TEMA [/]",
            border_style="#5b6078",
            padding=(1, 4),
            expand=False,
        )

        console.print("\n")
        console.print(Align.center(panel))
        console.print("\n")

        key = get_key()
        if key == "ESC" or key == "esc":
            break
        elif key == "1":
            raw_input = prompt_path_input(
                "Ubah Path File HTML SLCM (Pisahkan dengan koma jika multiple)",
                ", ".join(html_sources),
            )
            if raw_input:
                new_list = [
                    os.path.normpath(os.path.expanduser(p.strip()))
                    for p in raw_input.split(",")
                    if p.strip()
                ]
                if new_list:
                    config["html_files"] = new_list
                    save_settings(config)
        elif key == "2":
            new_path = prompt_path_input(
                "Ubah Path File choices.txt (Relatif / Absolut)", config["choices_path"]
            )
            if new_path:
                config["choices_path"] = os.path.normpath(os.path.expanduser(new_path))
                save_settings(config)
        elif key == "3":
            new_path = prompt_path_input(
                "Ubah Folder Output Simpan (Relatif / Absolut)", config["saves_dir"]
            )
            if new_path:
                config["saves_dir"] = os.path.normpath(os.path.expanduser(new_path))
                save_settings(config)
        elif key == "4":
            new_theme = prompt_theme_input(theme_val)
            if new_theme:
                config["theme"] = new_theme
                save_settings(config)
        elif key == "5":
            config.clear()
            config.update(DEFAULT_SETTINGS)
            save_settings(config)


def run_tui():
    """
    Menjalankan siklus utama aplikasi berbasis TUI.
    """
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    config = load_settings()

    while True:
        render_main_menu(config)
        key = get_key()

        if key == "1":
            handle_interactive_tui(config)
        elif key == "2":
            handle_build_schedule(config)
        elif key == "3":
            handle_view_all(config)
        elif key == "4":
            handle_settings(config)
        elif key == "ESC" or key == "esc" or key == "q" or key == "Q":
            clear_console()
            break
