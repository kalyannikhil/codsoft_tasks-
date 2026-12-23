"""Simple command-line calculator."""
import operator

OPERATIONS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
}


def ask_number(prompt):
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Please enter a valid number.")


def ask_operation():
    while True:
        choice = input("Choose an operation (+, -, *, /): ").strip()
        if choice in OPERATIONS:
            return choice
        print("Invalid choice.")


def main():
    print("=== Calculator ===")
    while True:
        first = ask_number("First number: ")
        second = ask_number("Second number: ")
        op = ask_operation()

        if op == "/" and second == 0:
            print("Cannot divide by zero.")
        else:
            result = OPERATIONS[op](first, second)
            print(f"{first:g} {op} {second:g} = {result:.10g}")

        if input("Calculate again? (y/n): ").strip().lower() != "y":
            break


if __name__ == "__main__":
    main()
    