import re
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from scheduler import is_time_conflict


def display_table(data, title="2026/2027 - Term 1"):
    """
    Menampilkan daftar mata kuliah dalam bentuk tabel Rich ke terminal.
    """
    console = Console()

    table = Table(
        box=box.ROUNDED,
        border_style="#5b6078",
        header_style="bold #8aadf4",
        title=f"[bold #eed49f]{title}[/]",
        title_justify="left",
        show_lines=True,
    )

    table.add_column("Kode", style="#eed49f")
    table.add_column("Mata Kuliah", style="#cad3f5")
    table.add_column("SKS", style="#f9e2af", justify="center")
    table.add_column("Kelas", style="#8bd5ca")
    table.add_column("Waktu", style="#f5a97f")
    table.add_column("Tempat", style="#c6a0f6")
    table.add_column("Dosen", style="#a5adcb")

    for row in data:
        table.add_row(
            row["kode_mk"],
            row["nama_mk"],
            str(row.get("sks", 0)),
            row["kelas"],
            row["waktu"],
            row["tempat"],
            row["dosen"],
        )

    console.print(table)


def show_schedule(schedule):
    """
    Menampilkan jadwal kelas dalam bentuk grid 2D di terminal.
    Kolom = Hari, Baris = Jam Mulai.
    Menolak akses jika ada jadwal yang bentrok.
    """
    console = Console()

    if not schedule:
        console.print("[bold red][!] Tidak ada jadwal yang berhasil disusun.[/]")
        return

    # Check for schedule conflicts
    for i in range(len(schedule)):
        for j in range(i + 1, len(schedule)):
            conflict = is_time_conflict(schedule[i]["slots"], schedule[j]["slots"])
            if conflict:
                s1, s2 = conflict
                console.print("\n")
                console.print(
                    Panel(
                        f"[bold red]❌ AKSES DITOLAK: show_schedule[/bold red]\n\n"
                        f"[yellow]Jadwal tidak dapat ditampilkan karena terdapat bentrok antara:[/yellow]\n\n"
                        f"• [bold cyan]{schedule[i]['data']['kelas']}[/bold cyan] ({s1['raw']})\n"
                        f"  [bold red]BENTROK DENGAN[/bold red]\n"
                        f"• [bold cyan]{schedule[j]['data']['kelas']}[/bold cyan] ({s2['raw']})",
                        title="[bold red] DITOLAK: JADWAL BENTROK [/bold red]",
                        border_style="red",
                        padding=(1, 2),
                    )
                )
                console.print("\n")
                return

    total_sks = sum(item["data"].get("sks", 0) for item in schedule)
    hari_kerja = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"]

    grid_jadwal = {}

    for item in schedule:
        nama_kelas = item["data"]["kelas"]
        nama_mk = item["data"]["nama_mk"]
        sks = item["data"].get("sks", 0)

        for slot in item["slots"]:
            hari = slot["hari"]
            start_time = slot["start"]
            raw_str = slot.get("raw", "")

            waktu_str = slot.get("waktu_str")
            ruangan = slot.get("tempat")

            if not waktu_str or not ruangan or waktu_str == "??" or ruangan == "??":
                waktu_str = "??"
                ruangan = "??"

                match = re.search(
                    r"([A-Za-z]+),\s*(\d{2}\.\d{2})\s*-\s*(\d{2}\.\d{2})(?:\s*\((.*)\))?",
                    raw_str,
                )
                if match:
                    waktu_str = f"{match.group(2)} - {match.group(3)}"
                    ruangan = match.group(4).strip() if match.group(4) else "-"

            if start_time not in grid_jadwal:
                grid_jadwal[start_time] = {d: "" for d in hari_kerja}

            konten_kartu = (
                f"[white]{waktu_str} | {ruangan}[/]\n"
                f"[bold yellow]{nama_kelas}[/] [bold white]- {nama_mk} ({sks} SKS)[/]"
            )

            panel = Panel(
                konten_kartu,
                border_style="#b4befe",
                style="on #4b3bb0",
                expand=True,
                padding=(0, 1),
            )

            grid_jadwal[start_time][hari] = panel

    tabel_ui = Table(
        box=box.HEAVY_HEAD,
        border_style="#5b6078",
        header_style="bold #8aadf4",
        title=f"[bold #eed49f]📅 Jadwal Kuliah Anda (Total: {total_sks} SKS)[/]",
        title_justify="center",
        show_lines=True,
    )

    hari_wajib = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat"]
    hari_aktif = []
    for h in hari_kerja:
        punya_jadwal = any(grid_jadwal[start][h] != "" for start in grid_jadwal)
        if h in hari_wajib or punya_jadwal:
            hari_aktif.append(h)
            tabel_ui.add_column(h, justify="left", ratio=1)

    for start_time in sorted(grid_jadwal.keys()):
        row_data = [grid_jadwal[start_time][h] for h in hari_aktif]
        tabel_ui.add_row(*row_data)

    console.print("\n")
    console.print(tabel_ui)
    console.print(f"[bold green]Total SKS: {total_sks} SKS (Maksimal 24 SKS)[/bold green]\n")
