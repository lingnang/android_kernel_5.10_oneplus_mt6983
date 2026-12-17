# Ace 2V NetHunter Kernel — Port Status

## Target device

- Device: OnePlus Ace 2V (PHP110)
- SoC: MediaTek MT6983 / Dimensity 9000
- OS reported by owner: ColorOS 16 / Android 16
- Firmware reported by owner: PHP110_16.0.5.1301(CN01)
- Runtime kernel reported by owner: 5.10.246-android12-9
- Runtime build suffix reported from screenshot: `g9288c2c3287ed` (verify from `/proc/version`; do not infer a source commit from this suffix).

## Source baseline status

This branch tracks the public OnePlusOSS Android 16 Ace 2V source branch:

`oneplus/mt6983_b_16.0.0_ace_2v`

The checked source Makefile reports Linux **5.10.236**. This is not an exact match for the device's reported **5.10.246** runtime kernel.

The branch is retained as a reference baseline only. No KernelSU, SUSFS, NetHunter driver, defconfig, or boot-image changes have been applied.

## Required before kernel modifications

1. Obtain the exact matching OEM source release or establish a documented, reproducible 5.10.236 → 5.10.246 source delta.
2. Capture the full runtime `/proc/version`, build fingerprint, incremental build, slot suffix, and available kernel config from the device.
3. Obtain matching boot, vendor_boot, dtbo, vendor modules, and symbol/version metadata from the same firmware build.
4. Compare kernel config, exported symbols, module vermagic, and vendor module ABI.
5. Build and boot an unmodified baseline before adding optional features.

## Safety gates

- Never flash a 5.10.236 image over a 5.10.246 installation based only on the shared 5.10 ABI.
- Never mix module trees from different OTA builds without ABI validation.
- Keep stock boot-chain images and a tested recovery path.
- All wireless testing must be limited to networks and devices the operator owns or is explicitly authorized to assess.

## Current status

- [x] Android 16 Ace 2V branch located in the public OnePlusOSS kernel repository.
- [x] Owner fork development branch exists.
- [x] USB gadget, MTU3, HID, wireless-stack and external Wi-Fi driver source audit documented in `docs/USB_WIFI_DRIVER_AUDIT.md`.
- [ ] Exact 5.10.246 source baseline identified.
- [ ] Matching vendor module revision verified.
- [ ] Runtime device metadata and config captured from the handset.
- [ ] Reproducible stock kernel build completed.
- [ ] KernelSU Next integration validated.
- [ ] SUSFS integration validated.
- [ ] NetHunter USB peripheral drivers validated.
- [ ] Device boot and recovery tests completed.

## CI scope

The current preflight workflow validates shell syntax, Kconfig symbol declarations, and target metadata. It does not build, package, flash, or boot a kernel. A green preflight result must not be reported as a successful kernel build.
