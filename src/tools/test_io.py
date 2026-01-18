from src.tools.file_io_tools import get_dc_links_json, get_dc_links_original
import os

try:
    # Test 1: Can we find the JSON list?
    links = get_dc_links_json()
    print(f"✅ Success: Found {len(links)} municipalities in JSON.")

    # Test 2: Can we read the 'Simplified' Excel file?
    raw_links = get_dc_links_original()
    print(f"✅ Success: Extracted {len(raw_links)} raw URLs from Excel.")
    
except Exception as e:
    print(f"❌ IO Test Failed: {e}")