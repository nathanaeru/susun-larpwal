import os
import re
import json
import time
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
        [t.strip() for t in tempat_str.split("\n") if t.strip()] if tempat_str else []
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
            waktu_formatted = (
                f"{match.group(2)}.{match.group(3)} - {match.group(4)}.{match.group(5)}"
            )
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


class ScheduleError(Exception):
    """Exception base class raised when schedule compilation fails."""

    def __init__(self, conflicts=None, duplicates=None, sks_exceeded=None):
        self.conflicts = conflicts or []
        self.duplicates = duplicates or []
        self.sks_exceeded = sks_exceeded or []
        msg = self._build_error_message()
        super().__init__(msg)

    def _build_error_message(self):
        lines = [
            "[bold red]❌ GAGAL: Terdeteksi masalah pada pilihan jadwal perkuliahan![/bold red]\n"
        ]
        counter = 1

        if self.duplicates:
            for choice, existing_choice, kode_mk in self.duplicates:
                lines.append(
                    f"[bold yellow]{counter}. DITOLAK (Duplikasi Mata Kuliah):[/bold yellow]\n"
                    f"   • Kelas '[cyan]{choice}[/cyan]' ditolak karena Anda sudah mengambil '[cyan]{existing_choice}[/cyan]' untuk matkul [bold]{kode_mk}[/bold]."
                )
                counter += 1

        if self.sks_exceeded:
            for choice, sks, total_sks, max_sks in self.sks_exceeded:
                lines.append(
                    f"[bold yellow]{counter}. DITOLAK (Melebihi Batas Maksimal {max_sks} SKS):[/bold yellow]\n"
                    f"   • Kelas '[cyan]{choice}[/cyan]' ({sks} SKS) ditolak karena total SKS ({total_sks} + {sks} SKS) melebihi batas maksimal {max_sks} SKS."
                )
                counter += 1

        if self.conflicts:
            for choice, s1, existing_name, s2 in self.conflicts:
                lines.append(
                    f"[bold yellow]{counter}. DITOLAK (Bentrok Jadwal):[/bold yellow]\n"
                    f"   • Bentrok antara '{choice}' dan '{existing_name}':\n"
                    f"     - [cyan]{choice}[/cyan]: {s1['hari']}, {s1['waktu_str']} ({s1['tempat']})\n"
                    f"     - [cyan]{existing_name}[/cyan]: {s2['hari']}, {s2['waktu_str']} ({s2['tempat']})"
                )
                counter += 1

        lines.append(
            "\n[bold red][!] Akses ke show_schedule ditolak karena jadwal tidak dapat diproses.[/bold red]"
        )
        return "\n".join(lines)


class ScheduleConflictError(ScheduleError):
    """Exception raised when there is a schedule conflict."""

    def __init__(self, conflicts):
        super().__init__(conflicts=conflicts)


class DuplicateCourseError(ScheduleError):
    """Exception raised when 2+ classes with the same course code are selected."""

    def __init__(self, duplicates):
        super().__init__(duplicates=duplicates)


class SKSExceededError(ScheduleError):
    """Exception raised when total schedule SKS exceeds maximum limit."""

    def __init__(self, sks_exceeded):
        super().__init__(sks_exceeded=sks_exceeded)


def load_choices_from_file(file_path):
    """
    Membaca daftar pilihan kelas dari file .txt atau file .json.
    """
    if not file_path or not os.path.exists(file_path):
        return []

    if file_path.lower().endswith(".json"):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                if "choices" in data and isinstance(data["choices"], list):
                    return [str(c) for c in data["choices"] if c]
                elif "details" in data and isinstance(data["details"], list):
                    return [
                        str(item["kelas"])
                        for item in data["details"]
                        if isinstance(item, dict) and "kelas" in item
                    ]
            elif isinstance(data, list):
                result = []
                for item in data:
                    if isinstance(item, str):
                        result.append(item)
                    elif isinstance(item, dict) and "kelas" in item:
                        result.append(str(item["kelas"]))
                return result
        except Exception:
            return []
    else:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return [line.strip() for line in f if line.strip()]
        except Exception:
            return []


def build_schedule(html_path, choices_path, max_sks=24):
    """
    Menyusun jadwal perkuliahan berdasarkan kelas pilihan dari file input tanpa bentrok.
    Memastikan total SKS tidak melebihi max_sks (default 24 SKS) dan tidak ada duplikasi kode MK.
    Menaikkan ScheduleError jika terdapat bentrok, duplikasi kode MK, atau SKS melebihi batas.
    """
    all_classes = parse_jadwal(html_path)

    class_dict = {c["kelas"]: c for c in all_classes}

    choices = load_choices_from_file(choices_path)

    selected_course_codes = set()
    selected_courses = {}
    final_schedule = []
    conflicts = []
    duplicates = []
    sks_exceeded = []
    total_sks = 0

    print(f"[*] Memproses {len(choices)} pilihan kelas dari {choices_path}...")
    print("-" * 60)

    for choice in choices:
        if choice not in class_dict:
            print(f"[!] GAGAL: Kelas '{choice}' tidak ditemukan di sistem SLCM.")
            continue

        class_data = class_dict[choice]
        kode_mk = class_data["kode_mk"]
        sks = class_data.get("sks", 0)

        if kode_mk in selected_course_codes:
            existing_choice = selected_courses[kode_mk]
            print(
                f"[-] DITOLAK: '{choice}'. Anda sudah mengambil kelas '{existing_choice}' untuk mata kuliah {kode_mk}."
            )
            duplicates.append((choice, existing_choice, kode_mk))
            continue

        if total_sks + sks > max_sks:
            print(
                f"[-] DITOLAK: '{choice}' ({sks} SKS). Melebihi batas maksimal {max_sks} SKS (Total saat ini: {total_sks} SKS)."
            )
            sks_exceeded.append((choice, sks, total_sks, max_sks))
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
        selected_courses[kode_mk] = choice
        total_sks += sks
        print(
            f"[+] DITERIMA: '{choice}' ({sks} SKS) berhasil ditambahkan ke jadwal. (Total SKS: {total_sks}/{max_sks})"
        )
        time.sleep(0.5)

    print("-" * 60)
    print(f"[*] Total SKS tersusun: {total_sks} / {max_sks} SKS")
    print("-" * 60)

    if conflicts or duplicates or sks_exceeded:
        if duplicates and not conflicts and not sks_exceeded:
            raise DuplicateCourseError(duplicates)
        elif sks_exceeded and not conflicts and not duplicates:
            raise SKSExceededError(sks_exceeded)
        elif conflicts and not duplicates and not sks_exceeded:
            raise ScheduleConflictError(conflicts)
        else:
            raise ScheduleError(
                conflicts=conflicts, duplicates=duplicates, sks_exceeded=sks_exceeded
            )

    return final_schedule


def validate_schedule_choices(all_classes, selected_class_names, max_sks=24):
    """
    Validasi secara interaktif/real-time daftar kelas yang dipilih pengguna.
    Mengembalikan status validasi, total SKS, jadwal final, dan daftar pesan error jika ada.
    """
    class_dict = {c["kelas"]: c for c in all_classes}
    selected_course_codes = {}
    final_schedule = []
    errors = []
    duplicates = []
    conflicts = []
    sks_exceeded = []
    total_sks = 0

    for choice in selected_class_names:
        if choice not in class_dict:
            continue

        class_data = class_dict[choice]
        kode_mk = class_data["kode_mk"]
        sks = class_data.get("sks", 0)

        # 1. Check duplicate course
        if kode_mk in selected_course_codes:
            existing_choice = selected_course_codes[kode_mk]
            duplicates.append((choice, existing_choice, kode_mk))
            errors.append(
                f"[bold red][!] Duplikasi Matkul {kode_mk}[/bold red]\n"
                f"Kelas [cyan]'{choice}'[/cyan] ditolak karena Anda sudah memilih [cyan]'{existing_choice}'[/cyan] untuk mata kuliah ini."
            )
            continue

        # 2. Check SKS limit
        if total_sks + sks > max_sks:
            sks_exceeded.append((choice, sks, total_sks, max_sks))
            errors.append(
                f"[bold red][!] Batas SKS Terlampaui ({max_sks} SKS)[/bold red]\n"
                f"Kelas [cyan]'{choice}'[/cyan] ({sks} SKS) ditolak karena total SKS akan menjadi {total_sks + sks} SKS."
            )
            continue

        # 3. Check time conflicts
        candidate_slots = parse_time_slots(
            class_data["waktu"], class_data.get("tempat", "")
        )

        conflict_found = False
        for existing in final_schedule:
            conflict = is_time_conflict(candidate_slots, existing["slots"])
            if conflict:
                s1, s2 = conflict
                conflicts.append((choice, s1, existing["data"]["kelas"], s2))
                errors.append(
                    f"[bold red][!] Jadwal Bentrok[/bold red]\n"
                    f"[cyan]'{choice}'[/cyan] ({s1['hari']}, {s1['waktu_str']})\n"
                    f"bertentangan dengan [cyan]'{existing['data']['kelas']}'[/cyan] ({s2['hari']}, {s2['waktu_str']})."
                )
                conflict_found = True
                break


        if conflict_found:
            continue

        final_schedule.append({"data": class_data, "slots": candidate_slots})
        selected_course_codes[kode_mk] = choice
        total_sks += sks

    return {
        "is_valid": len(errors) == 0,
        "total_sks": total_sks,
        "max_sks": max_sks,
        "final_schedule": final_schedule,
        "selected_class_names": list(selected_class_names),
        "errors": errors,
        "duplicates": duplicates,
        "conflicts": conflicts,
        "sks_exceeded": sks_exceeded,
    }

