#!/usr/bin/env python3

import sys
import urllib.request
import subprocess
from pathlib import Path

VERSION_BASE = "https://upgrade.mikrotik.com/routeros"
CHANNELS = {
    "long-term": "NEWESTa7.long-term",
    "stable": "NEWESTa7.stable",
    "testing": "NEWESTa7.testing",
    "development": "NEWESTa7.development",
}

GETIMAGE = Path(__file__).resolve().parent / "getimage.py"

def get_latest_version(channel_file: str) -> str:
    # Fetch the latest version string from MikroTik's upgrade server.
    url = f"{VERSION_BASE}/{channel_file}"
    with urllib.request.urlopen(url, timeout=15) as response:
        content = response.read().decode("utf-8").strip()
        if not content:
            return ""
        return content.split()[0]

def main() -> None:
    if not GETIMAGE.is_file():
        print(f"[ERROR] Required script not found: {GETIMAGE}", file=sys.stderr)
        sys.exit(1)

    for channel, filename in CHANNELS.items():
        print(f"• Checking {channel} channel...")
        try:
            version = get_latest_version(filename)
            if not version:
                print(f"[WARN] No version returned for {channel}, skipping.")
                continue

            print(f"Current {channel} release is {version}.")

            # Call getimage.py to pull the base image and build the -full image 
            subprocess.run(
                [sys.executable, str(GETIMAGE), version],
                check=True,
            )

            # Tag both images with the channel name
            base_tag = f"mikrotik/chr:{version}"
            full_tag = f"mikrotik/chr:{version}-full"
            subprocess.run(["docker", "tag", base_tag, f"mikrotik/chr:{channel}"], check=True)
            subprocess.run(["docker", "tag", full_tag, f"mikrotik/chr:{channel}-full"], check=True)

        except subprocess.CalledProcessError as e:
            print(f"[ERROR] Command failed for {channel} (exit code {e.returncode}).", file=sys.stderr)
        except Exception as e:
            print(f"[ERROR] Failed processing {channel}: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
