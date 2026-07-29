import re
from bs4 import BeautifulSoup


def parse_jadwal(html_path):
    with open(html_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    table_data = []
    current_kode_mk = ""
    current_nama_mk = ""

    # Lokalisasi target parsing pada elemen tbody
    tbody = soup.find("tbody")
    if not tbody:
        return table_data

    for tr in tbody.find_all("tr"):
        classes = tr.get("class", [])

        # Parsing Header Mata Kuliah
        if "group-header-row" in classes:
            strong_tag = tr.find("strong")
            if strong_tag:
                current_kode_mk = strong_tag.text.strip()
                # Teks nama MK berada tepat setelah elemen <strong>
                text_node = strong_tag.next_sibling
                if text_node:
                    current_nama_mk = text_node.strip().lstrip("-").strip()

        # Parsing Detail Kelas Anak
        elif "class-row" in classes:
            tds = tr.find_all("td")
            if not tds:
                continue

            # Kolom Kelas (Hapus elemen nomor urut di index 0)
            nama_kelas_tag = tds[1].find("a")
            nama_kelas = (
                nama_kelas_tag.text.strip() if nama_kelas_tag else tds[1].text.strip()
            )

            bahasa, waktu, tempat, dosen = "-", "-", "-", "-"

            # Cek Edge Case / Anomali Kolom
            if len(tds) == 3 and tds[2].get("colspan") == "4":
                # Anomali: Mata Kuliah Spesial (Tugas Akhir, dsb)
                tempat = tds[2].text.strip()
            elif len(tds) == 5 and tds[3].get("colspan") == "2":
                # Anomali: Kelas Dihapus/Batal atau Belum Ada Jadwal
                bahasa = tds[2].text.strip()
                tempat = tds[3].text.strip()
                dosen = "\n".join([li.text.strip() for li in tds[4].find_all("li")])
            elif len(tds) >= 6:
                # Alur Normal
                bahasa = tds[2].text.strip()
                jadwals = [li.text.strip() for li in tds[4].find_all("li")]
                waktu_list, tempat_list = [], []

                for j in jadwals:
                    # Regex memisahkan format: "Hari, 00.00-00.00 (Nama Tempat)"
                    # Termasuk mengakomodasi nama tempat dengan kurung seperti "(Ged Baru)"
                    match = re.match(r"(.*?)\s*\((.*)\)$", j)
                    if match:
                        waktu_list.append(match.group(1).strip())
                        tempat_list.append(match.group(2).strip())
                    else:
                        waktu_list.append(j)
                        tempat_list.append("-")

                waktu = "\n".join(waktu_list)
                tempat = "\n".join(tempat_list)
                dosen = "\n".join([li.text.strip() for li in tds[5].find_all("li")])

            table_data.append(
                {
                    "kode_mk": current_kode_mk,
                    "nama_mk": current_nama_mk,
                    "kelas": nama_kelas,
                    "bahasa": bahasa,
                    "waktu": waktu,
                    "tempat": tempat,
                    "dosen": dosen,
                }
            )

    return table_data


def parse_semester(html_path):
    with open(html_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    selection = soup.find("div", class_="v-select__selection")
    if selection:
        return selection.text.strip()
    return "2026/2027 - Term 1"
