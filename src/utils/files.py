import os

def read_file_lines(file_path):
    if os.path.isfile(file_path):
        with open(file_path, "r") as file:
            lines = [line.strip() for line in file if line.strip()]
        return lines
    return []
