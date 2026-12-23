"""Command-line password generator."""
import secrets
import string

# complexity level -> character groups used
LEVELS = {
    "1": ("Easy (letters)", [string.ascii_lowercase, string.ascii_uppercase]),
    "2": ("Medium (letters + digits)",
          [string.ascii_lowercase, string.ascii_uppercase, string.digits]),
    "3": ("Strong (letters + digits + symbols)",
          [string.ascii_lowercase, string.ascii_uppercase, string.digits, string.punctuation]),
}


def generate_password(length, groups):
    pool = "".join(groups)
    # one character from each group, then fill the rest
    chars = [secrets.choice(group) for group in groups]
    chars += [secrets.choice(pool) for _ in range(length - len(groups))]
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def ask_length():
    while True:
        try:
            length = int(input("Password length (8-128): "))
            if 8 <= length <= 128:
                return length
        except ValueError:
            pass
        print("Enter a whole number from 8 to 128.")


def ask_level():
    for key, (name, _) in LEVELS.items():
        print(f"  {key}. {name}")
    while True:
        choice = input("Choose complexity (1-3): ").strip()
        if choice in LEVELS:
            return LEVELS[choice][1]
        print("Invalid choice.")


def main():
    print("=== Password Generator ===")
    while True:
        password = generate_password(ask_length(), ask_level())
        print(f"Generated password: {password}")
        if input("Generate another? (y/n): ").strip().lower() != "y":
            break


if __name__ == "__main__":
    main()