#!/usr/bin/env python3
import os
import shutil
import subprocess

DEVICE = "scg14"
VENDOR = "samsung"
OUT_DIR = f"device/{VENDOR}/{DEVICE}"

# Try to locate adb.exe automatically
ADB_CANDIDATES = [
    "adb",
    r"C:\Users\Krystal\Desktop\Technical\platform-tools-latest-windows\platform-tools\adb.exe",
    shutil.which("adb"),
]

def find_adb():
    for path in ADB_CANDIDATES:
        if path and os.path.exists(path):
            return path
    return None

ADB = find_adb()

def get_partitions():
    if not ADB:
        print("[!] adb.exe not found. Skipping partition dump.")
        return {}
    try:
        out = subprocess.check_output(
            [ADB, "shell", "ls", "-la", "/dev/block/by-name/"],
            stderr=subprocess.DEVNULL,
        ).decode()
        parts = {}
        for line in out.splitlines():
            if "->" in line:
                tokens = line.split()
                if len(tokens) >= 3:
                    name = tokens[-3]
                    path = tokens[-1]
                    parts[name] = path
        print(f"[+] Found {len(parts)} partitions via ADB.")
        return parts
    except Exception as e:
        print(f"[!] ADB failed: {e}")
        return {}

def write_boardconfig():
    with open(f"{OUT_DIR}/BoardConfig.mk", "w") as f:
        f.write(f"""DEVICE_PATH := device/{VENDOR}/{DEVICE}

TARGET_ARCH := arm64
TARGET_ARCH_VARIANT := armv8-a
TARGET_CPU_ABI := arm64-v8a
TARGET_CPU_ABI2 :=
TARGET_CPU_VARIANT := generic
TARGET_CPU_VARIANT_RUNTIME := kryo
TARGET_2ND_ARCH := arm
TARGET_2ND_ARCH_VARIANT := armv7-a-neon
TARGET_2ND_CPU_ABI := armeabi-v7a
TARGET_2ND_CPU_ABI2 := armeabi
TARGET_2ND_CPU_VARIANT := generic
TARGET_2ND_CPU_VARIANT_RUNTIME := kryo

TARGET_BOARD_PLATFORM := lahaina
TARGET_BOOTLOADER_BOARD_NAME := {DEVICE}
TARGET_USES_64_BIT_BINDER := true

BOARD_KERNEL_CMDLINE := console=ttyMSM0,115200n8 androidboot.hardware=qcom androidboot.console=ttyMSM0
BOARD_KERNEL_BASE := 0x00000000
BOARD_KERNEL_PAGESIZE := 4096
BOARD_KERNEL_OFFSET := 0x00008000

BOARD_BOOTIMAGE_PARTITION_SIZE := 100663296
BOARD_RECOVERYIMAGE_PARTITION_SIZE := 100663296
BOARD_SYSTEMIMAGE_PARTITION_SIZE := 4294967296
BOARD_VENDORIMAGE_PARTITION_SIZE := 1073741824

BOARD_SUPER_PARTITION_SIZE := 9126805504
BOARD_SUPER_PARTITION_GROUPS := qti_dynamic_partitions
BOARD_QTI_DYNAMIC_PARTITIONS_SIZE := 9122611200
BOARD_QTI_DYNAMIC_PARTITIONS_PARTITION_LIST := system vendor product odm

TARGET_RECOVERY_PIXEL_FORMAT := "RGBX_8888"
TARGET_RECOVERY_FSTAB := $(DEVICE_PATH)/recovery.fstab

TW_THEME := portrait_hdpi
TW_INCLUDE_CRYPTO := true
TW_INCLUDE_FBE := true
TW_INCLUDE_FBE_METADATA_DECRYPT := true
TW_USE_FSCRYPT_POLICY := 2
TW_EXCLUDE_DEFAULT_USB_INIT := true
TW_INCLUDE_NTFS_3G := true
TW_INCLUDE_FUSE_EXFAT := true
TW_INCLUDE_FUSE_NTFS := true
TW_HAS_DOWNLOAD_MODE := true
TW_INPUT_BLACKLIST := "hbtp_vm"
TW_BRIGHTNESS_PATH := "/sys/class/backlight/panel0-backlight/brightness"
TW_MAX_BRIGHTNESS := 2047
TW_DEFAULT_BRIGHTNESS := 1200
TW_NO_SCREEN_BLANK := true

TW_CRYPTO_USE_SYSTEM_VOLD := true
TW_SKIP_COMPATIBILITY_CHECK := true
TW_ENABLE_FS_COMPRESSION := true
TARGET_USES_MKE2FS := true
""")
    print(f"[+] Wrote {OUT_DIR}/BoardConfig.mk")

def write_fstab(parts):
    data_path = parts.get("userdata", "/dev/block/bootdevice/by-name/userdata")
    meta_path = parts.get("metadata", "/dev/block/bootdevice/by-name/metadata")
    cache_path = parts.get("cache", "/dev/block/bootdevice/by-name/cache")

    fstab = f"""# Android fstab file
/system_root  /system_root  ext4  ro,barrier=1  wait,slotselect,avb=vbmeta,logical,first_stage_mount
/vendor       /vendor       ext4  ro,barrier=1  wait,slotselect,avb,logical,first_stage_mount
/odm          /odm          ext4  ro,barrier=1  wait,slotselect,avb,logical,first_stage_mount
/product      /product      ext4  ro,barrier=1  wait,slotselect,avb,logical,first_stage_mount

{data_path}  /data  f2fs  rw,lazytime  wait,check,formattable,fileencryption=aes-256-xts:aes-256-cts:v2+inlinecrypt_optimized,keydirectory=/metadata/vold/metadata_encryption
{meta_path}  /metadata  ext4  ro  wait
{cache_path}  /cache  ext4  rw  wait,check,formattable

/dev/block/mmcblk1p1  /external_sd  vfat  rw  wait
/dev/block/sda1       /usb_otg      vfat  rw  wait
"""
    with open(f"{OUT_DIR}/recovery.fstab", "w") as f:
        f.write(fstab)
    print(f"[+] Wrote {OUT_DIR}/recovery.fstab")

def write_twrp_mk():
    with open(f"{OUT_DIR}/twrp_{DEVICE}.mk", "w") as f:
        f.write(f"""$(call inherit-product, $(SRC_TARGET_DIR)/product/base.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/embedded.mk)

PRODUCT_DEVICE := {DEVICE}
PRODUCT_NAME := twrp_{DEVICE}
PRODUCT_BRAND := {VENDOR}
PRODUCT_MODEL := SCG14
PRODUCT_MANUFACTURER := {VENDOR}

PRODUCT_SHIPPING_API_LEVEL := 31
PRODUCT_USE_DYNAMIC_PARTITIONS := true

PRODUCT_PACKAGES += \\
    twrp

PRODUCT_COPY_FILES += \\
    $(LOCAL_PATH)/recovery.fstab:$(TARGET_COPY_OUT_RECOVERY)/root/system/etc/recovery.fstab
""")
    print(f"[+] Wrote {OUT_DIR}/twrp_{DEVICE}.mk")

def write_products():
    with open(f"{OUT_DIR}/AndroidProducts.mk", "w") as f:
        f.write(f"""PRODUCT_MAKEFILES := \\
    $(LOCAL_DIR)/twrp_{DEVICE}.mk

COMMON_LUNCH_CHOICES := \\
    twrp_{DEVICE}-eng
""")
    print(f"[+] Wrote {OUT_DIR}/AndroidProducts.mk")

def write_device_mk():
    with open(f"{OUT_DIR}/device.mk", "w") as f:
        f.write(f"""LOCAL_PATH := device/{VENDOR}/{DEVICE}
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/base.mk)
$(call inherit-product-if-exists, $(LOCAL_PATH)/twrp_{DEVICE}.mk)
""")
    print(f"[+] Wrote {OUT_DIR}/device.mk")

if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    print(f"[*] Generating device tree for {DEVICE}...")
    parts = get_partitions()
    if not parts:
        print("[!] No partitions found. Creating static fstab anyway.")
    write_boardconfig()
    write_fstab(parts)
    write_twrp_mk()
    write_products()
    write_device_mk()
    print(f"[+] Done. Tree is at {OUT_DIR}")