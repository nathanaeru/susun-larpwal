from parser import *
from presenter import *

if __name__ == "__main__":
    file_html = "inputs/schedule.html"
    parsed_data = parse_jadwal(file_html)
    display_table(parsed_data)
