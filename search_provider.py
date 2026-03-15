from urllib.parse import quote_plus


def build_search_url(query: str) -> str:
    encoded = quote_plus(query)
    return f"https://www.google.com/search?q={encoded}"


def build_lucky_url(query: str) -> str:
    encoded = quote_plus(query)
    return f"https://www.google.com/search?q={encoded}&btnI=I"