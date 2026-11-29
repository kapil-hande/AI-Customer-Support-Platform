def is_blank(value):
    return value is None or (isinstance(value, str) and not value.strip())
