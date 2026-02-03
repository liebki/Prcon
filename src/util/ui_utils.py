"""User interface utilities."""

import os

from util.minecraft_colors import color_text

try:
    from pick import pick
except Exception:
    pick = None


def clear_console():
    """Clear the console."""
    os.system("cls" if os.name == "nt" else "clear")


def choose_from_list(options, title):
    """Choose an item from a list using pick or fallback prompt."""
    if not options:
        return None
    
    if pick:
        selected, _ = pick(options, title)
        return selected
    
    print(title)
    for i, option in enumerate(options, 1):
        print(f"  {i}. {option}")
    while True:
        value = input("Select number: ").strip()
        if not value.isdigit():
            print("Invalid selection")
            continue

        index = int(value)
        if index < 1 or index > len(options):
            print("Out of range")
            continue

        return options[index - 1]


def show_pre_app_screen():
    """Show initial information before app starts."""
    clear_console()
    print(color_text("Minecraft RCON Client", "92"))
    print()
    print(color_text("Important", "93"))
    print("Model usage can be free or paid depending on the provider")
    print("Prompts and outputs may be stored or used for training")
    print("Avoid personal or sensitive information")
    print("The author is not involved")
    print("The author is not responsible for any use")
    print()
    input("Press Enter to continue")
