import os
import sys
from groq import Groq
from config import config
from cache import get_cached_response, set_cached_response

# --- Colors ---
RESET  = "\033[0m"
BOLD   = "\033[1m"
PURPLE = "\033[95m"
CYAN   = "\033[96m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
GRAY   = "\033[90m"

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def banner():
    print(f"{PURPLE}{BOLD}  GROQ TERMINAL CHAT{RESET}")
    print(f"  {GRAY}Model: {config.MODEL_NAME}{RESET}")
    print(f"  {GRAY}{'─' * 40}{RESET}")

def chat_loop():
    try:
        client = Groq(api_key=config.GROQ_API_KEY)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

    history = []
    model = config.MODEL_NAME

    while True:
        try:
            user_input = input(f"\n  {GREEN}You >{RESET} ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if not user_input: continue
        if user_input.lower() in ("exit", "quit"): break
        if user_input.lower() == "clear":
            clear(); banner(); history = []; continue

        # Check Cache
        cached = get_cached_response(user_input, model)
        if cached:
            print(f"\n  {PURPLE}Groq >{RESET} {cached} {GRAY}(cached){RESET}")
            history.append({"role": "user", "content": user_input})
            history.append({"role": "assistant", "content": cached})
            continue

        history.append({"role": "user", "content": user_input})
        print(f"\n  {PURPLE}Groq >{RESET} ", end="", flush=True)

        try:
            stream = client.chat.completions.create(
                messages=history,
                model=model,
                stream=True,
            )
            full_res = ""
            for chunk in stream:
                token = chunk.choices[0].delta.content or ""
                full_res += token
                print(token, end="", flush=True)
            
            history.append({"role": "assistant", "content": full_res})
            set_cached_response(user_input, model, full_res)
        except Exception as e:
            print(f"\n{RED}Error: {e}{RESET}")

def main():
    if os.name == "nt": os.system("color")
    clear()
    banner()
    chat_loop()

if __name__ == "__main__":
    main()
