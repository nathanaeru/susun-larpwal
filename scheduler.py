import re
import os
from parser import parse_jadwal


def parse_time_slots(waktu_str, tempat_str=""):
    """
    Mengekstrak string waktu dan tempat menjadi dictionary yang memuat hari, start_menit, end_menit, raw, waktu_str, dan tempat.
    Contoh input: "Selasa, 10.00-11.40\nRabu, 13.00-13.50"
    """
    slots = []
    if not waktu_str or waktu_str == "-" or "belum memiliki" in waktu_str.lower():
        return slots

    waktu_lines = [line.strip() for line in waktu_str.split("\n") if line.strip()]
    tempat_lines = (
        [t.strip() for t in tempat_str.split("\n") if t.strip()]
        if tempat_str
        else []
    )

    for idx, line in enumerate(waktu_lines):
        match = re.search(
            r"([A-Za-z]+),\s*(\d{2})\.(\d{2})\s*-\s*(\d{2})\.(\d{2})", line
        )
        if match:
            hari = match.group(1).capitalize()
            start_mins = int(match.group(2)) * 60 + int(match.group(3))
            end_mins = int(match.group(4)) * 60 + int(match.group(5))

            ruangan = tempat_lines[idx] if idx < len(tempat_lines) else "-"
            waktu_formatted = f"{match.group(2)}.{match.group(3)} - {match.group(4)}.{match.group(5)}"
            raw_full = f"{line} ({ruangan})" if ruangan and ruangan != "-" else line

            slots.append(
                {
                    "hari": hari,
                    "start": start_mins,
                    "end": end_mins,
                    "raw": raw_full,
                    "waktu_str": waktu_formatted,
                    "tempat": ruangan,
                }
            )
    return slots


def is_time_conflict(slots1, slots2):
    """
    Mengecek apakah ada irisan waktu antara dua jadwal.
    Irisan terjadi jika Hari sama, dan Start A < End B SERTA Start B < End A.
    """
    for s1 in slots1:
        for s2 in slots2:
            if s1["hari"] == s2["hari"]:
                if s1["start"] < s2["end"] and s2["start"] < s1["end"]:
                    return s1, s2
    return None


class ScheduleConflictError(Exception):
    """Exception raised when there is a schedule conflict."""

    def __init__(self, conflicts):
        self.conflicts = conflicts
        msg = self._build_error_message(conflicts)
        super().__init__(msg)

    def _build_error_message(self, conflicts):
        lines = [
            "[bold red]❌ GAGAL: Terdeteksi bentrok pada jadwal perkuliahan![/bold red]\n"
        ]
        for idx, (choice, s1, existing_name, s2) in enumerate(conflicts, 1):
            lines.append(
                f"[bold yellow]{idx}. Bentrok antara '{choice}' dan '{existing_name}':[/bold yellow]\n"
                f"   • [cyan]{choice}[/cyan]: {s1['hari']}, {s1['waktu_str']} ({s1['tempat']})\n"
                f"   • [cyan]{existing_name}[/cyan]: {s2['hari']}, {s2['waktu_str']} ({s2['tempat']})"
            )
        lines.append(
            "\n[bold red][!] Akses ke show_schedule ditolak karena terdapat jadwal yang bentrok.[/bold red]"
        )
        return "\n".join(lines)


def build_schedule(html_path, choices_path):
    """
    Menyusun jadwal perkuliahan berdasarkan kelas pilihan dari file input tanpa bentrok.
    Menaikkan ScheduleConflictError jika ada kelas yang bentrok.
    """
    all_classes = parse_jadwal(html_path)

    class_dict = {c["kelas"]: c for c in all_classes}

    with open(choices_path, "r", encoding="utf-8") as f:
        choices = [line.strip() for line in f if line.strip()]

    selected_course_codes = set()
    final_schedule = []
    conflicts = []

    print(f"[*] Memproses {len(choices)} pilihan kelas dari {choices_path}...")
    print("-" * 60)

    for choice in choices:
        if choice not in class_dict:
            print(f"[!] GAGAL: Kelas '{choice}' tidak ditemukan di sistem SLCM.")
            continue

        class_data = class_dict[choice]
        kode_mk = class_data["kode_mk"]

        if kode_mk in selected_course_codes:
            print(
                f"[-] DITOLAK: '{choice}'. Anda sudah mengambil kelas untuk mata kuliah {kode_mk}."
            )
            continue

        candidate_slots = parse_time_slots(
            class_data["waktu"], class_data.get("tempat", "")
        )

        conflict_found = False
        for existing in final_schedule:
            conflict = is_time_conflict(candidate_slots, existing["slots"])
            if conflict:
                s1, s2 = conflict
                print(
                    f"[-] BENTROK: '{choice}' ({s1['raw']}) bertabrakan dengan '{existing['data']['kelas']}' ({s2['raw']})."
                )
                conflicts.append((choice, s1, existing["data"]["kelas"], s2))
                conflict_found = True
                break

        if conflict_found:
            continue

        final_schedule.append({"data": class_data, "slots": candidate_slots})
        selected_course_codes.add(kode_mk)
        print(f"[+] DITERIMA: '{choice}' berhasil ditambahkan ke jadwal.")

    print("-" * 60)

    if conflicts:
        raise ScheduleConflictError(conflicts)

    return final_schedule

