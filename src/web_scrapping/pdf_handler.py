from urllib.parse import urljoin
import aiofiles
import aiohttp

from tools.string_tools import *
from tools.url_tools import *
from tools.file_io_tools import *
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


# Checks relavence by applying Keyword Search on href_text and href_link
def is_relavent_pdf(href_text, href_link):
    href_text = clean_alnum(href_text, " ")
    href_link = clean_alnum(href_link, " ")

    match_rates = check_keywords(href_text, KEYWORDS_RATES) or check_keywords(
        href_link, KEYWORDS_RATES)
    match_dc = check_keywords(href_text, KEYWORDS_DC) or check_keywords(
        href_link, KEYWORDS_DC)

    return match_rates or match_dc


# Determines if a given link is a pdf
# If link is pdf, downloads pdf
async def handle_potential_pdf_link(href_link, href_text=''):
    async with aiohttp.ClientSession() as session:
        async with session.get(href_link, allow_redirects=True) as resp:

            content_type = resp.headers.get("Content-Type", "")
            logger.debug(
                f"href text: {href_text}, content_type: {content_type}")

            # Checks if link is pdf
            if "application/pdf" in content_type.lower() or href_link.endswith('.pdf'):

                # Checks if pdf is relevant
                folder = 'relevant'
                if is_relavent_pdf(href_text, href_link):
                    logger.debug(f"Type: Relevant pdf")
                else:
                    logger.debug(f"Type: Irrelevant pdf")
                    folder = 'other'

                # Finds pdf name
                pdf_name = get_file_name(href_link)
                cd = resp.headers.get("Content-Disposition", "")
                fname_match = re.findall(
                    "filename=\"?([^\";]+)\"?", cd)
                if fname_match:
                    logger.debug(
                        f"Updating file name from {pdf_name} to {fname_match[0]}")
                    pdf_name = fname_match[0]
                pdf_name = format_potential_urlcoded(pdf_name)

                # Get pdf content and hashes it
                # Hashing is for uniqueness identification, NOT IMPLEMENTED
                content = await resp.read()
                hash = hash_pdf_bytes(content)

                # Checks if pdf is already downloaded
                if pdf_name in working_mun_data['pdf']:
                    logger.info(
                        f'Skipping download: PDF {pdf_name} already exists')
                    working_mun_data['pdf'][pdf_name] = hash
                    return True

                # Downloads pdf
                logger.info(
                    f"Downloading pdf: {pdf_name}")
                # error -> change line 83 to 84
                # async with aiofiles.open(f'{working_mun_data['dir']}/pdfs/{folder}/{pdf_name}', mode='wb') as f:
                async with aiofiles.open(f"{working_mun_data['dir']}/pdfs/{folder}/{pdf_name}", mode='wb') as f:
                    await f.write(content)

                return True
            else:
                logger.debug(f"Type: Not pdf")
                return False


# Does pdf scraping on the given page_loc
async def handle_pdfs(page_loc, url):
    logger.debug(f"Runnin handle_pdfs")
    base_url, _ = parse_url(url)

    # Only scrapes visible html in Fast Mode
    if FAST_MODE:
        href_loc = page_loc.locator("a[href]:visible")
    else:
        href_loc = page_loc.locator("a[href]")

    non_pdfs = []
    data_count = 0

    href_count = await href_loc.count()
    logger.debug(f"Found {href_count} hrefs:")

    # For every href found
    for i in range(href_count):
        # Get full href link
        href_link = urljoin(
            f"https://{base_url}/", await href_loc.nth(i).get_attribute("href")
        )
        logger.debug(f"{href_link}")

        # Quick filter on external urls
        if not is_internal_or_pdf(href_link, base_url):
            logger.debug(f"Type: Not internal url")
            continue

        try:
            is_pdf = await handle_potential_pdf_link(
                href_link,
                href_text=await href_loc.nth(i).inner_text(),
            )
            if is_pdf:
                data_count += 1
            else:
                non_pdfs.append(href_link)
        except Exception as e:
            logger.error(
                f"Error running handle_potential_pdf_link on {href_link}: {e}")
            continue

    return data_count, non_pdfs
