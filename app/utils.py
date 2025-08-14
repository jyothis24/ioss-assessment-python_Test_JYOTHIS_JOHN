import random
import string
import re
from urllib.parse import urlparse

ALLOWED_CHARS = string.ascii_letters + string.digits + "_-"
CODE_REGEX = re.compile(r"^[A-Za-z0-9_-]{3,20}$")

def is_valid_custom_code(code: str) -> bool:
    return CODE_REGEX.fullmatch(code or "") is not None

def generate_code(length: int = 6) -> str:
    return "".join(random.choices(ALLOWED_CHARS, k=length))

def is_probably_url(url: str) -> bool:
    try:
        p = urlparse(url)
        return bool(p.scheme in ("http", "https") and p.netloc)
    except:
        return False
