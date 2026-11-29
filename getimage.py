#!/usr/bin/env python3

import sys
import time
import subprocess
import pexpect


def image_exists(image_ref: str) -> bool:
    # Check if a specific docker image:tag exists locally.
    result = subprocess.run(
        ["docker", "image", "inspect", image_ref],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return result.returncode == 0


def build_full_image(version_tag: str) -> None:
    # Spin up the base CHR image, install all packages, and commit as <version>-full.
    base_image = f"mikrotik/chr:{version_tag}"
    output_image = f"mikrotik/chr:{version_tag}-full"
    build_name = f"chr-builder-{time.time_ns()}"
    print(f"Building {output_image} using container {build_name}...")

    try:
        # Start the build container
        subprocess.run(
            [
                "docker", "run", "-d",
                "--name", build_name,
                "--tty", "--interactive",
                "--device", "/dev/kvm",
                "--privileged",
                base_image,
            ],
            check=True,
        )

        # Extract build container address and gateway
        address = subprocess.check_output(
            [
                "docker", "inspect", "-f",
                "{{range .NetworkSettings.Networks}}{{.IPAddress}}/{{.IPPrefixLen}}{{end}}",
                build_name,
            ],
            text=True,
        ).strip()

        gateway = subprocess.check_output(
            [
                "docker", "inspect", "-f",
                "{{range .NetworkSettings.Networks}}{{.Gateway}}{{end}}",
                build_name,
            ],
            text=True,
        ).strip()

        if not address or not gateway:
            raise RuntimeError(
                f"Failed to retrieve network settings (Address: '{address}', Gateway: '{gateway}')"
            )

        print(f"Detected Address: {address}, Gateway: {gateway}")

        # Attach to the build container with pexpect
        child = pexpect.spawn(f"docker attach {build_name}", timeout=60, encoding="utf-8")

        time.sleep(15)
        child.send("\r")

        # Handle initial prompts
        while True:
            index = child.expect([
                "Login:",
                "Do you want to see the software license?",
                "new password>",
                "] >",
            ])
            if index == 0:
                child.send("admin\r")
                child.expect("Password:")
                child.send("\r")
            elif index == 1:
                child.send("n\r")
            elif index == 2:
                child.send("\x03")
            elif index == 3:
                break

        # Send the configuration script commands
        commands = [
            f'/system/script/add name=configure dont-require-permissions=yes source="/ip ',
            f'address/add address={address} interface=ether1 ',
            f'route/add gateway={gateway} ',
            'dns/set servers=8.8.8.8,8.8.4.4 ',
            ':delay 5 ',
            '/system/scheduler ',
            'add name=cleanChr on-event=\\"/system/reset-configuration no-defaults=yes shutdown=yes skip-backup=yes keep-users=no keep-apps=no\\" policy=reboot,read,write,policy start-time=startup',
            '/system/package ',
            'update/check-for-updates once ',
            ':delay 5 ',
            'enable [find]',
            'apply-changes"',
        ]

        for cmd in commands:
            child.send(cmd + "\r")

        child.expect("] >")
        child.send(":execute {/system/script/run configure}\r")

        # Wait for package downloads, reboot, and shutdown
        print("Waiting for package updates and clean shutdown...")
        child.expect(pexpect.EOF, timeout=180)
        print("Configuration finished and container stopped.")

        # Commit the build container to a new image
        print(f"Committing container to {output_image}...")
        subprocess.run(["docker", "commit", build_name, output_image], check=True)
        print(f"Successfully built {output_image}.")

    finally:
        # Clean up the build container
        print(f"Cleaning up container {build_name}...")
        subprocess.run(
            ["docker", "rm", "-f", build_name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <version>", file=sys.stderr)
        sys.exit(1)

    version = sys.argv[1]
    base_tag = f"mikrotik/chr:{version}"
    full_tag = f"mikrotik/chr:{version}-full"

    try:
        # 1. Pull base image if missing
        if image_exists(base_tag):
            print(f"Local base image ({base_tag}) already exists.")
        else:
            print(f"Pulling {base_tag}...")
            subprocess.run(["docker", "pull", base_tag], stdout=subprocess.DEVNULL, check=True)

        # 2. Build -full image if missing
        if image_exists(full_tag):
            print(f"Local full image ({full_tag}) already exists.")
        else:
            build_full_image(version)

    except (pexpect.TIMEOUT, pexpect.EOF) as e:
        print(f"[ERROR] Console automation failed for {version}: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"[ERROR] Failed processing {version}: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
