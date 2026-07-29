from rich.console import Console
from rich.table import Table
from rich import box


def display_table(data):
    console = Console()

    # Skema warna antarmuka dikonfigurasi mengikuti palet Macchiato
    table = Table(
        box=box.ROUNDED,
        border_style="#5b6078",
        header_style="bold #8aadf4",
        title="[bold #eed49f]Data Jadwal Kuliah SIAKWAR Semester Depan[/]",
        title_justify="left",
        show_lines=True,
    )

    table.add_column("Kode", style="#eed49f")
    table.add_column("Mata Kuliah", style="#cad3f5")
    table.add_column("Kelas", style="#8bd5ca")
    table.add_column("Waktu", style="#f5a97f")
    table.add_column("Tempat", style="#c6a0f6")
    table.add_column("Dosen", style="#a5adcb")

    for row in data:
        table.add_row(
            row["kode_mk"],
            row["nama_mk"],
            row["kelas"],
            row["waktu"],
            row["tempat"],
            row["dosen"],
        )

    console.print(table)
