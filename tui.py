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

DEFAULT_HTML_PATH = "inputs/schedule.html"
DEFAULT_CHOICES_PATH = "inputs/choices.txt"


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
        "[bold #eed49f] [ 1 ]  Lihat Seluruh Jadwal Matkul[/]\n"
        "[bold #a6da95] [ 2 ]  Susun Jadwal Kuliah[/]\n"
        "[bold #8bd5ca] [ 3 ]  Pengaturan Path Input[/]\n\n"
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

    html_path = config["file_html"]
    if not os.path.exists(html_path):
        console.print(f"[bold red][!] File HTML SLCM '{html_path}' tidak ditemukan.[/]")
        console.print(
            "[yellow]Silakan atur path relatif yang benar di menu Pengaturan.[/]"
        )
    else:
        semester = parse_semester(html_path)
        data = parse_jadwal(html_path)
        display_table(data, title=semester)

    console.print(
        "\n[dim white]Tekan [Esc] atau sembarang tombol untuk kembali ke Menu Utama...[/dim white]"
    )
    get_key()


def handle_build_schedule(config):
    """
    Menyusun dan menampilkan jadwal kelas pilihan pengguna berdasarkan file pilihan dan HTML.
    """
    clear_console()
    console = Console()

    html_path = config["file_html"]
    choices_path = config["choices_path"]

    missing = []
    if not os.path.exists(html_path):
        missing.append(f"HTML ({html_path})")
    if not os.path.exists(choices_path):
        missing.append(f"Choices ({choices_path})")

    if missing:
        console.print(
            f"[bold red][!] File input berikut tidak ditemukan: {', '.join(missing)}[/]"
        )
        console.print("[yellow]Silakan sesuaikan path relatif pada menu Pengaturan.[/]")
    else:
        try:
            schedule = build_schedule(html_path, choices_path)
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
    Meminta input path relatif baru dengan dukungan tombol Esc untuk membatalkan dan kembali ke menu Pengaturan.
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
            return path_str if path_str else None
        elif key in ("\x08", "\b"):
            if buf:
                buf.pop()
        elif key and len(key) == 1 and key.isprintable():
            buf.append(key)


def handle_settings(config):
    """
    Menampilkan dan mengelola menu pengaturan lokasi path relatif file masukan.
    """
    console = Console()

    while True:
        clear_console()
        html_status = (
            "[bold green]Ditemukan[/]"
            if os.path.exists(config["file_html"])
            else "[bold red]Tidak Ditemukan[/]"
        )
        choices_status = (
            "[bold green]Ditemukan[/]"
            if os.path.exists(config["choices_path"])
            else "[bold red]Tidak Ditemukan[/]"
        )

        content = (
            f"[bold #8aadf4]Lokasi File Masukan Saat Ini:[/]\n"
            f" 📄 HTML SLCM : [yellow]{config['file_html']}[/] ({html_status})\n"
            f" 📝 Choices   : [yellow]{config['choices_path']}[/] ({choices_status})\n\n"
            f"[bold #eed49f] [ 1 ]  Ubah Path File HTML SLCM[/]\n"
            f"[bold #a6da95] [ 2 ]  Ubah Path File choices.txt[/]\n"
            f"[bold #8bd5ca] [ 3 ]  Reset ke Path Default (folder inputs/)[/]\n\n"
            f"[dim white] [Esc]  Kembali ke Menu Utama[/]"
        )

        panel = Panel(
            Align.center(Text.from_markup(content)),
            title="[bold #f5a97f] PENGATURAN PATH [/]",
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
            new_path = prompt_path_input(
                "Ubah Path File HTML SLCM", config["file_html"]
            )
            if new_path:
                config["file_html"] = new_path
        elif key == "2":
            new_path = prompt_path_input(
                "Ubah Path File choices.txt", config["choices_path"]
            )
            if new_path:
                config["choices_path"] = new_path
        elif key == "3":
            config["file_html"] = DEFAULT_HTML_PATH
            config["choices_path"] = DEFAULT_CHOICES_PATH


def run_tui():
    """
    Menjalankan siklus utama aplikasi berbasis TUI.
    """
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    config = {
        "file_html": DEFAULT_HTML_PATH,
        "choices_path": DEFAULT_CHOICES_PATH,
    }

    while True:
        render_main_menu(config)
        key = get_key()

        if key == "1":
            handle_view_all(config)
        elif key == "2":
            handle_build_schedule(config)
        elif key == "3":
            handle_settings(config)
        elif key == "ESC" or key == "esc" or key == "q" or key == "Q":
            clear_console()
            break
