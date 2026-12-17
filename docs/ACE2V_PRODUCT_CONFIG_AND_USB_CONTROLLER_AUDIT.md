# Ace 2V product configuration and USB controller audit

Branch: `nethunter/android16-base`

## Scope and evidence

This audit follows the vendor build entry point in the companion modules fork and the kernel's checked-in `arch/arm64/configs/mgk_64_k510_defconfig`. It is source inspection only; no kernel image was built and no device behavior is claimed.

Inspected source paths:

- Companion modules fork: `kernel/build/oplus_build_kernel.sh`
- Companion modules fork: `kernel/build/oplus_setup.sh`
- Kernel fork: `arch/arm64/configs/mgk_64_k510_defconfig`
- Kernel fork: `drivers/usb/mtu3/Kconfig`
- Kernel fork: `drivers/usb/gadget/udc/Kconfig`

## Confirmed vendor build chain

The vendor entry point does the following:

1. Sources `kernel/build/oplus_setup.sh $1`.
2. Calls `init_build_environment`.
3. Generates the kernel build config from `mgk_64_k510_defconfig` plus the overlay `oplus${variants_platform}.config`.
4. Runs the kernel build and ABI build.
5. Builds DTBs/DTBOs separately from `gki_defconfig` and the platform DT source list.

The platform selector in `oplus_setup.sh` maps the explicit value `6983` (or menu choice `2`) to `variants_platform=6983`. Its fallback/default is `6895`. Therefore a direct invocation without an explicit platform argument can select the wrong platform. The Ace 2V build wrapper must explicitly select 6983, and the generated build config must be checked to confirm the expected `oplus6983.config` overlay was used.

The exact product wrapper invocation and contents of the generated `oplus6983.config` overlay have not yet been independently verified from this fork. Do not infer the final PHP110 product configuration from the generic defconfig alone.

## USB controller and gadget findings

The generic `mgk_64_k510_defconfig` contains:

- `CONFIG_USB_MTU3=m`
- `CONFIG_MTK_MUSB_DUAL_ROLE=y`
- `CONFIG_MTK_USB_CONFIGFS_RNDIS=m`

The MTU3 Kconfig describes a MediaTek USB3 dual-role controller and has separate host-only, gadget-only, and dual-role modes. The generic defconfig's `CONFIG_USB_MTU3=m` proves the driver is selected in that baseline, but does not by itself prove the gadget mode is enabled or that the PHP110 device tree binds the controller correctly.

Earlier source inspection also found the generic HID gadget function source and ECM/RNDIS gadget function Kconfig paths. These are function-layer source availability, not proof of end-to-end support.

Still required before claiming NetHunter USB HID/ECM/RNDIS works:

- Inspect the actual generated PHP110 `.config`, including `CONFIG_USB_GADGET`, `CONFIG_USB_CONFIGFS`, HID and Ethernet gadget function symbols.
- Verify the product overlay and UDC-related device-tree nodes, PHY, role-switch/extcon wiring, and endpoint constraints.
- Trace Android USB HAL/init property handling, configfs composition, permissions and SELinux policy.
- Build and test host enumeration and gadget binding on the exact target firmware.

## Wireless baseline

The generic defconfig selects `CONFIG_CFG80211=m` and `CONFIG_MAC80211=m`, and selects `CONFIG_MTK_COMBO_WIFI=m`. The companion MediaTek Gen2 WLAN module Makefile inspected earlier targets the built-in MediaTek combo Wi-Fi HIF over SDIO. This is not evidence of USB Wi-Fi adapter support.

External USB Wi-Fi support must be selected against the exact adapter chipset and its driver/firmware requirements. No adapter chipset has been supplied, so no external driver is enabled speculatively.

## Next validation gates

- [ ] Verify the Ace 2V product wrapper explicitly selects platform 6983.
- [ ] Obtain and audit the generated `oplus6983.config` overlay.
- [ ] Verify final `.config` gadget and MTU3 mode symbols.
- [ ] Trace PHP110 USB controller/PHY device-tree nodes and Android USB userspace integration.
- [ ] Identify the exact external USB Wi-Fi chipset before selecting a driver.
- [ ] Build the unmodified matching baseline before applying KernelSU Next/SUSFS or NetHunter patches.
- [ ] Compare the build output and module ABI against the exact device firmware before any boot test.

## Safety

This document does not authorize flashing. Keep the stock boot-chain images and a tested recovery path. Do not flash a build based only on the shared 5.10 ABI; the device-reported 5.10.246 and public source 5.10.236 mismatch remains unresolved.
