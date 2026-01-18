import os
import io
import json
import shutil
from itertools import chain
import pandas as pd
from pathlib import Path
import hashlib
import pikepdf
from collections import defaultdict


def dict_to_json(data: dict, filepath: str, indent: int = 2):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)


def json_to_dict(filepath: str) -> dict:
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def list_to_txt(items: list, filepath: str):
    with open(filepath, 'w', encoding='utf-8') as f:
        for item in items:
            f.write(f"{item}\n")


def txt_to_list(filepath: str) -> list:
    with open(filepath, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]


def df_to_excel(df: pd.DataFrame, filepath: str, sheet_name: str = "Sheet1", index: bool = False):
    if os.path.exists(filepath):
        with pd.ExcelWriter(filepath, engine="openpyxl", mode='a', if_sheet_exists='replace') as writer:
            df.to_excel(writer, sheet_name=sheet_name, index=index)
    else:
        with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name=sheet_name, index=index)


def excel_to_df(filepath: str, sheet_name: str = 0) -> pd.DataFrame:
    return pd.read_excel(filepath, sheet_name=sheet_name, engine='openpyxl')


def make_dir(path: str):
    os.makedirs(path, exist_ok=True)


def get_file_name(path):
    return os.path.basename(path)


def save_html(html: str, filename: str):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html)


def get_file_name(path: str):
    return os.path.basename(path)


# def get_dc_links_original():
#     df = excel_to_df(
#         "C:\Users\ADMIN\Desktop\FCI\data\Development Charges - Simplified.xlsx", "Development Charges Links")
#     links = set(df['Raw URL'].dropna().tolist())
#     return links


# def get_dc_links_json():
#     return json_to_dict('C:\Users\ADMIN\Desktop\FCI\data\dc_links.json')


def get_dc_links_original():
    # os.path.join handles the difference between Windows (\) and Linux (/)
    # It will look in /app/data/Development Charges - Simplified.xlsx
    path = os.path.join("data", "Development Charges - Simplified.xlsx")
    df = excel_to_df(path, "Development Charges Links")
    links = set(df['Raw URL'].dropna().tolist())
    return links

def get_dc_links_json():
    # It will look in /app/data/dc_links.json
    path = os.path.join("data", "dc_links.json")
    return json_to_dict(path)


def get_dc_links_set():
    return set(chain.from_iterable(get_dc_links_json().values()))


def reverse_dict(d):
    reversed_dict = defaultdict(list)
    for key, values in d.items():
        for val in values:
            assert val not in reversed_dict
            reversed_dict[val] = key
    return dict(reversed_dict)


def delete_empty_folders(root: str) -> bool:
    contains_file = False

    for entry in os.scandir(root):
        if entry.is_file():
            contains_file = True
        elif entry.is_dir():
            sub_contains_file = delete_empty_folders(entry.path)
            if not sub_contains_file:
                shutil.rmtree(entry.path)
            else:
                contains_file = True

    return contains_file


def get_all_pdfs(folder: str):
    pdf_folder = Path(folder)
    return pdf_folder.rglob("*.pdf")


def hash_pdf_bytes(bytes):
    with pikepdf.open(io.BytesIO(bytes)) as pdf:
        if "/Metadata" in pdf.Root:
            del pdf.Root.Metadata
        del pdf.trailer.Info
        del pdf.docinfo
        output_stream = io.BytesIO()
        pdf.save(output_stream)
        hash = hashlib.sha256(output_stream.getvalue()).hexdigest()
        return hash


def hash_pdf_file(file):
    with open(file, "rb") as f:
        file_bytes = f.read()
        return hash_pdf_bytes(file_bytes)
