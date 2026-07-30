import os
import json
import datetime
from rich.text import Text
from rich.panel import Panel
from rich.console import Console

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, VerticalScroll
from textual.widgets import Header, Footer, DataTable, Static, Button, Input, Label
from textual.screen import ModalScreen, Screen

from parser import parse_jadwal, parse_semester
from scheduler import validate_schedule_choices
from presenter import show_schedule
from settings import load_settings, save_settings


class ScheduleGridModal(ModalScreen):
    """Modal screen to display 2D schedule grid (show_schedule)."""

    BINDINGS = [("escape", "dismiss_modal", "Tutup")]

    def action_dismiss_modal(self) -> None:
        self.dismiss()

    def __init__(self, schedule_data, semester_title):

        super().__init__()
        self.schedule_data = schedule_data
        self.semester_title = semester_title

    def compose(self) -> ComposeResult:
        with Container(id="grid-modal-box"):
            yield Label(f"📅 {self.semester_title}", id="grid-modal-title")
            with VerticalScroll(id="grid-modal-scroll"):
                yield Static(id="grid-modal-content")
            yield Button("Tutup [Esc]", id="btn-close-modal", variant="primary")

    def on_mount(self) -> None:
        console = Console(record=True, width=120)
        show_schedule(self.schedule_data)
        rendered_text = console.export_text()
        rich_render = console.export_html(inline_styles=True)
        # Use Rich console print output capture
        static_widget = self.query_one("#grid-modal-content", Static)

        # Re-render show_schedule to Rich renderable
        from rich.table import Table
        from rich import box
        from scheduler import is_time_conflict
        import re

        total_sks = sum(item["data"].get("sks", 0) for item in self.schedule_data)
        hari_kerja = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"]
        grid_jadwal = {}

        for item in self.schedule_data:
            nama_kelas = item["data"]["kelas"]
            nama_mk = item["data"]["nama_mk"]
            sks = item["data"].get("sks", 0)

            for slot in item["slots"]:
                hari = slot["hari"]
                start_time = slot["start"]
                raw_str = slot.get("raw", "")
                waktu_str = slot.get("waktu_str") or "??"
                ruangan = slot.get("tempat") or "??"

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

        hari_aktif = [
            h for h in hari_kerja if any(grid_jadwal[s][h] != "" for s in grid_jadwal)
        ]
        for h in hari_aktif:
            tabel_ui.add_column(h, justify="left", ratio=1)

        for start_time in sorted(grid_jadwal.keys()):
            row_data = [grid_jadwal[start_time][h] for h in hari_aktif]
            tabel_ui.add_row(*row_data)

        static_widget.update(tabel_ui)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-close-modal":
            self.dismiss()


class SaveNotificationModal(ModalScreen):
    """Modal screen for save confirmation."""

    BINDINGS = [("escape", "dismiss_modal", "Tutup")]

    def action_dismiss_modal(self) -> None:
        self.dismiss()

    def __init__(self, message):

        super().__init__()
        self.message = message

    def compose(self) -> ComposeResult:
        with Container(id="save-modal-box"):
            yield Label("💾 PERINGATAN / INFORMASI", id="save-modal-title")
            yield Static(self.message, id="save-modal-content")
            yield Button("OK", id="btn-ok-save", variant="success")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-ok-save":
            self.dismiss()


class ThemeSelectionModal(ModalScreen):
    """Modal screen for selecting color palette/theme."""

    BINDINGS = [("escape", "dismiss_modal", "Tutup")]

    THEMES = [
        "catppuccin-macchiato",
        "catppuccin-mocha",
        "dracula",
        "nord",
        "tokyo-night",
        "monokai",
        "gruvbox",
        "textual-dark",
        "textual-light",
    ]

    def action_dismiss_modal(self) -> None:
        self.dismiss(None)

    def compose(self) -> ComposeResult:
        with Container(id="save-modal-box"):
            yield Label("🎨 PILIH PALET WARNA (THEME)", id="save-modal-title")
            with VerticalScroll(id="theme-scroll"):
                for t_name in self.THEMES:
                    yield Button(t_name, id=f"theme-{t_name}", classes="sidebar-btn")
            yield Button(
                "Batal [Esc]",
                id="btn-cancel-theme",
                variant="error",
                classes="sidebar-btn",
            )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        btn_id = event.button.id
        if btn_id.startswith("theme-"):
            chosen = btn_id.replace("theme-", "")
            self.dismiss(chosen)
        elif btn_id == "btn-cancel-theme":
            self.dismiss(None)


class ScheduleBuilderApp(App):
    """Interactive TUI Application for Schedule Building."""

    TITLE = "SusunLarpwal"
    SUB_TITLE = "Aplikasi Penyusun Jadwal Kuliah SLCM UI"

    CSS = """
    Screen {
        layout: horizontal;
        background: $surface;
    }

    #left-pane {
        width: 75%;
        height: 100%;
        border-right: heavy $accent;
        padding: 1;
    }

    #right-pane {
        width: 25%;
        height: 100%;
        padding: 1;
        background: $panel;
    }

    #search-box {
        margin-bottom: 1;
    }

    #class-table {
        height: 1fr;
    }

    #sidebar-header {
        text-align: center;
        text-style: bold;
        background: $accent;
        color: $text;
        padding: 1;
        margin-bottom: 1;
    }

    #sks-counter {
        text-align: center;
        text-style: bold;
        margin-bottom: 1;
        padding: 1;
        border: solid $accent;
    }

    #selected-list {
        height: 1fr;
        border: solid $primary;
        margin-bottom: 1;
    }

    #error-panel {
        height: auto;
        max-height: 12;
        margin-bottom: 1;
    }

    #button-container {
        height: auto;
        layout: vertical;
    }

    .sidebar-btn {
        width: 100%;
        margin-bottom: 1;
    }

    #grid-modal-box, #save-modal-box {
        padding: 2;
        width: 90%;
        height: 85%;
        background: $panel;
        border: thick $accent;
        align: center middle;
    }

    #save-modal-box {
        width: 60%;
        height: 40%;
    }

    #grid-modal-title, #save-modal-title {
        text-style: bold;
        text-align: center;
        margin-bottom: 1;
    }

    #grid-modal-scroll {
        height: 1fr;
        margin-bottom: 1;
    }

    #btn-close-modal, #btn-ok-save {
        width: 100%;
    }
    """

    BINDINGS = [
        ("escape", "quit_app", "Kembali / Keluar"),
        ("ctrl+s", "save_schedule", "Simpan Jadwal"),
        ("ctrl+v", "view_schedule", "Lihat Jadwal"),
        ("ctrl+t", "change_theme", "Ganti Tema"),
    ]

    def __init__(
        self,
        html_path,
        choices_path,
        saves_dir="saves",
        theme="catppuccin-macchiato",
        max_sks=24,
        load_choices=False,
    ):
        super().__init__()
        self.html_path = os.path.expanduser(html_path)
        self.choices_path = os.path.expanduser(choices_path)
        self.saves_dir = os.path.expanduser(saves_dir)
        self.theme_name = theme
        self.max_sks = max_sks

        self.all_classes = (
            parse_jadwal(self.html_path) if os.path.exists(self.html_path) else []
        )
        self.semester_title = (
            parse_semester(self.html_path)
            if os.path.exists(self.html_path)
            else "Term 1"
        )
        self.selected_classes = set()

        # Load initial choices only if explicitly enabled
        if load_choices and os.path.exists(choices_path):
            try:
                with open(choices_path, "r", encoding="utf-8") as f:
                    for line in f:
                        c_name = line.strip()
                        if c_name:
                            self.selected_classes.add(c_name)
            except Exception:
                pass

        self.validation_result = {}

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal():
            with Vertical(id="left-pane"):
                yield Input(
                    placeholder="🔍 Cari mata kuliah, kode, atau dosen...",
                    id="search-box",
                )
                yield DataTable(id="class-table", cursor_type="row")
            with Vertical(id="right-pane"):
                yield Label("📌 JADWAL TERPILIH", id="sidebar-header")
                yield Static(id="sks-counter")
                with VerticalScroll(id="selected-list"):
                    yield Static(id="selected-list-content")
                yield Static(id="error-panel")
                with Vertical(id="button-container"):
                    yield Button(
                        "👁 Lihat Jadwal",
                        id="btn-view",
                        variant="primary",
                        classes="sidebar-btn",
                    )
                    yield Button(
                        "💾 Simpan Jadwal",
                        id="btn-save",
                        variant="success",
                        classes="sidebar-btn",
                    )
                    yield Button(
                        "🎨 Palet Warna",
                        id="btn-theme",
                        variant="default",
                        classes="sidebar-btn",
                    )
                    yield Button(
                        "🔙 Kembali ke Menu",
                        id="btn-back",
                        variant="error",
                        classes="sidebar-btn",
                    )

        yield Footer()

    def on_mount(self) -> None:
        if (
            hasattr(self, "available_themes")
            and self.theme_name in self.available_themes
        ):
            self.theme = self.theme_name
        table = self.query_one("#class-table", DataTable)
        table.add_columns(
            "Pilih", "Kode", "Mata Kuliah", "SKS", "Kelas", "Waktu", "Tempat", "Dosen"
        )
        self.refresh_table()
        self.update_sidebar()

    def refresh_table(self, filter_query="") -> None:
        table = self.query_one("#class-table", DataTable)
        table.clear()

        query = filter_query.lower().strip()
        for idx, row in enumerate(self.all_classes):
            kelas_name = row["kelas"]
            kode_mk = row["kode_mk"]
            nama_mk = row["nama_mk"]
            dosen = row["dosen"]

            if query:
                match = (
                    query in kelas_name.lower()
                    or query in kode_mk.lower()
                    or query in nama_mk.lower()
                    or query in dosen.lower()
                )
                if not match:
                    continue

            is_checked = kelas_name in self.selected_classes
            checkbox_str = "[✓] SEL" if is_checked else "[  ]"

            table.add_row(
                checkbox_str,
                kode_mk,
                nama_mk,
                str(row.get("sks", 0)),
                kelas_name,
                row["waktu"].replace("\n", " | "),
                row["tempat"].replace("\n", " | "),
                row["dosen"].replace("\n", ", "),
                key=kelas_name,
            )

    def on_input_changed(self, event: Input.Changed) -> None:
        if event.input.id == "search-box":
            self.refresh_table(event.value)

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        kelas_name = str(event.row_key.value)
        if kelas_name in self.selected_classes:
            self.selected_classes.remove(kelas_name)
        else:
            self.selected_classes.add(kelas_name)

        search_val = self.query_one("#search-box", Input).value
        self.refresh_table(search_val)
        self.update_sidebar()

    def update_sidebar(self) -> None:
        # Validate selected classes
        res = validate_schedule_choices(
            self.all_classes, self.selected_classes, self.max_sks
        )
        self.validation_result = res

        # SKS Counter
        sks_counter = self.query_one("#sks-counter", Static)
        total_sks = res["total_sks"]
        max_sks = res["max_sks"]
        if res["is_valid"]:
            sks_counter.update(
                f"[bold green]Total SKS: {total_sks} / {max_sks} SKS[/bold green]"
            )
        else:
            sks_counter.update(
                f"[bold red]Total SKS: {total_sks} / {max_sks} SKS (ERROR)[/bold red]"
            )

        # Selected List Content
        selected_content = self.query_one("#selected-list-content", Static)
        if not self.selected_classes:
            selected_content.update("[dim white]Belum ada kelas dipilih.[/dim white]")
        else:
            lines = []
            class_dict = {c["kelas"]: c for c in self.all_classes}
            for c_name in sorted(self.selected_classes):
                c_info = class_dict.get(c_name, {})
                sks = c_info.get("sks", 0)
                kode = c_info.get("kode_mk", "")
                lines.append(f"• [yellow]{c_name}[/] ({kode} - {sks} SKS)")
            selected_content.update("\n".join(lines))

        # Error Panel
        error_panel = self.query_one("#error-panel", Static)
        if res["is_valid"]:
            error_panel.update("")
        else:
            err_text = "\n\n".join(res["errors"])
            error_panel.update(
                Panel(
                    err_text,
                    title="[bold red]⚠️ PERINGATAN KELAS[/bold red]",
                    border_style="red",
                )
            )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        btn_id = event.button.id
        if btn_id == "btn-view":
            self.action_view_schedule()
        elif btn_id == "btn-save":
            self.action_save_schedule()
        elif btn_id == "btn-theme":
            self.action_change_theme()
        elif btn_id == "btn-back":
            self.action_quit_app()

    def action_change_theme(self) -> None:
        def set_theme_callback(new_theme: str | None) -> None:
            if (
                new_theme
                and hasattr(self, "available_themes")
                and new_theme in self.available_themes
            ):
                self.theme = new_theme
                self.theme_name = new_theme
                config = load_settings()
                config["theme"] = new_theme
                save_settings(config)

        self.push_screen(ThemeSelectionModal(), set_theme_callback)

    def action_view_schedule(self) -> None:
        res = self.validation_result
        if not res.get("final_schedule"):
            self.push_screen(
                SaveNotificationModal(
                    "Pilih minimal satu kelas valid untuk melihat jadwal!"
                )
            )
            return
        if not res.get("is_valid"):
            err_msg = (
                "Tidak dapat menampilkan jadwal karena terdapat error:\n\n"
                + "\n".join(res["errors"])
                + "\n\nSilakan perbaiki pilihan kelas terlebih dahulu."
            )
            self.push_screen(SaveNotificationModal(err_msg))
            return

        self.push_screen(ScheduleGridModal(res["final_schedule"], self.semester_title))

    def action_save_schedule(self) -> None:
        res = self.validation_result
        if not self.selected_classes:
            self.push_screen(
                SaveNotificationModal("Tidak ada kelas yang dipilih untuk disimpan.")
            )
            return

        if not res.get("is_valid"):
            err_msg = (
                "❌ Jadwal tidak dapat disimpan karena masih terdapat error!\n\n"
                + "\n".join(res["errors"])
            )
            self.push_screen(SaveNotificationModal(err_msg))
            return

        # Save to choices.txt
        try:
            os.makedirs(os.path.dirname(self.choices_path) or ".", exist_ok=True)
            with open(self.choices_path, "w", encoding="utf-8") as f:
                for c_name in sorted(self.selected_classes):
                    f.write(f"{c_name}\n")
        except Exception as e:
            self.push_screen(
                SaveNotificationModal(f"Gagal menyimpan ke choices.txt: {e}")
            )
            return

        # Save to saves_dir folder in JSON format
        saves_dir = os.path.abspath(os.path.expanduser(self.saves_dir))
        os.makedirs(saves_dir, exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        json_path = os.path.join(saves_dir, f"schedule_{timestamp}.json")

        class_dict = {c["kelas"]: c for c in self.all_classes}
        saved_data = {
            "timestamp": datetime.datetime.now().isoformat(),
            "semester": self.semester_title,
            "total_sks": res["total_sks"],
            "max_sks": res["max_sks"],
            "choices": sorted(list(self.selected_classes)),
            "details": [
                class_dict[c] for c in sorted(self.selected_classes) if c in class_dict
            ],
        }

        try:
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(saved_data, f, indent=2, ensure_ascii=False)

            msg = (
                f"✅ [bold green]Jadwal Berhasil Disimpan![/bold green]\n\n"
                f"📄 File choices   : [yellow]{self.choices_path}[/yellow]\n"
                f"💾 File JSON      : [yellow]{json_path}[/yellow]\n"
                f"📊 Total SKS      : {res['total_sks']} SKS"
            )
            self.push_screen(SaveNotificationModal(msg))
        except Exception as e:
            self.push_screen(SaveNotificationModal(f"Gagal menyimpan file JSON: {e}"))

    def action_quit_app(self) -> None:
        self.exit()


def launch_interactive_tui(
    html_path,
    choices_path,
    saves_dir="saves",
    theme="catppuccin-macchiato",
    max_sks=24,
    load_choices=False,
):
    app = ScheduleBuilderApp(
        html_path,
        choices_path,
        saves_dir=saves_dir,
        theme=theme,
        max_sks=max_sks,
        load_choices=load_choices,
    )
    app.run()


if __name__ == "__main__":
    launch_interactive_tui("inputs/schedule.html", "inputs/choices.txt")
