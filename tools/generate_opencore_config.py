#!/usr/bin/env python3
"""Generate a baseline OpenCore config.plist for Intel iGPU-first Hackintosh builds.

This profile is intended for systems with an Intel Core i7 iGPU and an unsupported
NVIDIA RTX dGPU. On macOS, RTX cards have no native drivers, so this template
intentionally disables the RTX card and routes display/acceleration to the iGPU.
"""

from __future__ import annotations

import argparse
import plistlib
from pathlib import Path

IGPU_PLATFORM_IDS = {
    "cometlake": "00009B3E",   # UHD 630 headless/desktop variants can differ by motherboard
    "coffeelake": "00009BC8",  # UHD 630
    "rocketlake": "0000A73E",  # UHD 750
}

MACOS_PROFILES = {
    "sonoma": {
        "name": "macOS Sonoma 14",
        "recommended_smbios": "iMac20,1",
        "secure_boot_model": "Default",
        "extra_boot_args": "",
    },
    "sequoia": {
        "name": "macOS Sequoia 15",
        "recommended_smbios": "iMac20,1",
        "secure_boot_model": "Default",
        "extra_boot_args": "",
    },
    "tahoe": {
        "name": "macOS Tahoe",
        "recommended_smbios": "iMac20,1",
        "secure_boot_model": "Default",
        "extra_boot_args": "",
    },
}


def build_config(cpu_gen: str, smbios: str, output_name: str, macos_target: str) -> dict:
    """Build a minimal OpenCore configuration dictionary."""
    ig_platform_id = IGPU_PLATFORM_IDS[cpu_gen]
    macos_profile = MACOS_PROFILES[macos_target]

    boot_args = "-v keepsyms=1 debug=0x100 alcid=1"
    if macos_profile["extra_boot_args"]:
        boot_args = f"{boot_args} {macos_profile['extra_boot_args']}"

    return {
        "# Notes": [
            "NVIDIA RTX is disabled because macOS has no RTX driver support.",
            "Use Intel iGPU for display acceleration.",
            "Adjust USB map, ACPI patches, and SMBIOS serials before production use.",
            f"Target profile: {macos_profile['name']}.",
            "Use latest OpenCore release and up-to-date Lilu/WhateverGreen for newer macOS versions.",
        ],
        "# Compatibility": {
            "TargetMacOS": macos_profile["name"],
            "RecommendedSMBIOS": macos_profile["recommended_smbios"],
            "OpenCore": "Use latest stable release",
        },
        "ACPI": {
            "Add": [
                {"Comment": "Generic EC/USBX", "Enabled": True, "Path": "SSDT-EC-USBX.aml"},
                {"Comment": "Disable unsupported NVIDIA dGPU", "Enabled": True, "Path": "SSDT-DGPU-OFF.aml"},
                {"Comment": "CPU power management helper", "Enabled": True, "Path": "SSDT-PLUG.aml"},
            ],
            "Delete": [],
            "Patch": [],
            "Quirks": {"FadtEnableReset": True, "NormalizeHeaders": True, "ResetHwSig": False},
        },
        "Booter": {
            "MmioWhitelist": [],
            "Patch": [],
            "Quirks": {
                "DevirtualiseMmio": True,
                "ProvideCustomSlide": True,
                "RebuildAppleMemoryMap": True,
                "SetupVirtualMap": True,
                "SyncRuntimePermissions": True,
            },
        },
        "DeviceProperties": {
            "Add": {
                "PciRoot(0x0)/Pci(0x2,0x0)": {
                    "AAPL,ig-platform-id": bytes.fromhex(ig_platform_id),
                    "framebuffer-patch-enable": b"\x01\x00\x00\x00",
                    "device-id": bytes.fromhex("9B3E0000" if cpu_gen != "rocketlake" else "A73E0000"),
                }
            },
            "Delete": {},
        },
        "Kernel": {
            "Add": [
                {"BundlePath": "Lilu.kext", "Enabled": True, "ExecutablePath": "Contents/MacOS/Lilu", "PlistPath": "Contents/Info.plist"},
                {"BundlePath": "VirtualSMC.kext", "Enabled": True, "ExecutablePath": "Contents/MacOS/VirtualSMC", "PlistPath": "Contents/Info.plist"},
                {"BundlePath": "WhateverGreen.kext", "Enabled": True, "ExecutablePath": "Contents/MacOS/WhateverGreen", "PlistPath": "Contents/Info.plist"},
                {"BundlePath": "AppleALC.kext", "Enabled": True, "ExecutablePath": "Contents/MacOS/AppleALC", "PlistPath": "Contents/Info.plist"},
                {"BundlePath": "IntelMausi.kext", "Enabled": True, "ExecutablePath": "Contents/MacOS/IntelMausi", "PlistPath": "Contents/Info.plist"},
            ],
            "Block": [],
            "Emulate": {},
            "Force": [],
            "Patch": [],
            "Quirks": {"AppleXcpmCfgLock": True, "DisableIoMapper": True, "PanicNoKextDump": True},
            "Scheme": {"KernelArch": "x86_64", "KernelCache": "Auto", "CustomKernel": False},
        },
        "Misc": {
            "Boot": {"HideAuxiliary": False, "PickerMode": "External", "Timeout": 5},
            "Debug": {"AppleDebug": False, "ApplePanic": True, "Target": 67},
            "Security": {
                "AllowSetDefault": True,
                "ScanPolicy": 0,
                "SecureBootModel": macos_profile["secure_boot_model"],
            },
            "Tools": [],
        },
        "NVRAM": {
            "Add": {
                "7C436110-AB2A-4BBB-A880-FE41995C9F82": {
                    "boot-args": boot_args,
                    "csr-active-config": b"\x00\x00\x00\x00",
                    "prev-lang:kbd": "en-US:0",
                },
                "4D1FDA02-38C7-4A6A-9CC6-4BCCA8B38C14": {
                    "revcpu": 0,
                },
            },
            "Delete": {},
            "LegacyOverwrite": False,
            "WriteFlash": True,
        },
        "PlatformInfo": {
            "Automatic": True,
            "Generic": {
                "SystemProductName": smbios,
                "ROM": b"\x11\x22\x33\x44\x55\x66",
                "SystemMemoryStatus": "Auto",
                "MLB": "EDIT-WITH-GENSMBIOS",
                "SystemSerialNumber": "EDIT-WITH-GENSMBIOS",
                "SystemUUID": "EDIT-WITH-GENSMBIOS",
            },
            "UpdateDataHub": True,
            "UpdateNVRAM": True,
            "UpdateSMBIOS": True,
            "UpdateSMBIOSMode": "Create",
        },
        "UEFI": {
            "APFS": {"EnableJumpstart": True, "HideVerbose": False, "MinDate": -1, "MinVersion": -1},
            "Drivers": ["OpenRuntime.efi", "OpenCanopy.efi", "HfsPlus.efi"],
            "Input": {"KeySupport": True, "PointerSupport": True},
            "Quirks": {"ReleaseUsbOwnership": True, "UnblockFsConnect": True},
        },
        "# OutputName": output_name,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a baseline OpenCore config.plist for Intel iGPU + NVIDIA RTX systems."
    )
    parser.add_argument(
        "--cpu-gen",
        choices=sorted(IGPU_PLATFORM_IDS),
        default="cometlake",
        help="Intel CPU generation for iGPU defaults.",
    )
    parser.add_argument(
        "--smbios",
        default="iMac20,1",
        help="SMBIOS model to use as a starting point.",
    )
    parser.add_argument(
        "--target-macos",
        choices=sorted(MACOS_PROFILES),
        default="tahoe",
        help="Tune security/notes for a macOS generation (default: tahoe).",
    )
    parser.add_argument(
        "--output",
        default="efi/opencore-config.plist",
        help="Where to write the generated plist.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = build_config(args.cpu_gen, args.smbios, Path(args.output).name, args.target_macos)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("wb") as f:
        plistlib.dump(config, f, sort_keys=False)

    print(
        f"Generated {output_path} for {args.cpu_gen} with SMBIOS {args.smbios} "
        f"targeting {MACOS_PROFILES[args.target_macos]['name']}"
    )


if __name__ == "__main__":
    main()
