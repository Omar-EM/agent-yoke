from harness.loop import run_turn


LOOP_BREAKERS = ["q", "quit", "exit"]
messages = []

def main():
    print("Welcome! Type your message and press Enter.")
    print("Type 'q', 'quit', or 'exit' to leave.\n")
    while True:
        user_input = input("User> ")
        if user_input.lower() in LOOP_BREAKERS:
            break

        messages.append({"role": "user", "content": user_input})
        print(f"AI> {run_turn('claude-haiku-5-5', messages)}")


if __name__ == "__main__":
    main()
