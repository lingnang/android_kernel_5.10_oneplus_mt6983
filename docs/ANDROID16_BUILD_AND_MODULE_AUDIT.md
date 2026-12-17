# Android 16 Ace 2V kernel build and module audit

Audit date: 2026-12-18

## Scope

This is a source-tree audit for the OnePlus Ace 2V (PHP110 / MT6983). It does not claim a successful kernel build, a bootable image, or device validation.

## Verified source baseline

- Kernel repository: `OnePlusOSS/android_kernel_5.10_oneplus_mt6983`
- Kernel branch: `oneplus/mt6983_b_16.0.0_ace_2v`
- Matching fork work branch: `lingnang/android_kernel_5.10_oneplus_mt6983:nethunter/android16-base`
- Module repository: `OnePlusOSS/android_kernel_modules_oneplus_mt6983`
- Module branch: `oneplus/mt6983_b_16.0.0_ace_2v`
- Matching fork work branch: `lingnang/android_kernel_modules_oneplus_mt6983:nethunter/android16-base`
- Kernel Makefile reports Linux 5.10.236 (VERSION=5, PATCHLEVEL=10, SUBLEVEL=236).
- The user's previously captured running kernel reports 5.10.246. This is a source/runtime mismatch and must be resolved before producing or flashing a kernel.

## Build-system findings

The upstream `build.config.mtk.aarch64` specifies:

- `ARCH=arm64`
- `LLVM=1`, `LLVM_IAS=1`
- `KERNEL_DIR=kernel-5.10`
- `KMI_SYMBOL_LIST=android/abi_gki_aarch64_mtk`
- `GKI_MODULES_LIST=android/gki_aarch64_modules`
- `ABI_DEFINITION=android/abi_gki_aarch64.xml`

The shared `build.config.common` identifies `BRANCH=android12-5.10`, `KMI_GENERATION=9`, and a Clang r416183b prebuilt toolchain path. These are build metadata and must be respected; the previously observed phone compiler string is not sufficient proof that this exact toolchain is available or interchangeable.

The device configuration file present in the kernel tree is:

`arch/arm64/configs/k6893v1_64_k510_defconfig`

It contains MT6893/MT6983 platform configuration, including the MTK connectivity combo stack (`CONFIG_MTK_COMBO`, `CONFIG_MTK_COMBO_WIFI`, and related BT/GPS options). This is a stronger device-family candidate than generic `defconfig` or `gki_defconfig`, but the actual vendor build invocation and final merged .config still need to be confirmed.

## Module repository findings

The module repository's `kernel/kernel-5.10` entry is a symlink to `../kernel-5.10`, while `kernel/common-5.10` contains a separate common-kernel subtree. The repository also contains Oplus vendor module trees under `vendor/oplus/kernel_5.10` and `vendor/oplus/kernel`.

Do not build modules against an arbitrary host kernel or a different 5.10 patch level. The kernel image, generated headers, Module.symvers, KMI symbol list, vendor modules, and module signing policy must come from the same selected source/build output.

## NetHunter feature audit — not yet validated

The following need explicit config/source/build/runtime checks before being marked supported:

- USB gadget framework and configfs functions (ADB, MTP, RNDIS/ECM, HID)
- USB HID gadget function and userspace interface
- cfg80211/mac80211 support and the selected external USB Wi-Fi chipset driver
- firmware availability and licensing/redistribution constraints for the chosen adapter
- netfilter/iptables/nftables, packet sockets, namespaces, and required capabilities
- kernel module loading, signature enforcement, and compatibility with the shipped vendor modules
- SELinux policy and userspace integration for Kali NetHunter

A config symbol alone is not proof of working hardware support. USB role switching, Type-C controller behavior, gadget composition, Wi-Fi chipset support, firmware loading, and SELinux permissions require device testing.

## Required gate sequence

1. Identify a firmware/source pair whose kernel source exactly matches the phone's target runtime release (or obtain the corresponding complete vendor source and patches).
2. Reconcile the 5.10.236 vs 5.10.246 discrepancy; never change only SUBLEVEL to manufacture a version match.
3. Reproduce an untouched stock kernel build with the correct defconfig, toolchain, build scripts, and module tree.
4. Compare kernel release string, vermagic, KMI/ABI, exported symbols, DTB/DTBO, boot image layout, and vendor module load behavior.
5. Add KernelSU Next and SUSFS as isolated, reviewable changes; rebuild and regression-test.
6. Add USB gadget/HID and network features as separate config/patch stages.
7. Add the specific external USB Wi-Fi driver and firmware only after the chipset is known.
8. Integrate NetHunter userspace and validate on a recoverable test setup before any daily-device flash.

## Safety and recovery

No partition-writing, bootloader, or flashing action is performed by this repository workflow. Before any future device test, preserve the exact stock boot/init_boot/vendor_boot/dtbo images and a verified recovery route. A bootable build is not considered safe merely because compilation succeeds.
