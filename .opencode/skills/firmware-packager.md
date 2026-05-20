# Firmware Packager Skill

This skill provides expertise in firmware packaging, renaming, checksum generation, and archiving for eBike display products, with special handling for KD86 ESP32S3 projects.

## Expertise Domain

- Firmware file collection and packaging
- Platform-specific formats (ZIP for ESP32, HEX for AT32/STM32)
- Standardized naming conventions
- Checksum calculation (MD5, SHA256)
- Firmware metadata generation

## Platform-Specific Handling

### KD86 (ESP32S3) - ZIP Package Format

ESP32S3 firmware requires multiple files to be packaged together:

```python
def collect_esp32_firmware_files(build_path: str) -> Dict:
    """
    Collect all firmware files needed for ESP32S3
    
    Args:
        build_path: Path to build/ directory
    
    Returns:
        files: {
            'main': str,          # Main firmware .bin
            'bootloader': str,    # Bootloader .bin
            'partition': str,     # Partition table .bin
            'ota_data': str,      # OTA data (optional)
        }
    """
    import glob
    
    files = {}
    
    # Main firmware (project_name.bin)
    main_bins = glob.glob(os.path.join(build_path, '*.bin'))
    # Filter out bootloader and partition files
    main_bins = [f for f in main_bins 
                 if 'bootloader' not in f.lower() 
                 and 'partition' not in f.lower()
                 and 'ota_data' not in f.lower()]
    
    if main_bins:
        files['main'] = main_bins[0]
    else:
        raise FileNotFoundError("Main firmware .bin not found")
    
    # Bootloader
    bootloader_path = os.path.join(build_path, 'bootloader', 'bootloader.bin')
    if os.path.exists(bootloader_path):
        files['bootloader'] = bootloader_path
    
    # Partition table
    partition_path = os.path.join(build_path, 'partition_table', 
                                  'partition-table.bin')
    if os.path.exists(partition_path):
        files['partition'] = partition_path
    
    # OTA data initial (optional)
    ota_data_path = os.path.join(build_path, 'ota_data_initial.bin')
    if os.path.exists(ota_data_path):
        files['ota_data'] = ota_data_path
    
    return files


def package_esp32_firmware(build_path: str, 
                          firmware_name: str,
                          output_dir: str) -> str:
    """
    Package ESP32 firmware files into ZIP archive
    
    Args:
        build_path: Build directory containing .bin files
        firmware_name: Name for output ZIP (without .zip)
        output_dir: Where to save the ZIP file
    
    Returns:
        zip_path: Path to created ZIP file
    """
    import zipfile
    
    # Collect files
    files = collect_esp32_firmware_files(build_path)
    
    # Create ZIP
    zip_path = os.path.join(output_dir, f"{firmware_name}.zip")
    
    print(f"📦 Creating firmware package: {firmware_name}.zip")
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add main firmware
        if 'main' in files:
            arcname = os.path.basename(files['main'])
            zipf.write(files['main'], arcname)
            print(f"   + {arcname}")
        
        # Add bootloader
        if 'bootloader' in files:
            zipf.write(files['bootloader'], 'bootloader.bin')
            print(f"   + bootloader.bin")
        
        # Add partition table
        if 'partition' in files:
            zipf.write(files['partition'], 'partition-table.bin')
            print(f"   + partition-table.bin")
        
        # Add OTA data if present
        if 'ota_data' in files:
            zipf.write(files['ota_data'], 'ota_data_initial.bin')
            print(f"   + ota_data_initial.bin")
        
        # Add flash instructions (optional)
        flash_instructions = generate_flash_instructions(files)
        zipf.writestr('FLASH_INSTRUCTIONS.txt', flash_instructions)
        print(f"   + FLASH_INSTRUCTIONS.txt")
    
    return zip_path


def generate_flash_instructions(files: Dict) -> str:
    """
    Generate instructions for flashing firmware
    """
    instructions = """# ESP32S3 固件烧录说明

## 使用 ESP-IDF 烧录

```bash
idf.py -p COM3 flash
```

## 使用 esptool.py 烧录

```bash
esptool.py --chip esp32s3 --port COM3 --baud 921600 write_flash \\
"""
    
    if 'bootloader' in files:
        instructions += "  0x0 bootloader.bin \\\n"
    
    if 'partition' in files:
        instructions += "  0x8000 partition-table.bin \\\n"
    
    if 'ota_data' in files:
        instructions += "  0xd000 ota_data_initial.bin \\\n"
    
    if 'main' in files:
        instructions += f"  0x10000 {os.path.basename(files['main'])}\n"
    
    instructions += """
```

## 注意事项

1. 确认串口号 (COM3 / /dev/ttyUSB0)
2. 按住 BOOT 按钮,点击 RESET 按钮进入下载模式
3. 等待烧录完成后,点击 RESET 按钮重启设备
4. 打开串口监视器查看启动日志

## 端口配置

- 波特率: 921600 (烧录) / 115200 (监视器)
- 数据位: 8
- 停止位: 1
- 校验位: None
"""
    
    return instructions
```

### AT32/STM32 - HEX/BIN Format

```python
def package_at32_firmware(build_path: str,
                         firmware_name: str, 
                         output_dir: str) -> str:
    """
    Handle AT32/STM32 firmware (single .hex or .bin file)
    
    Args:
        build_path: Build output directory
        firmware_name: Name for output file (without extension)
        output_dir: Where to save the file
    
    Returns:
        firmware_path: Path to firmware file
    """
    import glob
    import shutil
    
    # Look for .hex file first
    hex_files = glob.glob(os.path.join(build_path, '*.hex'))
    
    if hex_files:
        source = hex_files[0]
        dest = os.path.join(output_dir, f"{firmware_name}.hex")
        shutil.copy2(source, dest)
        print(f"📦 Copied firmware: {firmware_name}.hex")
        return dest
    
    # Fallback to .bin
    bin_files = glob.glob(os.path.join(build_path, '*.bin'))
    
    if bin_files:
        source = bin_files[0]
        dest = os.path.join(output_dir, f"{firmware_name}.bin")
        shutil.copy2(source, dest)
        print(f"📦 Copied firmware: {firmware_name}.bin")
        return dest
    
    raise FileNotFoundError("No firmware file (.hex or .bin) found")
```

## Firmware Naming Convention

### Standard Format

```
{PRODUCT}-{TYPE}-{SPEC_SHORT}-{VERSION}-{DATE}.{EXT}
```

**Components**:
- `PRODUCT`: Product code (e.g., KD86, KD226)
- `TYPE`: Chip type indicator (C=ESP32, A=AT32, S=STM32)
- `SPEC_SHORT`: Shortened spec number (first 10 chars or simplified)
- `VERSION`: Firmware version (e.g., V2.08.00-02.00)
- `DATE`: Build date (YYYY-MM-DD_HH-MM)
- `EXT`: Extension (zip, hex, bin)

### Examples

```python
def generate_firmware_name(spec_data: Dict, chip_platform: str) -> str:
    """
    Generate standardized firmware filename
    
    Args:
        spec_data: Specification data dictionary
        chip_platform: Chip platform (ESP32S3, AT32F413, etc.)
    
    Returns:
        firmware_name: Filename without extension
    """
    from datetime import datetime
    
    # Product code
    product_model = spec_data['product_model']  # e.g., KD86_CAN
    product_code = product_model.split('_')[0]  # KD86
    
    # Chip type indicator
    if 'ESP32' in chip_platform.upper():
        chip_type = 'C'  # C for ESP32
    elif 'AT32' in chip_platform.upper():
        chip_type = 'A'  # A for AT32
    elif 'STM32' in chip_platform.upper():
        chip_type = 'S'  # S for STM32
    else:
        chip_type = 'X'  # Unknown
    
    # Shortened spec number
    spec_number = spec_data['spec_number']
    # Extract meaningful part (e.g., 755-01W from 86XC52A00755N0101W)
    # This is project-specific, adjust as needed
    spec_short = extract_spec_short(spec_number)
    
    # Version
    version = spec_data.get('firmware_version', 'V1.0.0')
    # Format: V2.08.00-02.00 or similar
    version_clean = version.replace('.', '-').replace('V', 'V')
    
    # Date
    date_str = datetime.now().strftime('%Y-%m-%d_%H-%M')
    
    # Combine
    firmware_name = f"{product_code}-{chip_type}-{spec_short}-{version_clean}-{date_str}"
    
    return firmware_name


def extract_spec_short(spec_number: str) -> str:
    """
    Extract shortened version of spec number
    
    Examples:
        86XC52A00755N0101W (V00) -> 755-01W
        KD86-2024-001 -> 2024-001
    """
    import re
    
    # Try to find pattern like 755N0101W
    match = re.search(r'(\d{3})N(\d{2})(\d{2})([A-Z])', spec_number)
    if match:
        # 755N0101W -> 755-01W
        return f"{match.group(1)}-{match.group(2)}{match.group(4)}"
    
    # Fallback: take first 10 characters
    return spec_number[:10].replace(' ', '-')
```

**Generated Examples**:
- `KD86-C-755-01W-V2-08-00-02-00-2024-10-21_13-32.zip`
- `KD226-A-2024-001-V1-0-0-2024-10-22_09-15.hex`

## Checksum Calculation

```python
def calculate_checksums(file_path: str) -> Dict[str, str]:
    """
    Calculate MD5 and SHA256 checksums for firmware file
    
    Args:
        file_path: Path to firmware file
    
    Returns:
        checksums: {
            'md5': str,
            'sha256': str,
            'size': int,
            'size_mb': float
        }
    """
    import hashlib
    
    print(f"🔐 Calculating checksums...")
    
    # Read file in binary mode
    with open(file_path, 'rb') as f:
        file_data = f.read()
    
    # Calculate hashes
    md5_hash = hashlib.md5(file_data).hexdigest()
    sha256_hash = hashlib.sha256(file_data).hexdigest()
    
    # File size
    size = len(file_data)
    size_mb = size / (1024 * 1024)
    
    print(f"   MD5: {md5_hash}")
    print(f"   SHA256: {sha256_hash}")
    print(f"   Size: {size_mb:.2f} MB")
    
    return {
        'md5': md5_hash,
        'sha256': sha256_hash,
        'size': size,
        'size_mb': round(size_mb, 2)
    }


def generate_checksum_file(firmware_path: str, checksums: Dict) -> str:
    """
    Generate checksum file alongside firmware
    
    Args:
        firmware_path: Path to firmware file
        checksums: Checksum dictionary from calculate_checksums()
    
    Returns:
        checksum_file_path: Path to generated checksum file
    """
    checksum_file = firmware_path + '.sha256'
    
    firmware_name = os.path.basename(firmware_path)
    
    content = f"""# Firmware Checksum Verification

File: {firmware_name}
Size: {checksums['size_mb']} MB ({checksums['size']} bytes)

MD5:    {checksums['md5']}
SHA256: {checksums['sha256']}

## Verification Instructions

### Windows (PowerShell)
```powershell
# MD5
Get-FileHash -Algorithm MD5 {firmware_name}

# SHA256
Get-FileHash -Algorithm SHA256 {firmware_name}
```

### Linux/Mac
```bash
# MD5
md5sum {firmware_name}

# SHA256
sha256sum {firmware_name}
```

Compare the output with the values above to verify file integrity.
"""
    
    with open(checksum_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return checksum_file
```

## Firmware Metadata

```python
def generate_firmware_metadata(spec_data: Dict,
                              firmware_path: str,
                              checksums: Dict,
                              build_info: Dict) -> Dict:
    """
    Generate complete firmware metadata
    
    Args:
        spec_data: Order specification
        firmware_path: Path to packaged firmware
        checksums: Checksum dictionary
        build_info: Build information (compiler version, etc.)
    
    Returns:
        metadata: Complete firmware information dictionary
    """
    from datetime import datetime
    
    metadata = {
        # Basic info
        'firmware_name': os.path.basename(firmware_path),
        'firmware_path': firmware_path,
        'relative_path': os.path.join('固件', os.path.basename(firmware_path)),
        
        # File info
        'format': os.path.splitext(firmware_path)[1][1:],  # zip, hex, bin
        'size': checksums['size'],
        'size_mb': checksums['size_mb'],
        
        # Checksums
        'md5': checksums['md5'],
        'sha256': checksums['sha256'],
        
        # Timestamps
        'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'build_timestamp': datetime.now().isoformat(),
        
        # Build info
        'compiler': build_info.get('compiler', 'Unknown'),
        'compiler_version': build_info.get('version', 'Unknown'),
        'optimization': build_info.get('optimization', '-O2'),
        
        # Order info
        'spec_number': spec_data['spec_number'],
        'firmware_version': spec_data.get('firmware_version', 'V1.0'),
        'chip_platform': spec_data['chip_platform'],
        
        # Package contents (for ZIP)
        'included_files': build_info.get('included_files', [])
    }
    
    return metadata


def save_metadata_json(metadata: Dict, output_path: str):
    """
    Save metadata as JSON file
    """
    import json
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print(f"💾 Metadata saved: {os.path.basename(output_path)}")
```

## Complete Packaging Workflow

```python
def package_firmware_complete(spec_data: Dict,
                             build_path: str,
                             output_dir: str,
                             chip_platform: str) -> Dict:
    """
    Complete firmware packaging workflow
    
    Args:
        spec_data: Order specification
        build_path: Build output directory
        output_dir: Where to save packaged firmware
        chip_platform: Chip platform (ESP32S3, AT32F413, etc.)
    
    Returns:
        result: {
            'firmware_path': str,
            'metadata': Dict,
            'checksum_file': str
        }
    """
    # Step 1: Generate firmware name
    firmware_name = generate_firmware_name(spec_data, chip_platform)
    
    # Step 2: Package based on platform
    if 'ESP32' in chip_platform.upper():
        firmware_path = package_esp32_firmware(build_path, 
                                              firmware_name, 
                                              output_dir)
        # Get included files for metadata
        files = collect_esp32_firmware_files(build_path)
        included_files = [os.path.basename(f) for f in files.values()]
        
    elif 'AT32' in chip_platform.upper() or 'STM32' in chip_platform.upper():
        firmware_path = package_at32_firmware(build_path,
                                             firmware_name,
                                             output_dir)
        included_files = [os.path.basename(firmware_path)]
    
    else:
        raise ValueError(f"Unsupported chip platform: {chip_platform}")
    
    # Step 3: Calculate checksums
    checksums = calculate_checksums(firmware_path)
    
    # Step 4: Generate checksum file
    checksum_file = generate_checksum_file(firmware_path, checksums)
    
    # Step 5: Generate metadata
    build_info = {
        'compiler': 'ESP-IDF' if 'ESP32' in chip_platform else 'Keil',
        'version': '5.1.2' if 'ESP32' in chip_platform else 'Unknown',
        'optimization': '-O2 -DNDEBUG',
        'included_files': included_files
    }
    
    metadata = generate_firmware_metadata(spec_data,
                                         firmware_path,
                                         checksums,
                                         build_info)
    
    # Step 6: Save metadata JSON
    metadata_path = firmware_path + '.json'
    save_metadata_json(metadata, metadata_path)
    
    # Complete
    print(f"\n✅ Firmware packaged successfully")
    print(f"   File: {os.path.basename(firmware_path)}")
    print(f"   Size: {metadata['size_mb']} MB")
    print(f"   MD5: {metadata['md5']}")
    
    return {
        'firmware_path': firmware_path,
        'metadata': metadata,
        'checksum_file': checksum_file
    }
```

## Best Practices

1. **Always calculate checksums** - Essential for integrity verification
2. **Include flash instructions** - Help test engineers flash firmware correctly
3. **Use standardized naming** - Makes firmware files easily identifiable
4. **Generate metadata files** - Preserve build information
5. **Verify package contents** - Ensure all required files are included
6. **Test package extraction** - Verify ZIP files are valid
7. **Document special requirements** - Note any special flash procedures

## Integration Example

```python
# Load skill
load_skill("firmware-packager")

# After successful compilation
spec_data = {
    'spec_number': '86XC52A00755N0101W (V00)',
    'product_model': 'KD86_CAN',
    'chip_platform': 'ESP32S3',
    'firmware_version': 'V2.08.00-02.00'
}

build_path = "C:/project/build"
output_dir = "C:/自动提测订单/KD86_CAN/富士达/订单123/固件"

# Package firmware
result = package_firmware_complete(spec_data,
                                  build_path,
                                  output_dir,
                                  'ESP32S3')

# Use metadata in test info document
firmware_info = result['metadata']
print(f"Firmware ready: {firmware_info['firmware_name']}")
```

## Testing Checklist

- ✅ ESP32 ZIP packages contain all required files
- ✅ AT32/STM32 HEX/BIN files copied correctly
- ✅ Firmware names follow standard format
- ✅ Checksums are correct and reproducible
- ✅ Metadata JSON is valid and complete
- ✅ Flash instructions are clear and accurate
- ✅ ZIP files extract without errors
- ✅ File paths work on Windows
- ✅ Handles Chinese characters in paths
