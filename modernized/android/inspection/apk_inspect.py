#!/usr/bin/env python3

import argparse
import re
import subprocess
import sys
import zipfile
from pathlib import Path

AAPT = "/usr/bin/aapt"

def inspect_archive(apk):
    print("\nAPK ARCHIVE")
    print("-" * 50)

    try:
        with zipfile.ZipFile(apk) as archive:
            bad_file = archive.testzip()

            if bad_file:
                print(f"[ERROR] Corrupt archive entry: {bad_file}")
                return False

            names = archive.namelist()

            print("[OK] ZIP archive integrity verified")
            print(f"Entries: {len(names)}")

            for item in (
                "AndroidManifest.xml",
                "resources.arsc",
            ):
                status = "Present" if item in names else "Missing"
                print(f"{item}: {status}")

            dex_files = [
                name for name in names
                if re.fullmatch(r"classes\d*\.dex", name)
            ]

            libraries = sorted({
                name.split("/")[1]
                for name in names
                if name.startswith("lib/") and name.count("/") >= 2
            })

            print(f"DEX files: {', '.join(dex_files) or 'None'}")
            print(f"Native library ABIs: {', '.join(libraries) or 'None'}")

            return True

    except (zipfile.BadZipFile, OSError) as error:
        print(f"[ERROR] {error}")
        return False

def inspect_metadata(apk):
    print("\nANDROID PACKAGE METADATA")
    print("-" * 50)

    try:
        result = subprocess.run(
            [AAPT, "dump", "badging", str(apk)],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"[ERROR] AAPT: {error}")
        return

    if result.returncode != 0:
        print("[ERROR] AAPT could not read package metadata")
        print(result.stderr.strip()[:1000])
        return

    patterns = [
        r"^package:",
        r"^application-label:",
        r"^launchable-activity:",
        r"^sdkVersion:",
        r"^targetSdkVersion:",
        r"^uses-permission:",
        r"^uses-feature:",
    ]

    for line in result.stdout.splitlines():
        if any(re.match(pattern, line) for pattern in patterns):
            print(line)

def main():
    parser = argparse.ArgumentParser(
        description="Read-only Android APK static inspector"
    )
    parser.add_argument("apk", help="Path to APK file")
    args = parser.parse_args()

    apk = Path(args.apk).expanduser().resolve()

    print("=" * 55)
    print("APK STATIC INSPECTOR")
    print("=" * 55)

    if not apk.is_file():
        print(f"[ERROR] File not found: {apk}")
        return 1

    print(f"File: {apk}")
    print(f"Size: {apk.stat().st_size:,} bytes")

    if not zipfile.is_zipfile(apk):
        print("[ERROR] File is not a valid ZIP/APK archive")
        return 1

    if not inspect_archive(apk):
        return 1

    inspect_metadata(apk)

    print("\nInspection complete. APK was not installed or executed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
