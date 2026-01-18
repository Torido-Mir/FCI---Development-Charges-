
from tools.string_tools import *
from global_var import *

KEYWORDS_DC = [r"\bdevelopment charges?\b", r"\bdc\b"]
KEYWORDS_RATES = [
    r"\brates?\b",
    r"\bbrochures?\b",
    r"\bpamphlets?\b",
    r"\binformation\b",
    r"\beffective\b",
    r"\bguide\b",
]


# def keyword_search_pdf(file_path):
#     doc = fitz.open(file_path)
#     has_keywords = False
#     is_scannable = True

#     for page_num, page in enumerate(doc):
#         text = page.get_text().strip()

#         if not text:
#             is_scannable = False

#         if check_keywords(text, KEYWORDS_DC):
#             has_keywords = True
#             logger.debug(f'DC keyword found in page {page_num + 1}')
#     doc.close()
#     return is_scannable, has_keywords
