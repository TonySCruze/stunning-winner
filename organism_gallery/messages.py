"""Lightweight gallery chat support for the independent species runtime."""

def check_content(text):
    if not isinstance(text,str) or not text.strip() or len(text)>12000:
        raise ValueError("Provide a bounded nonempty message")
    if "<|" in text or "|>" in text:
        raise ValueError("Chat control delimiters are reserved")


def conversation_context(name):
    check_content(name)
    return (f"You are {name}, a digital assistant. Help the user. Ask for missing information when needed."
            " No external tools are available.")
