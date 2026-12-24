# static analysis notes

i unpacked the recovery.img locally to see what actually made it into the build. no phone was touched, nothing was flashed. this is just what is inside the file right now.

## what i checked

i used magiskboot to unpack the image and cpio to extract the ramdisk, then looked at the recovery binary, the theme assets, the device props, and the fstab.

## what is confirmed inside the image

- system/bin/recovery is an ELF 64-bit LSB pie executable, ARM aarch64, about 2.5 mb, dynamically linked, built for android api level 32. so the twrp interface binary is real and compiled for the right architecture.
- system/bin/twrp is also an arm64 elf.
- the full twrp theme is present under twres/: ui.xml, portrait.xml, splash.xml, fonts, splash logo, buttons, sliders, keyboard assets, and 21 language files.
- twrp libraries are there too, including libminuitwrp.so, libtwrpdigest.so, libfscrypttwrp.so, and the bundled me.twrp.twrpapp.apk.
- the device props correctly identify the target:
  - ro.product.system.device=scg14
  - ro.product.system.model=SCG14
  - ro.product.system.name=twrp_scg14
  - ro.build.display.id=twrp_scg14-eng 12 SP2A.220405.004 eng.krysta.20261221.184726 test-keys
- the kernel is ~55 mb and the ramdisk is ~19.8 mb, both normal sizes for a recovery image.

## what is still unverified

- **boot functionality**: a successful static inspection does not prove the image will boot on a real scg14. it has not been flashed or tested on hardware.
- **partition table**: system/etc/recovery.fstab uses raw block names like /dev/block/sda40 for /data, /dev/block/sda23 for /metadata, and /dev/block/sda32 for /cache. modern samsung dynamic-partition devices usually reference partitions by name /dev/block/by-name/... so if scg14 numbering does not match those exact block numbers, mounts could fail or point at the wrong partition.
- **decryption**: the fstab lists fileencryption=aes-256-xts:aes-256-cts:v2+inlinecrypt_optimized for /data. whether that matches the actual encryption setup on one ui 7.0 for scg14 is unknown until tested.
- **hardware compatibility**: touch, display, storage, and any samsung-specific recovery behavior have not been verified.

## what is missing (and why)

- no recovery.log yet. this file is generated at runtime when twrp actually boots. since boot is unverified, there is no log to include. once someone tests it, the recovery.log from /tmp/ will be the single most useful piece of feedback.

## bottom line

the build contains a genuine arm64 twrp recovery binary, the complete twrp interface assets, and correct scg14 device identity. the partition table is plausible but unverified, and boot behavior is still completely untested.

please treat this as a build artifact and reference, not a working recovery, until someone with a spare scg14 verifies it on real hardware.
