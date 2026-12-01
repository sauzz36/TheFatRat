# TheFatRat Modernization — Debian 13 ARM64

This directory contains an independent, read-only Android APK
inspection and development diagnostics toolkit.

It does not use or execute the original operational scripts.

## Requirements

- Debian 13 or compatible Linux
- Python 3.13+
- OpenJDK 21
- Android build tools: aapt, apksigner, zipalign, apktool

## Modules

### Environment diagnostics

    python3 modernized/core/diagnostics/environment_check.py

### APK inspection

    python3 modernized/android/inspection/apk_inspect.py app.apk

Reports archive integrity, package metadata, SDK information,
DEX files, native ABIs, permissions and features.

### APK signature report

    python3 modernized/android/signing/apk_signature_report.py app.apk

Verifies signatures and reports signing certificates.

### APK compatibility report

    python3 modernized/android/inspection/apk_compatibility.py app.apk \
      --android-api 36 \
      --device-abis arm64-v8a

Compares minimum SDK and native library ABIs against a device profile.

## Tests

    python3 -m unittest discover -s modernized/tests -p 'test_*.py' -v

## Safety and scope

This toolkit is intended for authorized APK inspection,
Android development diagnostics and compatibility research.

It does not generate payloads, backdoors, persistence mechanisms,
or tools for unauthorized access.

APK inspection does not prove that an application is safe or authentic.
Verify signing certificates against trusted references when provenance matters.

The original repository files are maintained separately.

## What This Toolkit Does

This toolkit provides a set of read-only Android APK inspection and
development diagnostics tools designed to work on Debian 13 ARM64.

It provides an alternative to relying on outdated, architecture-specific
binaries bundled with the original project.

### 1. Environment Diagnostics

File: `modernized/core/diagnostics/environment_check.py`

Checks your development environment, including:

- Debian version and system architecture.
- Python and Java versions.
- Availability of Android development tools.
- Tool versions and basic execution status.

Run:

```bash
python3 modernized/core/diagnostics/environment_check.py
