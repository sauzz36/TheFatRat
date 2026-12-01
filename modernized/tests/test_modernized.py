#!/usr/bin/env python3

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SCRIPTS = {
    "inspector": ROOT / "modernized/android/inspection/apk_inspect.py",
    "signature": ROOT / "modernized/android/signing/apk_signature_report.py",
    "compatibility": ROOT / "modernized/android/inspection/apk_compatibility.py",
}

ENVIRONMENT = ROOT / "modernized/core/diagnostics/environment_check.py"


def run_script(script, *arguments):
    return subprocess.run(
        [sys.executable, str(script), *map(str, arguments)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )


class ModernizationTests(unittest.TestCase):

    def test_all_cli_help_commands(self):
        for name, script in SCRIPTS.items():
            with self.subTest(tool=name):
                result = run_script(script, "--help")
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_apk_is_rejected(self):
        missing = ROOT / "does-not-exist-test.apk"

        for name, script in SCRIPTS.items():
            with self.subTest(tool=name):
                arguments = [missing]

                if name == "compatibility":
                    arguments += [
                        "--android-api", "36",
                        "--device-abis", "arm64-v8a",
                    ]

                result = run_script(script, *arguments)
                self.assertNotEqual(result.returncode, 0)

    def test_invalid_apk_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            invalid_apk = Path(directory) / "invalid.apk"
            invalid_apk.write_text("This is not an APK archive.")

            for name, script in SCRIPTS.items():
                with self.subTest(tool=name):
                    arguments = [invalid_apk]

                    if name == "compatibility":
                        arguments += [
                            "--android-api", "36",
                            "--device-abis", "arm64-v8a",
                        ]

                    result = run_script(script, *arguments)
                    self.assertNotEqual(result.returncode, 0)

    def test_environment_diagnostics(self):
        result = run_script(ENVIRONMENT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ENVIRONMENT DIAGNOSTICS", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
