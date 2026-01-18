# from global_var import *
# from web_scrapping.link_search import *

# from prepocessing.pdf_classification import *


# for pdf in get_all_pdfs('/home/tangj/dc_scraping/data/07-07-1/municipalities'):
#   try:
#     if not keyword_search_pdf(pdf):
#       print(pdf)
#   except Exception as e:
#       logger.warning(f"Skipping {pdf} due to error: {e}")





# 1. Standardize imports to look inside the 'src' folder
# This assumes global_var.py is in the root or properly reachable
# from global_var import * 
# from src.web_scrapping.link_search import * # Updated to point to src
# from src.preprocessing.pdf_classification import * # Updated to point to src

# # 2. THE CRITICAL FIX
# # Old: get_all_pdfs('/home/tangj/dc_scraping/data/07-07-1/municipalities')
# # New: Use the variable MUN_DIR which we defined as '/app/data/test/municipalities'
# for pdf in get_all_pdfs(MUN_DIR):
#     try:
#         # This checks if the PDF is relevant (has Development Charge keywords)
#         if not keyword_search_pdf(pdf):
#             print(f"Irrelevant PDF found: {pdf}")
            
#     except Exception as e:
#         logger.warning(f"Skipping {pdf} due to error: {e}")








import asyncio
import os
import sys

# Debug Print 1: prove the file is running
print("--------------------------------------------------")
print("DEBUG: webscraping.py has started successfully!")
print("--------------------------------------------------")

try:
    # Attempt Imports
    from src.web_scrapping.link_search import scrape_all
    from src.tools.file_io_tools import get_dc_links_json
    print("DEBUG: Imports successful.")
except Exception as e:
    print(f"CRITICAL ERROR during imports: {e}")
    sys.exit(1)

async def main():
    print("DEBUG: Main Async Loop Started.")
    
    # Check 1: Can we see the link file?
    # This manually checks the path your file_io_tools.py uses
    expected_path = "/app/data/dc_links.json"
    if os.path.exists(expected_path):
        print(f"DEBUG: SUCCESS - Found dc_links.json at {expected_path}")
    else:
        print(f"DEBUG: FAILURE - Could not find file at {expected_path}")
        print(f"DEBUG: Current contents of /app/data: {os.listdir('/app/data')}")
    
    # Check 2: Test reading the file
    try:
        links = get_dc_links_json()
        print(f"DEBUG: Loaded links. Found {len(links)} municipalities.")
        print(f"DEBUG: Link data preview: {str(links)[:100]}") # Print first 100 chars
    except Exception as e:
        print(f"DEBUG: Error reading JSON: {e}")

    # Check 3: Start the actual Scraper
    print("DEBUG: Calling scrape_all()...")
    try:
        await scrape_all()
        print("DEBUG: scrape_all() finished execution.")
    except Exception as e:
        print(f"CRITICAL ERROR inside scrape_all: {e}")

if __name__ == "__main__":
    asyncio.run(main())
    print("DEBUG: Script finished.")
        
        
