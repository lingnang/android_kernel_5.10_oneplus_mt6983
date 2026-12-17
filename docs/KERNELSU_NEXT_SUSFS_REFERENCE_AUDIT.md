# KernelSU Next and SUSFS reference audit

Target: OnePlus Ace 2V (PHP110), MT6983, Android 16.

## External reference inspected

The latest inspected WildKernels release is `v2.4.0-r1`, published 2026-11-09:

https://github.com/WildKernels/OnePlus_KernelSU_SUSFS/releases/tag/v2.4.0-r1

Its assets include an Ace 2V Android 16 package named:

`AK3_OP-ACE-2V_A16_android12-5.10.236_KSUN_33497_SuSFS_v2.4.0.zip`

This is useful evidence that a community build has packaged KernelSU Next and SUSFS for an Ace 2V / Android 16 / Linux 5.10.236 combination.

## Compatibility boundary

The reference package is not a drop-in build for this target:

- The public OnePlus source baseline inspected in this project reports 5.10.236.
- The owner's previously reported running kernel is 5.10.246 with build suffix `g9288c2c3287ed`.
- The release asset name identifies 5.10.236, not 5.10.246.
- An AnyKernel3 flashable package does not prove that its source patches apply cleanly to this fork, that its modules match the PHP110 firmware, or that its boot image is compatible.

Therefore, do not flash this package and do not copy its prebuilt kernel/modules into this project.

## Integration strategy

Treat the reference as a source of patch ideas and expected integration points only. Before applying anything:

1. Identify the exact KernelSU Next revision and SUSFS patch revision used by the reference source/build workflow.
2. Compare patch context against this fork's exact 5.10.236 source, recording every touched file and rejected hunk.
3. Integrate KernelSU Next alone first; compile and verify its Kconfig, hooks, module symbols and boot behavior.
4. Add SUSFS as a separate patch series only after KernelSU Next passes.
5. Run kernel build, module ABI checks, and boot/recovery tests against the exact PHP110 firmware.
6. Do not represent 5.10.236 validation as 5.10.246 validation.

## Status

- [x] Found an Ace 2V Android 16 community release asset for 5.10.236 with KernelSU Next + SUSFS.
- [ ] Obtained and pinned the exact source commits/patches behind that asset.
- [ ] Compared KernelSU Next patches against this fork.
- [ ] Compared SUSFS patches against this fork.
- [ ] Built KernelSU Next-only kernel.
- [ ] Built KernelSU Next + SUSFS kernel.
- [ ] Verified modules, boot and recovery on the exact PHP110 firmware.
- [ ] Resolved the device 5.10.246 versus public-source 5.10.236 mismatch.

## Safety

No flashable image has been produced by this project. Keep the stock boot-chain images and a tested recovery path. Only test on the owner's device and networks/devices for which authorization exists.
