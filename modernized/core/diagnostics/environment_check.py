#!/usr/bin/env python3

import platform
import shutil
import subprocess
from pathlib import Path

TOOLS = {
    "aapt": ("/usr/bin/aapt", ["version"]),
    "aapt2": ("/usr/bin/aapt2", ["version"]),
    "zipalign": ("/usr/bin/zipalign", ["-h"]),
    "apksigner": ("/usr/bin/apksigner", ["version"]),
    "apktool": ("/usr/bin/apktool", ["--version"]),
}

def read_os_release():
    data = {}
    path = Path("/etc/os-release")

    if path.exists():
        for line in path.read_text(errors="replace").splitlines():
            if "=" in line:
                key, value = line.split("=", 1)
                data[key] = value.strip('"')

    return data

def run_command(command):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

        output = (result.stdout + result.stderr).strip()
        first_line = output.splitlines()[0] if output else "No output"

        return result.returncode, first_line

    except (OSError, subprocess.TimeoutExpired) as error:
        return None, str(error)

def main():
    os_info = read_os_release()

    print("=" * 55)
    print("THEFATRAT MODERNIZATION - ENVIRONMENT DIAGNOSTICS")
    print("=" * 55)

    print(f"OS: {os_info.get('PRETTY_NAME', 'Unknown')}")
    print(f"Architecture: {platform.machine()}")
    print(f"Python: {platform.python_version()}")
    print(f"Kernel: {platform.release()}")

    print("\nDEBIAN ANDROID TOOLCHAIN")
    print("-" * 55)

    for name, (path, arguments) in TOOLS.items():
        if not Path(path).exists():
            print(f"[MISSING] {name}: {path}")
            continue

        status, output = run_command([path, *arguments])

        if status == 0:
            print(f"[OK] {name}: {output}")
        elif name == "zipalign" and output != "No output":
            print(f"[AVAILABLE] {name}: {output} (help exit: {status})")
        else:
            print(f"[CHECK] {name}: {output} (exit: {status})")

        print(f"      Path: {path}")

    print("\nJAVA")
    print("-" * 55)

    java = "/usr/bin/java"

    if Path(java).exists():
        status, output = run_command([java, "-version"])
        print(f"[OK] {output}")
        print(f"     Path: {java}")
    else:
        print("[MISSING] Java")

    print("\nDIAGNOSTIC COMPLETE")
    print("=" * 55)

if __name__ == "__main__":
    main()
