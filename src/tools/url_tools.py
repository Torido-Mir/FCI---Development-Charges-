from urllib.parse import urlparse, unquote
import tldextract
from rapidfuzz import fuzz


# Returns base url and domain name
def parse_url(url):
    parsed = urlparse(url)
    base_url = parsed.netloc
    return base_url, tldextract.extract(base_url).domain


# Decodes string if it is url encoded
def format_potential_urlcoded(s: str) -> str:
    decoded = unquote(s)
    if decoded == s:
        return s  # not URL-encoded
    return decoded.replace(' ', '-')


# Quick filter on external / invalid hrefs
def is_internal_or_pdf(href, base_url):
    # Invalid hrefs
    if not href or href.strip().lower().startswith(("javascript:", "mailto:", "tel:", "fax:", "sms:", "#")):
        return False

    parsed_base, _ = parse_url(href)
    if not parsed_base:  # Partial url
        return True

    # Fuzzy match bases, or if href is .pdf file
    return (fuzz.ratio(base_url, parsed_base) >= 50) or href.endswith('.pdf')
