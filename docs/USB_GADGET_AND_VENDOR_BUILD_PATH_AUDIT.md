# Ace 2V NetHunter: USB Gadget and vendor build-path audit

Date: 2026-12-18
Branch: nethunter/android16-base

## Findings

### 1. Do not assume the generic MTK defconfig is the product build target

The companion modules repository's `kernel/build/oplus_build_kernel.sh` generates its product build configuration with:

- `--kernel-defconfig mgk_64_k510_defconfig`
- `--kernel-defconfig-overlays oplus${variants_platform}.config`
- `BUILD_CONFIG=../out_krn/target/product/mgk_64_k510/obj/KERNEL_OBJ/build.config`

It then runs the vendor `build/build.sh` and `build/build_abi.sh` pipeline. The script also has a separate GKI defconfig path for DTB/DTBO work.

Therefore, `arch/arm64/configs/k6893v1_64_k510_defconfig` is not yet proven to be the actual PHP110 product configuration. The generated `mgk_64_k510_defconfig` plus the Oplus overlay and generated build.config must be traced before editing feature flags.

### 2. USB HID function implementation exists in source

The kernel tree contains `drivers/usb/gadget/function/f_hid.c`, which implements a USB HID gadget function. The gadget framework also contains ConfigFS documentation and function drivers.

This proves source availability only. It does not prove that the PHP110 active USB device controller, role-switch path, endpoint layout, SELinux policy, init scripts, or userspace ConfigFS setup expose HID successfully.

### 3. Ethernet gadget options exist in legacy Kconfig

The legacy gadget Kconfig defines `USB_ETH`, selects `USB_F_ECM`, and offers `USB_ETH_RNDIS` which selects `USB_F_RNDIS`. This is a valid source path for CDC-ECM/RNDIS gadget support, but it is not evidence that these symbols survive the product defconfig merge or that the phone's UDC can bind the composite gadget.

### 4. Product Wi-Fi is MediaTek vendor WLAN, not a generic USB adapter driver

The companion module tree contains the MediaTek Gen2 WLAN driver under `vendor/mediatek/kernel_modules/connectivity/wlan/core/gen2`. Its Makefile explicitly requires `CONFIG_MTK_COMBO_CHIP`, forces `CONFIG_MTK_COMBO_WIFI=m`, and sets the HIF to SDIO. This is the phone's integrated connectivity path; it is not an external USB Wi-Fi driver.

The external USB adapter driver must be selected by the exact adapter chipset (for example, a specific Realtek or MediaTek USB ID) and audited separately for this kernel's cfg80211/mac80211 and vendor build compatibility.

## Required next checks

1. Trace `mgk_64_k510_defconfig`, `oplus<platform>.config`, the generated build.config and the product's module packaging list.
2. Identify the actual MediaTek USB controller/UDC and role-switch driver used by PHP110 from DTS, Kconfig, and the product config.
3. Inspect the merged `.config` for ConfigFS, HID, ECM, RNDIS, NCM, USB gadget and UDC symbols.
4. Verify the matching Android init/USB HAL configuration and SELinux policy before claiming gadget usability.
5. Select external USB Wi-Fi support only after the adapter chipset is known; do not add a random driver bundle.

## Validation status

- Source-level audit: completed for the paths listed above.
- Product merged .config: not yet generated or inspected.
- Kernel/module build: not yet executed.
- Device runtime test: pending device access and matching firmware.
- No boot/vendor_boot/dtbo partitions were modified.
