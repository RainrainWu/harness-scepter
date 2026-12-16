"""Pure helpers for plain text."""


def line_of(text: str, needle: str) -> int:
    """The line the needle first appears on, or 1 when it does not."""
    index = text.find(needle)
    return text.count("\n", 0, index) + 1 if index >= 0 else 1
