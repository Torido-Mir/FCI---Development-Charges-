import pandas as pd
from io import StringIO

from tools.string_tools import *
from tools.file_io_tools import *
from global_var import *

KEYWORDS_DC_TYPE = [
    r"\bresidential\b",
    r"\bnon residential\b",
    r"\bdetached\b",
    r"\bmultiples?\b",
    r"\bapartments?\b",
    r"\bindustrial\b",
    r"\binstitutional\b",
    r"\bcommercial\b",
]
KEYWORDS_SERVICE_TYPE = [
    r"\bfire\b",
    r"\bpolice\b",
    r"\bparks?\b",
    r"\bservices?\b",
    r"\blibrary\b",
    r"\bwaste\b",
    r"\bwater\b",
    r"\btotal\b",
    r"\burban\b",
    r"\brural\b",
]


# Casts numeric cells to numeric types
def try_numeric(x):
    try:
        return pd.to_numeric(x)
    except (ValueError, TypeError):
        return x


# Checks ratio of cells that contain numbers
def get_num_ratio(df: pd.DataFrame) -> float:
    has_digit = df.astype(str).map(lambda x: any(char.isdigit() for char in x))

    total_cells = df.size
    cells_with_digits = has_digit.values.sum()

    return cells_with_digits / total_cells if total_cells > 0 else 0.0


# Checks if table is relavent
def check_table(df):
    # Cleans df
    df = df.map(clean_alnum)
    df.replace("", pd.NA, inplace=True)
    df = df.map(lambda x: try_numeric(x) if pd.notna(x) else x)

    logger.debug(df)

    # Checks numeric ratio and applies key word scan
    numeric_ratio = get_num_ratio(df)
    match_dc_type = any(
        check_keywords(cell, KEYWORDS_DC_TYPE)
        for row in df.astype(str).values
        for cell in row
    )
    match_service_type = any(
        check_keywords(cell, KEYWORDS_SERVICE_TYPE)
        for row in df.astype(str).values
        for cell in row
    )

    logger.debug(
        f"Numeric ratio: {numeric_ratio}, Match dc type: {match_dc_type}, Match service type: {match_service_type}"
    )

    return df, ((numeric_ratio > 0.3) and (match_dc_type or match_service_type))


# Scrapes tables for given page_loc
async def handle_tables(page_loc):
    logger.debug(f"Running handle_tables")
    data_count = 0

    table_loc = page_loc.locator("table")
    table_count = await table_loc.count()
    logger.debug(f"Found {table_count} tables")

    # For every html table element found
    for i in range(table_count):
        table_html = await table_loc.nth(i).evaluate("el => el.outerHTML")
        logger.debug(f"{table_html}")

        try:
            # Converts html table to df
            dfs = pd.read_html(StringIO(table_html), flavor="html5lib")
            if not dfs:
                logger.debug(f"No data found")
                continue

            df, relevant = check_table(dfs[0])
            if relevant:
                logger.debug(f"Type: Relevant")
                data_count += 1

                # Saves table's raw html for reference
                logger.info(f'Saving table {data_count}')
                save_html(
                    table_html, f"{working_mun_data['dir']}/tables/html/table_{data_count}.html"
                )

                # Flattens df columns and save df to excel
                logger.debug(f'Saving to Excel: {df}')
                df.columns = ['_'.join(map(str, col)) if isinstance(
                    col, tuple) else str(col) for col in df.columns]
                df_to_excel(
                    df,
                    f"{working_mun_data['dir']}/tables/table_data.xlsx",
                    f"table_{data_count}",
                )
            else:
                logger.debug(f"Type: Not Relevant")

        except Exception as e:
            if "No tables found" in str(e):
                # Common error due to html table element used for styling purposes and
                # does not contain any data
                logger.debug("Skipped: no valid tables found.")
            else:
                logger.error(f"Error in handle_tables: {e}")
            continue
    return data_count
