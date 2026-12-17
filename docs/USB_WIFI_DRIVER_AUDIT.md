# Ace 2V NetHunter USB / Wireless Driver Audit

Audit target: `nethunter/android16-base`  
Device: OnePlus Ace 2V (PHP110), MediaTek MT6983  
Audit date: 2026-12-18

## Scope and evidence

This is a source-tree and defconfig-seed audit, not a compiled-kernel or hardware test. The checked kernel `Makefile` reports Linux 5.10.236. The owner-reported runtime is 5.10.246-android12-9, so this branch is not yet safe to boot on that firmware.

Files inspected:
- `arch/arm64/configs/k6893v1_64_k510_defconfig`
- `drivers/usb/mtu3/Kconfig`, `drivers/usb/Makefile`
- `drivers/usb/gadget/Kconfig`, `drivers/usb/gadget/udc/Kconfig`
- `drivers/hid/Kconfig`
- `net/wireless/Kconfig`, `net/mac80211/Kconfig`
- `drivers/net/wireless/{ath,mediatek,realtek}/Kconfig`
- Matching vendor modules repository branch: `nethunter/android16-base`

## Findings

### 1. MediaTek USB controller

- `CONFIG_USB_MTU3=m` is present in the Ace 2V defconfig.
- The in-tree MTU3 Kconfig supports host-only, gadget-only, and dual-role modes.
- `USB_MTU3_DUAL_ROLE` requires both `USB` and `USB_GADGET`; it selects `USB_ROLE_SWITCH`.
- The defconfig does not explicitly set `CONFIG_USB_GADGET`, `CONFIG_USB_MTU3_DUAL_ROLE`, or the configfs gadget functions listed below.
- Therefore, the existence of MTU3 and its module entry does **not** establish that USB gadget mode, OTG role switching, or NetHunter USB functions are enabled on the resulting kernel.

### 2. USB gadget functions

The source tree declares the following configfs functions:
- `USB_CONFIGFS_RNDIS` → `USB_F_RNDIS`
- `USB_CONFIGFS_ECM` → `USB_F_ECM`
- `USB_CONFIGFS_NCM` → `USB_F_NCM`
- `USB_CONFIGFS_F_FS` → `USB_F_FS`
- `USB_CONFIGFS_F_HID` → `USB_F_HID`

These are source declarations only. They are not explicitly enabled in the device defconfig seed. The resolved vendor build `.config` must be inspected after Kconfig dependency resolution. Android USB HAL/init policy and gadget composition must also be checked; kernel symbols alone do not guarantee that userspace will expose the required functions.

### 3. HID

The kernel declares `HIDRAW` and `UHID` in `drivers/hid/Kconfig`. Their presence in Kconfig does not prove they are enabled in the final build. USB HID gadget support additionally depends on the configfs HID function and a working gadget controller path.

### 4. External USB Wi-Fi

The source tree contains in-tree wireless stacks and drivers, including:
- `cfg80211` and `mac80211`
- Atheros driver family under `drivers/net/wireless/ath`
- MediaTek `mt76` and `mt7601u`
- Realtek `rtl8xxxu` and `rtw88`

The presence of a driver family does not mean a particular USB adapter is supported. Adapter USB VID:PID, chipset revision, interface type, firmware requirements, and driver-specific Kconfig must be matched before selecting or importing a driver. PCI-only drivers in a family are not USB adapter support.

The vendor modules repository includes MediaTek connectivity/WLAN sources, but those are not evidence of support for an arbitrary external USB Wi-Fi adapter.

## Required next checks

1. Capture the actual device identity and runtime data: `getprop ro.product.device`, model, build fingerprint, incremental version, slot suffix, full `/proc/version`, and `/proc/config.gz` if exposed.
2. Obtain the matching 5.10.246 OEM source or a verifiable source delta and the matching vendor module package from the exact installed firmware.
3. Build the untouched matching baseline first; preserve the stock boot/vendor_boot/dtbo images and a tested recovery route.
4. Resolve the vendor defconfig with the actual build system and save the final `.config`. Check MTU3 role, gadget/configfs functions, HID, cfg80211/mac80211, USB host, and firmware loader settings.
5. Identify the exact external Wi-Fi adapter by USB VID:PID and chipset before choosing a driver. Do not add speculative driver code.
6. Only after baseline ABI and build validation, integrate KernelSU Next/SUSFS and the selected NetHunter features in separate, reviewable commits.
7. Test host OTG, gadget RNDIS/ECM/NCM, HID gadget, and the selected Wi-Fi adapter on hardware. No image is to be flashed until the matching baseline boots and recovery is verified.

## Explicit non-claims

- This audit does not claim that NetHunter is installed or functional.
- This audit does not claim that USB gadget mode or any external Wi-Fi chipset works.
- The passing preflight workflow checks shell syntax, Kconfig symbol declarations, and metadata only. It does not compile, package, flash, or boot a kernel.
