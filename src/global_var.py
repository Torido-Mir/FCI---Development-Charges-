# from tools.logger import setup_logger
# from tools.file_io_tools import make_dir, get_dc_links_json, reverse_dict

# # ---------------------------------------------------------------------
# # -------------Modify as Needed----------------------------------------
# VERSION = 'test'
# FAST_MODE = True
# # ---------------------------------------------------------------------
# # ---------------------------------------------------------------------


# # ------------Do Not Touch Below This Line-----------------------------
# DATA_DIR = f'/home/tangj/dc_scraping/data/{VERSION}'
# MUN_DIR = f'{DATA_DIR}/municipalities'

# make_dir(f'{DATA_DIR}/logs')
# logger = setup_logger(debug_log=f'{DATA_DIR}/logs/debug.log',
#                       warn_log=f"{DATA_DIR}/logs/warnings.log")

# dc_links_dict = get_dc_links_json()
# dc_reverse_dict = reverse_dict(dc_links_dict)

# no_data_found = {}
# time_out = {}

# working_mun_data = {}


import os  # <--- 1. Add this import
from src.tools.logger import setup_logger
from src.tools.file_io_tools import make_dir, get_dc_links_json, reverse_dict

# ---------------------------------------------------------------------
# -------------Modify as Needed----------------------------------------
# 2. Update these to read from Docker environment variables
VERSION = os.getenv('VERSION', 'test')
FAST_MODE = os.getenv('FAST_MODE', 'True').lower() == 'true'
# ---------------------------------------------------------------------
# ---------------------------------------------------------------------


# ------------Do Not Touch Below This Line-----------------------------
# 3. CRITICAL FIX: Change the path to the Docker internal path
DATA_DIR = f'/app/data/{VERSION}'  
MUN_DIR = f'{DATA_DIR}/municipalities'

# Everything below here stays exactly the same
make_dir(f'{DATA_DIR}/logs')
logger = setup_logger(debug_log=f'{DATA_DIR}/logs/debug.log',
                      warn_log=f"{DATA_DIR}/logs/warnings.log")

dc_links_dict = get_dc_links_json()
dc_reverse_dict = reverse_dict(dc_links_dict)

no_data_found = {}
time_out = {}

working_mun_data = {}