import os
import sys
from parser import *
from presenter import *
from scheduler import *

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    file_html = "inputs/schedule.html"
    choices_path = "inputs/choices.txt"
    if os.path.exists(file_html) and os.path.exists(choices_path):
        semester = parse_semester(file_html)
        data = parse_jadwal(file_html)
        display_table(data, title=semester)
        schedule = build_schedule(file_html, choices_path)
        show_schedule(schedule)
    else:
        print("[!] File HTML SLCM atau inputs/choices.txt tidak ditemukan.")
