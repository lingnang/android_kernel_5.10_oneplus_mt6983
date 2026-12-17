#!/usr/bin/env python3
"""Audit NetHunter-relevant Kconfig symbols against the Ace 2V defconfig.

This is a source-level preflight only. It does not resolve Kconfig dependencies
or claim that a final .config contains these options.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REQUIRED = (
    "USB_GADGET",
    "USB_CONFIGFS",
    "USB_CONFIGFS_RNDIS",
    "USB_CONFIGFS_ECM",
    "USB_CONFIGFS_NCM",
    "USB_CONFIGFS_F_FS",
    "USB_F_HID",
    "USB_F_RNDIS",
    "HID",
    "HIDRAW",
    "UHID",
    "CFG80211",
    "MAC80211",
    "WLAN",
    "USB_OTG",
)

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(),
                        help="kernel source root (default: current directory)")
    parser.add_argument("--defconfig", default="arch/arm64/configs/k6893v1_64_k510_defconfig")
    return parser.parse_args()

def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    defconfig = root / args.defconfig
    if not defconfig.is_file():
        print(f"ERROR: defconfig not found: {defconfig}", file=sys.stderr)
        return 2

    kconfig_files = [p for p in root.rglob("Kconfig*")
                     if ".git" not in p.parts and p.is_file()]
    declared: set[str] = set()
    declaration = re.compile(r"^\\s*(?:menuconfig|config)\\s+([A-Z0-9_]+)\\s*$")
    for path in kconfig_files:
        try:
            for line in path.read_text(errors="replace").splitlines():
                match = declaration.match(line)
                if match:
                    declared.add(match.group(1))
        except OSError:
            continue

    values: dict[str, str] = {}
    config_line = re.compile(r"^(?:CONFIG_([A-Z0-9_]+)=(.*)|# CONFIG_([A-Z0-9_]+) is not set)$")
    for line in defconfig.read_text(errors="replace").splitlines():
        match = config_line.match(line.strip())
        if match:
            name = match.group(1) or match.group(3)
            values[name] = match.group(2) if match.group(1) else "n"

    missing = []
    print(f"Kernel source: {root}")
    print(f"Defconfig: {args.defconfig}")
    print(f"Kconfig files scanned: {len(kconfig_files)}")
    print("\\nSymbol audit (declaration / defconfig seed):")
    for name in REQUIRED:
        is_declared = name in declared
        value = values.get(name, "not explicitly set")
        print(f"  {name:28} {'DECLARED' if is_declared else 'NOT FOUND':11} {value}")
        if not is_declared:
            missing.append(name)

    if missing:
        print("\\nERROR: symbols not declared in this source tree: " + ", ".join(missing))
        return 1
    print("\\nPASS: all requested symbols exist in Kconfig source.")
    print("NOTE: values above are defconfig seed entries only; run the vendor build/config flow")
    print("and inspect the resulting .config before enabling features or claiming support.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
