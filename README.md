# Hackintosh

Starter repository for creating OpenCore EFI templates on unsupported PC hardware.

## NVIDIA RTX + Intel Core i7 iGPU support

> Important: macOS does **not** provide native driver support for NVIDIA RTX GPUs.
> For most Hackintosh builds, RTX must be disabled and Intel iGPU used for graphics acceleration.

This repo includes a generator that creates a baseline `config.plist` for that setup.

## macOS Tahoe support

Yes — the generator now has a Tahoe target profile.

Use `--target-macos tahoe` to generate a config with Tahoe-oriented defaults and compatibility notes. This is still a **baseline**: you must add your own ACPI tables, SMBIOS values, USB map, and kext versions that match your motherboard/laptop.

## Usage

Generate a sample OpenCore config for Tahoe:

```bash
python3 tools/generate_opencore_config.py \
  --cpu-gen cometlake \
  --smbios iMac20,1 \
  --target-macos tahoe \
  --output efi/opencore-config.plist
```

Supported `--cpu-gen` values:

- `coffeelake`
- `cometlake`
- `rocketlake`

Supported `--target-macos` values:

- `sonoma`
- `sequoia`
- `tahoe`

## Next steps after generation

1. Replace placeholder SMBIOS values (`MLB`, serial, UUID) with generated values.
2. Add matching ACPI tables (`SSDT-EC-USBX.aml`, `SSDT-DGPU-OFF.aml`, `SSDT-PLUG.aml`).
3. Add required kext files and UEFI drivers to your EFI folder.
4. Build your USB map and board-specific quirk settings.
5. Use the latest stable OpenCore + latest Lilu/WhateverGreen when targeting Tahoe.

The generated plist is a starting point, not a drop-in final EFI.
