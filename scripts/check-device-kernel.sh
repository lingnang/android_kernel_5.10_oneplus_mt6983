#!/usr/bin/env bash
set -euo pipefail

EXPECTED_DEVICE="PHP110"
EXPECTED_KERNEL_PREFIX="5.10.246-android12-9"

echo "== Ace 2V runtime kernel preflight =="

if command -v adb >/dev/null 2>&1 && adb get-state >/dev/null 2>&1; then
  DEVICE="$(adb shell getprop ro.product.device | tr -d '\r')"
  MODEL="$(adb shell getprop ro.product.model | tr -d '\r')"
  RELEASE="$(adb shell getprop ro.build.version.release | tr -d '\r')"
  FINGERPRINT="$(adb shell getprop ro.build.fingerprint | tr -d '\r')"
  INCREMENTAL="$(adb shell getprop ro.build.version.incremental | tr -d '\r')"
  SLOT="$(adb shell getprop ro.boot.slot_suffix | tr -d '\r')"
  VERSION="$(adb shell cat /proc/version | tr -d '\r')"
else
  echo "ADB device not available; run this script on-device or connect ADB."
  exit 2
fi

printf 'Device codename: %s\nModel: %s\nAndroid release: %s\nIncremental: %s\nSlot: %s\nFingerprint: %s\nKernel: %s\n' \
  "$DEVICE" "$MODEL" "$RELEASE" "$INCREMENTAL" "$SLOT" "$FINGERPRINT" "$VERSION"

if [[ "$MODEL" != *"$EXPECTED_DEVICE"* && "$DEVICE" != *"PHP110"* ]]; then
  echo "ERROR: device identity does not look like PHP110."
  exit 3
fi

if [[ "$VERSION" != *"$EXPECTED_KERNEL_PREFIX"* ]]; then
  echo "ERROR: runtime kernel does not match expected prefix $EXPECTED_KERNEL_PREFIX."
  exit 4
fi

echo "Runtime identity checks passed. This does NOT prove source or module ABI compatibility."
echo "No flashing or partition writes are performed by this script."
