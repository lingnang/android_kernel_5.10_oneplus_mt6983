# PHP110 NetHunter Kernel Feature Audit

Target: OnePlus Ace 2V (PHP110 / MT6983 / OP5927)
Target firmware reported by device owner: ColorOS 16, PHP110_16.0.5.1301(CN01)
Runtime kernel reported by device owner: 5.10.246-android12-9

## Source branch verification

The public OnePlusOSS branch `oneplus/mt6983_b_16.0.0_ace_2v` exists in both the kernel and vendor-module repositories. The top-level kernel Makefile on that branch reports:

```
VERSION = 5
PATCHLEVEL = 10
SUBLEVEL = 236
```

Therefore it is an Android 16 / 5.10.236 reference baseline, not an exact source match for the owner's reported 5.10.246 runtime. Do not change SUBLEVEL to 246 to make the version string appear to match: that does not recreate missing source changes or guarantee ABI compatibility.

## Feature audit — inspect before enabling

### USB host / OTG and peripheral support
- CONFIG_USB
- CONFIG_USB_OTG
- CONFIG_USB_CONFIGFS
- CONFIG_USB_CONFIGFS_F_HID
- CONFIG_USB_CONFIGFS_F_RNDIS
- CONFIG_USB_CONFIGFS_F_ECM
- CONFIG_USB_GADGET
- CONFIG_USB_ROLE_SWITCH

Some options may be provided by vendor-specific implementations or differ in this MediaTek tree. Verify actual Kconfig definitions and dependencies before enabling.

### Wireless stack and external USB adapters
- CONFIG_CFG80211
- CONFIG_MAC80211
- CONFIG_USB_NET
- CONFIG_USB_USBNET
- CONFIG_WLAN
- CONFIG_RFKILL

For each intended adapter, identify the exact chipset, upstream driver, required firmware, kernel API compatibility, and licensing. Do not assume a driver built for another SoC or kernel minor revision will compile or work.

### NetHunter-oriented capabilities
- USB HID gadget support (device-side, only for controlled lab devices)
- USB networking / RNDIS or ECM
- packet socket and required networking primitives
- namespaces, veth, bridge, netfilter and iptables/nftables dependencies
- wireless monitor-mode and injection support only where the exact chipset/driver supports it

## Required evidence before marking a feature supported

1. The option exists in this tree's Kconfig and resolves to y/m in the final .config.
2. The corresponding object/module builds against this exact kernel tree.
3. Module vermagic and symbol CRCs match the target kernel/vendor module ABI.
4. Required firmware is present and loads.
5. Runtime test confirms the interface appears and expected capability is reported.
6. Test is performed only on equipment and networks owned by the operator or explicitly authorized.

## Current status

All features above are audit targets only. No driver has been represented as ported or working yet.
