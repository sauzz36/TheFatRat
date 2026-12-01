#!/usr/bin/env python3

import argparse
import re
import subprocess
import sys
import zipfile
from pathlib import Path

AAPT = "/usr/bin/aapt"


def get_metadata(apk):
    result = subprocess.run(
        [AAPT, "dump", "badging", str(apk)],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "AAPT failed")

    return result.stdout


def get_value(pattern, data):
    match = re.search(pattern, data, re.MULTILINE)
    return match.group(1) if match else None


def main():
    parser = argparse.ArgumentParser(
        description="Read-only APK device compatibility report"
    )
    parser.add_argument("apk", help="APK file")
    parser.add_argument(
        "--android-api",
        type=int,
        required=True,
        help="Target device Android API level",
    )
    parser.add_argument(
        "--device-abis",
        required=True,
        help="Comma-separated supported device ABIs",
    )

    args = parser.parse_args()
    apk = Path(args.apk).expanduser().resolve()
    device_abis = [
        abi.strip() for abi in args.device_abis.split(",") if abi.strip()
    ]

    print("=" * 60)
    print("APK DEVICE COMPATIBILITY REPORT")
    print("=" * 60)

    if not apk.is_file():
        print(f"[ERROR] APK not found: {apk}")
        return 1

    try:
        metadata = get_metadata(apk)

        with zipfile.ZipFile(apk) as archive:
            archive.testzip()
            abis = sorted({
                name.split("/")[1]
                for name in archive.namelist()
                if name.startswith("lib/") and name.count("/") >= 2
            })

    except (OSError, zipfile.BadZipFile, RuntimeError,
            subprocess.TimeoutExpired) as error:
        print(f"[ERROR] Inspection failed: {error}")
        return 1

    package = get_value(r"^package: name='([^']+)'", metadata)
    minimum = get_value(r"^sdkVersion:'(\d+)'", metadata)
    target = get_value(r"^targetSdkVersion:'(\d+)'", metadata)

    print(f"APK: {apk.name}")
    print(f"Package: {package or 'Unknown'}")
    print(f"Device API: {args.android_api}")
    print(f"Device ABIs: {', '.join(device_abis)}")
    print(f"Minimum SDK: {minimum or 'Not declared'}")
    print(f"Target SDK: {target or 'Not declared'}")
    print(f"APK native ABIs: {', '.join(abis) if abis else 'None'}")

    print("\nCOMPATIBILITY CHECKS")
    print("-" * 60)

    if minimum:
        if int(minimum) <= args.android_api:
            print("[PASS] Device API meets minimum SDK")
        else:
            print("[FAIL] Device API is below minimum SDK")
    else:
        print("[UNKNOWN] Minimum SDK could not be determined")

    if not abis:
        print("[PASS] No native libraries; no ABI match required")
    elif set(abis) & set(device_abis):
        matches = sorted(set(abis) & set(device_abis))
        print(f"[PASS] Matching native ABI: {', '.join(matches)}")
    else:
        print("[CHECK] No matching native ABI found")
        print("       Confirm device 32-bit compatibility if applicable")

    print("\nCompatibility report complete.")
    print("This report does not install or execute the APK.")
    print("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
