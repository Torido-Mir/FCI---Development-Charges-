import re


# Remove all non alpha numeric characters
# Except for '.' due to number / currency cleaning
def clean_alnum(s, replace=""):
    s = str(s)
    s = s.replace('\n', ' ').replace('\t', ' ').replace('\xa0', ' ')

    pattern = r"[^a-zA-Z0-9\s\.]"

    s = re.sub(pattern, replace, s)
    s = re.sub(r"\s+", " ", s).strip().lower()

    return s


# Checks if given list ofo regex patterns are in string
def check_keywords(s, patterns):
    if not isinstance(s, str):
        return False
    for pattern in patterns:
        if re.search(pattern, s, re.IGNORECASE):
            return True
    return False
