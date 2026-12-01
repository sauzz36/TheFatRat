#!/usr/bin/env python3

import argparse
import re
import subprocess
import sys
from pathlib import Path

APKSIGNER = "/usr/bin/apksigner"


def main():
    parser = argparse.ArgumentParser(
        description="Read-only APK signature and certificate inspector"
    )
    parser.add_argument("apk", help="APK file to inspect")
    args = parser.parse_args()

    apk = Path(args.apk).expanduser().resolve()

    print("=" * 60)
    print("APK SIGNATURE REPORT")
    print("=" * 60)

    if not apk.is_file():
        print(f"[ERROR] APK not found: {apk}")
        return 1

    if not Path(APKSIGNER).is_file():
        print(f"[ERROR] apksigner not found: {APKSIGNER}")
        return 1

    print(f"File: {apk}")
    print(f"Size: {apk.stat().st_size:,} bytes")

    command = [
        APKSIGNER,
        "verify",
        "--verbose",
        "--print-certs",
        str(apk),
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    except subprocess.TimeoutExpired:
        print("[ERROR] Signature verification timed out")
        return 1
    except OSError as error:
        print(f"[ERROR] Could not run apksigner: {error}")
        return 1

    output = result.stdout + result.stderr

    print("\nSIGNATURE VERIFICATION")
    print("-" * 60)

    if result.returncode == 0:
        print("[PASS] APK signature verification succeeded")
    else:
        print("[FAIL] APK signature verification failed")

    schemes = re.findall(
        r"Verified using (.+?): (true|false)",
        output,
        flags=re.IGNORECASE,
    )

    for scheme, status in schemes:
        label = "PASS" if status.lower() == "true" else "NOT VERIFIED"
        print(f"[{label}] {scheme}: {status}")

    print("\nCERTIFICATE INFORMATION")
    print("-" * 60)

    certificate_fields = (
        "Number of signers:",
        "Signer #",
    )

    for line in output.splitlines():
        if any(field in line for field in certificate_fields):
            print(line)

    if not schemes:
        print("No signature scheme information was returned.")

    if result.returncode != 0:
        print("\nVERIFIER OUTPUT")
        print("-" * 60)
        print(output.strip()[:5000])

    print("\nREPORT COMPLETE")
    print("The APK was not installed, executed, or modified.")
    print("=" * 60)

    return 0 if result.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
