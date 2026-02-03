"""Minecraft color code conversion utilities."""

def minecraft_to_ansi(text):
    """Convert Minecraft color codes to ANSI terminal colors."""
    color_map = {
        '0': '\033[30m',
        '1': '\033[34m',
        '2': '\033[32m',
        '3': '\033[36m',
        '4': '\033[31m',
        '5': '\033[35m',
        '6': '\033[33m',
        '7': '\033[37m',
        '8': '\033[90m',
        '9': '\033[94m',
        'a': '\033[92m',
        'b': '\033[96m',
        'c': '\033[91m',
        'd': '\033[95m',
        'e': '\033[93m',
        'f': '\033[97m',
        'l': '\033[1m',
        'o': '\033[3m',
        'n': '\033[4m',
        'm': '\033[9m',
        'k': '\033[5m',
        'r': '\033[0m',
    }
    
    result = []
    i = 0
    while i < len(text):
        if text[i] == '§' and i + 1 < len(text):
            code = text[i + 1].lower()
            if code in color_map:
                result.append(color_map[code])
            i += 2
            
        else:
            result.append(text[i])
            i += 1
    
    result.append('\033[0m')
    return ''.join(result)


def color_text(text, color_code):
    """Wrap text in an ANSI color code."""
    return f"\033[{color_code}m{text}\033[0m"
