
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
import time

from tools.file_io_tools import *
from web_scrapping.pdf_handler import *
from web_scrapping.table_handler import *
from global_var import *


# Changes Global variables
def change_working_data(MUN_NAME):
    logger.debug(f'Change working data to {MUN_NAME}')

    assert MUN_NAME in dc_links_dict

    DIR = f'{MUN_DIR}/{MUN_NAME}'

    # Create Directories
    make_dir(f'{DIR}/pdfs/relevant')
    make_dir(f'{DIR}/pdfs/other')
    make_dir(f'{DIR}/tables/html')

    existing_pdfs = {}
    for pdf in get_all_pdfs(f'{DIR}/pdfs/'):
        existing_pdfs[get_file_name(pdf)] = hash_pdf_file(pdf)

    global working_mun_data
    working_mun_data['name'] = MUN_NAME
    working_mun_data['dir'] = DIR
    working_mun_data['pdf'] = existing_pdfs
    logger.debug(working_mun_data)


# Scrapes a single url
# Assumes working directory has already be changed, private and should not be called on it's own
async def _scrape_page(url):
    logger.debug('-' * 30)
    logger.info(f"Scrapping: {url}")

    # Checks if inputed URL is pdf
    if await handle_potential_pdf_link(url):
        logger.debug(f"Page is pdf")
        return 1, []

    # If URL is not pdf, scrape using playwright
    async with async_playwright() as p:

        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(url)

        # Handles potentail redirects
        try:
            await page.wait_for_url(lambda current_url: current_url != url, timeout=5000)
        except PlaywrightTimeoutError:
            pass

        await page.wait_for_load_state("networkidle")

        # Remove likely irrelevent HTML elements when in fast mode
        if FAST_MODE:
            await page.evaluate("""
                ['nav', 'header', 'footer', 'script', 'style', 'aside', 'iframe', 'noscript'].forEach(tag => {
                  document.querySelectorAll(tag).forEach(el => el.remove());
                });
              """)

        data_count = 0

        # Locate page content
        page_loc = page.locator("body")
        await page_loc.wait_for(state="attached")

        # PDF Scraping
        count, non_pdf_links = await handle_pdfs(page_loc, url)
        logger.debug(f'Found {count} data from handle_pdfs')
        data_count += count

        # Table Scraping
        count = await handle_tables(page_loc)
        logger.debug(f'Found {count} data from handle_tables')
        data_count += count

        await browser.close()

        # Logs non-pdf links for nested scraping, NOT IMPLEMENTED
        non_pdf_links = set(non_pdf_links)
        logger.debug(f"Non pdfs found: {non_pdf_links}")

        logger.debug(f"Data found: {data_count}")
        return data_count, non_pdf_links


# scrapes all links associated to given MUN_NAME in dc_links.json
async def scrape_mun_pages(MUN_NAME: str):
    global no_data_found
    logger.debug(f'Running scrape_mun_pages on {MUN_NAME}')

    # Changes global data to the given municipality
    try:
        change_working_data(MUN_NAME)
    except Exception as e:
        logger.error(f'Unable to change working data to {MUN_NAME}: {e}')
        return []

    timeout = []
    # Scrapes all urls associated with the municipality
    for url in dc_links_dict[MUN_NAME]:
        try:
            data_count, _ = await _scrape_page(url)

            # If no data is found, mark url as missing
            if (data_count == 0):
                logger.info(f'No data found for {url}')
                if MUN_NAME in no_data_found:
                    no_data_found[MUN_NAME].append(url)
                else:
                    no_data_found[MUN_NAME] = [url]
        except Exception as e:
            # If exception occured, mark url as timeout
            logger.error(f"Error while processing {url}: {e}")
            timeout.append(url)

    return timeout


# Scrapes a list / set of urls
async def scrape_pages(urls):
    global no_data_found
    logger.debug(f'Running scrape_pages')

    timeout = []
    for url in urls:
        # Changes global data to the municipalitym of the given url
        try:
            MUN_NAME = dc_reverse_dict[url]
            change_working_data(MUN_NAME)
        except Exception as e:
            logger.error(f'Unable to change working data to {MUN_NAME}: {e}')
            continue

        try:
            data_count, _ = await _scrape_page(url)

            # If not data is found, mark link as missing
            if (data_count == 0):
                logger.info(f'No data found for {url}')
                if MUN_NAME in no_data_found:
                    no_data_found[MUN_NAME].append(url)
                else:
                    no_data_found[MUN_NAME] = [url]
        except Exception as e:
            # If exception occured, mark link as timeout
            logger.error(f"Error while processing {url}: {e}")
            timeout.append(url)

        # Sleeps, can be deleted
        if FAST_MODE:
            time.sleep(5)
        else:
            time.sleep(30)

    logger.debug(f'Time out links: {timeout}')
    logger.debug(f'Missing: {no_data_found}')
    return timeout


# Scrapes all links from dc_links.json file
async def scrape_all():
    global no_data_found
    logger.debug(f'Running scrape_all')

    timeout = []

    logger.info('Scraping all links from data base')
    for mun_name in dc_links_dict:
        timeout = timeout + await scrape_mun_pages(mun_name)
    logger.debug(f'Time out links: {timeout}')
    logger.debug(f'Missing: {no_data_found}')

    len_timeout = 0
    count = 0

    # Retry timeout links until set of timeout links is no loger decreasing
    while (len(timeout) > 0) and (len_timeout is not len(timeout)):
        count += 1
        len_timeout = len(timeout)

        logger.info(f'Scraping all timed out links, iteration {count}')
        timeout = await scrape_pages(timeout)

    # Marks all left over time out links as missing
    logger.info('Exporting missing links')
    for url in time_out:
        mun_name = dc_reverse_dict[url]
        if mun_name in no_data_found:
            no_data_found[mun_name].append(url)
        else:
            no_data_found[mun_name] = [url]
    dict_to_json(no_data_found, f'{DATA_DIR}/missing.json')

    logger.info('Cleaning empty directories')
    _ = delete_empty_folders(DATA_DIR)
