import os
import sys
import subprocess
import platform
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

def safe_import(pkg, pip_name=None):
    try:
        return __import__(pkg)
    except ImportError:
        print(f"[INFO] {pkg} not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name or pkg])
        return __import__(pkg)

pexpect = None
wexpect = None
if platform.system() == "Windows":
    wexpect = safe_import("wexpect")
else:
    pexpect = safe_import("pexpect")

prompt_toolkit = safe_import("prompt_toolkit")

re = safe_import("re")

# You can now safely use prompt_toolkit in your code, e.g.:
from prompt_toolkit import (PromptSession, prompt)
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.document import Document
from prompt_toolkit.formatted_text import to_formatted_text
from prompt_toolkit.application.current import get_app
from prompt_toolkit.cursor_shapes import CursorShape, ModalCursorShapeConfig
from prompt_toolkit.layout.processors import (
    Processor,
    Transformation,
    TransformationInput,
)

from prompt_toolkit.cursor_shapes import CursorShape, ModalCursorShapeConfig


WORKING_DIR = r"D:\mushfiq_project"
flutter_bin_path = r"C:\Users\Mushfiqr.DESKTOP-KLFODRS\flutter\bin\flutter.bat"
get_cli_path = r"C:\Users\Mushfiqr.DESKTOP-KLFODRS\AppData\Local\Pub\Cache\bin\get.bat"

# =======================
# Utility Functions
# =======================


def check_flutter_installed():
    try:
        process = subprocess.Popen([flutter_bin_path, "--version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
        stdout, stderr = process.communicate()

        if process.returncode == 0:
            print(stdout.decode())  # Print Flutter version
        else:
            print(f"Error: {stderr.decode()}")
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"[ERROR] Flutter is not installed or not found. {str(e)}")
        sys.exit(1)



def format_page_name(s):
    # Your formatting logic, e.g., title case
    return s.title()

class LineNumberProcessor(Processor):
    def apply_transformation(self, ti: TransformationInput) -> Transformation:
        # Add line numbers prefix
        line_index = ti.lineno
        lineno_str = f"{line_index + 1:>3} "  # right-align numbers with a space
        fragments = [( "class:line-number", lineno_str )] + ti.fragments
        return Transformation(fragments)
    
def prompt_continuation(width, line_number, is_soft_wrap):
    return "." * width

def validate_name(name):
    # Only allow letters, numbers, and underscores
    return re.fullmatch(r"[a-zA-Z0-9_]+", name) is not None

def multiline_numbered_input():
    session = PromptSession(multiline=True)
    kb = KeyBindings()

    @kb.add('c-d')  # Ctrl+D to finish input
    def _(event):
        event.app.exit(result=event.app.current_buffer.text)

    @kb.add('enter')
    def _(event):
        buff = event.current_buffer
        doc = buff.document
        current_line = doc.current_line_before_cursor
        formatted = format_page_name(current_line)
        buff.delete_before_cursor(len(current_line))
        buff.insert_text(formatted)
        buff.insert_text('\n')

    print("Enter page names (Press Ctrl+D to finish):")

    text = session.prompt(
        multiline=True,
        key_bindings=kb,
        input_processors=[LineNumberProcessor()],
        message='',
        prompt_continuation=prompt_continuation,
        cursor=CursorShape.BLINKING_UNDERLINE
    )

    lines = text.splitlines()

    seen = set()
    filtered_pages = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        formatted = format_page_name(line)
        print(f"Formatted: '{formatted}' from input '{line}'")  # Debug print
        if not formatted:
            print(f"[WARN] Skipping invalid page name: {line}")
            continue
        if not validate_name(formatted):
            print(f"[WARN] Skipping page name with invalid characters: {formatted}")
            continue
        if formatted in seen:
            print(f"[WARN] Skipping duplicate page name: {formatted}")
            continue
        seen.add(formatted)
        filtered_pages.append(formatted)


    return filtered_pages


def format_page_name(name):
    name = name.strip()
    name = re.sub(r"[^a-zA-Z0-9_ ]+", "", name)
    if len(name) > 32:
        print("\n[ERROR] Page name too long (max 32 chars). Try again.")
        return None

    parts = name.split()

    # If multiple parts (spaces present)
    if len(parts) > 1:
        # Reject if underscores are also present anywhere
        if "_" in name:
            print("\n[ERROR] Page name cannot contain both spaces and underscores.")
            return None
        # Otherwise, capitalize each word and join without spaces
        return "".join(word.capitalize() for word in parts)

    # Single part (no spaces)
    else:
        # Accept as-is if contains underscores (single part with underscores)
        if "_" in name:
            return name
        # Otherwise return the single word
        return parts[0]





def get_valid_input(prompt, formatter):
    while True:
        name = input(prompt).strip()
        formatted = formatter(name)
        # Validate after formatting
        if validate_name(formatted):
            print(f"Formatted name: {formatted}")
            return formatted
        else:
            print("[ERROR] Invalid input. Only letters, numbers, and underscores (_) are allowed. Please try again.")

def format_project_title(name):
    return name.lower().replace(" ", "_")

def format_team_name(name):
    return name.lower().replace(" ", "_")

def loading_animation(step_desc, process):
    start_time = time.time()
    sys.stdout.write(f"[INFO] {step_desc} ")
    sys.stdout.flush()
    while process.poll() is None:
        sys.stdout.write('.')
        sys.stdout.flush()
        time.sleep(0.5)
    elapsed = time.time() - start_time
    print(f"\ndone in {elapsed:.2f} seconds.")

def run_command(cmd, step_desc):
    print(f"\n[STEP] {step_desc}")
    start_time = time.time()
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    loading_animation(step_desc, process)
    stdout, stderr = process.communicate()
    if process.returncode != 0:
        print(f"\n[ERROR] Step failed: {stderr}")
    return stdout

# =======================
# Automation Functions
# =======================

def automate_get_cli_mac(project_title, team_name):
    child = pexpect.spawn("get create project", encoding="utf-8")
    child.logfile = sys.stdout  # Log output for debugging
    child.timeout = 90

    prompts = [
        ("Select which type of project", "\r"),
        ("What is the name of the project?", f"{project_title}\r"),
        ("What is your company's domain?", f"com.{team_name}\r"),
        ("What language do you want to use on ios?", "\r"),
        ("What language do you want to use on android?", "\r"),
        ("Do you want to use some linter?", "\r"),
        ("Which architecture do you want to use?", "\r")
    ]

    try:
        for pattern, response in prompts:
            child.expect(pattern)
            child.send(response)
        
        # Optional prompt which might not appear
        try:
            child.expect("Your lib folder is not empty", timeout=30)
            child.send("\r")
        except pexpect.TIMEOUT:
            pass

        child.expect(pexpect.EOF)
    except pexpect.TIMEOUT as e:
        print(f"Timeout waiting for prompt: {e}")
        print(f"Before: {child.before}")
        print(f"After: {child.after}")
    except pexpect.EOF:
        print("Process finished.")

def automate_get_cli_win(project_title, team_name):
    try:
        child = wexpect.spawn(f"{get_cli_path} create project", encoding="utf-8", timeout=30)
        child.logfile = sys.stdout  # Log output for debug

        # Define the expected prompts and responses
        prompts = [
            ("Select which type of project", "\r\n"),
            ("What is the name of the project?", f"{project_title}\r\n"),
            ("What is your company's domain?", f"com.{team_name}\r\n"),
            ("What language do you want to use on ios?", "\r\n"),
            ("What language do you want to use on android?", "\r\n"),
            ("Do you want to use some linter?", "\r\n"),
            ("Which architecture do you want to use?", "\r\n"),
        ]

        # Wait for each prompt and send the expected response
        for pattern, response in prompts:
            child.expect(pattern, timeout=90)  # Wait for the prompt
            child.send(response)  # Send the response

        # Handle special case where the lib folder might not be empty
        try:
            child.expect("Your lib folder is not empty", timeout=30)
            child.send("\r\n")
        except wexpect.TIMEOUT:
            pass

        # Wait for the process to complete
        child.expect(wexpect.EOF, timeout=90)
        child.wait()

    except wexpect.TIMEOUT as e:
        print(f"Timeout waiting for prompt: {e}")
        print(f"Before: {child.before}")
        print(f"After: {child.after}")
    except wexpect.EOF:
        print("Process finished.")
    except Exception as e:
        print(f"Unexpected error: {e}")


# =======================
# Main Script Flow
# =======================


def main():
    check_flutter_installed()

    project_title = get_valid_input("Enter project title: ", format_project_title)
    team_name = get_valid_input("Enter team name: ", format_team_name)

    pages = multiline_numbered_input()

    print("\nYou entered pages:")
    for i, p in enumerate(pages, 1):
        print(f"{i}. {p}")

    os.chdir(os.path.expanduser(WORKING_DIR))

    try:
        
        subprocess.run([get_cli_path, "--version"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except (subprocess.CalledProcessError, FileNotFoundError):
        run_command([flutter_bin_path, "pub", "global", "activate", "get_cli"], "Installing get_cli")

    if platform.system() == "Windows":
        automate_get_cli_win(project_title, team_name)
    else:
        automate_get_cli_mac(project_title, team_name)

    os.chdir(os.path.expanduser(os.path.join(WORKING_DIR, project_title)))

    # Step 4: Create pages in parallel
    failed_pages = []
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(run_command, [get_cli_path, f"create", f"page:{p}"], f"Creating page {p}"): p for p in pages}
        for future in as_completed(futures):
            page_name = futures[future]
            try:
                output = future.result()
                if "error" in output.lower():
                    failed_pages.append(page_name)
            except Exception:
                failed_pages.append(page_name)

    print("\n[INFO] Project creation complete.")
    print(f"Pages created: {len(pages) - len(failed_pages)} successful, {len(failed_pages)} failed")
    if failed_pages:
        print("Failed pages:", ", ".join(failed_pages))

if __name__ == "__main__":
    main()