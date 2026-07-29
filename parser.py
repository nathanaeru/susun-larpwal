import re
from bs4 import BeautifulSoup


def parse_jadwal(html_path):
    """
    Meparse file HTML SLCM untuk mengekstrak data jadwal mata kuliah.
    """
    with open(html_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    table_data = []
    current_kode_mk = ""
    current_nama_mk = ""
    current_sks = 0

    tbody = soup.find("tbody")
    if not tbody:
        return table_data

    for tr in tbody.find_all("tr"):
        classes = tr.get("class", [])

        if "group-header-row" in classes:
            strong_tag = tr.find("strong")
            if strong_tag:
                current_kode_mk = strong_tag.text.strip()
                text_node = strong_tag.next_sibling
                if text_node:
                    current_nama_mk = text_node.strip().lstrip("-").strip()

            sks_match = re.search(r"\((\d+)\s*SKS", tr.text)
            if sks_match:
                current_sks = int(sks_match.group(1))
            else:
                current_sks = 0

        elif "class-row" in classes:
            tds = tr.find_all("td")
            if not tds:
                continue

            nama_kelas_tag = tds[1].find("a")
            nama_kelas = (
                nama_kelas_tag.text.strip() if nama_kelas_tag else tds[1].text.strip()
            )

            bahasa, waktu, tempat, dosen = "-", "-", "-", "-"

            if len(tds) == 3 and tds[2].get("colspan") == "4":
                tempat = tds[2].text.strip()
            elif len(tds) == 5 and tds[3].get("colspan") == "2":
                bahasa = tds[2].text.strip()
                tempat = tds[3].text.strip()
                dosen = "\n".join([li.text.strip() for li in tds[4].find_all("li")])
            elif len(tds) >= 6:
                bahasa = tds[2].text.strip()
                jadwals = [li.text.strip() for li in tds[4].find_all("li")]
                waktu_list, tempat_list = [], []

                for j in jadwals:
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
                    "sks": current_sks,
                    "kelas": nama_kelas,
                    "bahasa": bahasa,
                    "waktu": waktu,
                    "tempat": tempat,
                    "dosen": dosen,
                }
            )

    return table_data


def parse_semester(html_path):
    """
    Meparse file HTML SLCM untuk mengambil informasi nama semester/term.
    """
    with open(html_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    selection = soup.find("div", class_="v-select__selection")
    if selection:
        return selection.text.strip()
    return "2026/2027 - Term 1"
