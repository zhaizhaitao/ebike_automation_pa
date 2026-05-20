"""
CSV Specification Parser

Parse eBike specification CSV files and generate structured Markdown documentation.
"""

import os
import csv
from typing import Dict, Any, Tuple, List
from datetime import datetime


def detect_encoding(file_path: str) -> str:
    """
    Try to detect file encoding
    
    Returns:
        encoding: Detected encoding (utf-8-sig, gbk, gb2312)
    """
    encodings = ['utf-8-sig', 'utf-8', 'gbk', 'gb2312']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                f.read()
            return encoding
        except (UnicodeDecodeError, LookupError):
            continue
    
    return 'utf-8'  # Fallback


def parse_csv(csv_path: str) -> Dict[str, Any]:
    """
    Parse specification CSV file
    
    Args:
        csv_path: Path to CSV file
    
    Returns:
        spec_data: Dictionary containing parsed specification
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    
    # Detect encoding
    encoding = detect_encoding(csv_path)
    
    spec_data = {
        'basic_info': {},
        'hardware_info': {},
        'protocol_params': {},
        'special_requirements': []
    }
    
    # Parse CSV (assuming key-value format)
    with open(csv_path, 'r', encoding=encoding, newline='') as f:
        reader = csv.reader(f)
        
        for row in reader:
            if len(row) >= 2:
                key = row[0].strip()
                value = row[1].strip() if row[1] else ''
                
                # Map to categories
                if key in ['规格书号', 'spec_number']:
                    spec_data['basic_info']['spec_number'] = value
                elif key in ['客户名称', 'customer_name']:
                    spec_data['basic_info']['customer_name'] = value
                elif key in ['仪表型号', 'product_model']:
                    spec_data['basic_info']['product_model'] = value
                elif key in ['协议类型', 'protocol_type']:
                    spec_data['basic_info']['protocol_type'] = value
                elif key in ['芯片平台', 'chip_platform']:
                    spec_data['hardware_info']['chip_platform'] = value
                elif key in ['屏幕类型', 'screen_type']:
                    spec_data['hardware_info']['screen_type'] = value
                elif key in ['通信接口', 'interface']:
                    spec_data['hardware_info']['interface'] = value
                elif key in ['屏幕尺寸', 'screen_size']:
                    spec_data['hardware_info']['screen_size'] = value
                elif key in ['固件版本', 'firmware_version']:
                    spec_data['basic_info']['firmware_version'] = value
                elif key in ['特殊要求', 'special_requirements']:
                    # Split by common delimiters
                    if value:
                        reqs = value.replace('、', ',').replace('；', ',').split(',')
                        spec_data['special_requirements'] = [r.strip() for r in reqs if r.strip()]
                else:
                    # Other parameters go to protocol_params
                    spec_data['protocol_params'][key] = value
    
    return spec_data


def validate_spec_data(spec_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate required fields are present
    
    Returns:
        (is_valid, missing_fields)
    """
    required_fields = [
        'spec_number',
        'customer_name',
        'product_model',
        'protocol_type'
    ]
    
    missing = []
    basic_info = spec_data.get('basic_info', {})
    
    for field in required_fields:
        if field not in basic_info or not basic_info[field]:
            missing.append(field)
    
    return len(missing) == 0, missing


def generate_spec_markdown(spec_data: Dict[str, Any]) -> str:
    """
    Generate structured Markdown document from parsed data
    
    Args:
        spec_data: Parsed specification data
    
    Returns:
        markdown_content: Well-formatted Markdown string
    """
    basic = spec_data.get('basic_info', {})
    hardware = spec_data.get('hardware_info', {})
    protocol = spec_data.get('protocol_params', {})
    special = spec_data.get('special_requirements', [])
    
    spec_number = basic.get('spec_number', '未知')
    
    md = f"""# 规格书解析 - {spec_number}

## 基本信息
- **规格书号**: {basic.get('spec_number', '未指定')}
- **客户名称**: {basic.get('customer_name', '未指定')}
- **仪表型号**: {basic.get('product_model', '未指定')}
- **协议类型**: {basic.get('protocol_type', '未指定')}
- **固件版本**: {basic.get('firmware_version', 'V1.0')}
- **创建日期**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

## 硬件信息
- **芯片平台**: {hardware.get('chip_platform', '未指定')}
- **屏幕类型**: {hardware.get('screen_type', '未指定')}
- **通信接口**: {hardware.get('interface', '未指定')}
- **屏幕尺寸**: {hardware.get('screen_size', '未指定')}

"""
    
    # Add protocol parameters
    if protocol:
        md += "## 协议参数\n\n"
        for key, value in protocol.items():
            md += f"- **{key}**: {value}\n"
        md += "\n"
    
    # Add special requirements
    if special:
        md += "## 特殊要求\n\n"
        for req in special:
            md += f"- {req}\n"
        md += "\n"
    
    md += "## 其他说明\n\n"
    md += "（此处可添加补充说明）\n"
    
    return md


def main():
    """Test parser"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python spec_parser.py <csv_file>")
        sys.exit(1)
    
    csv_path = sys.argv[1]
    
    # Parse
    spec_data = parse_csv(csv_path)
    
    # Validate
    is_valid, missing = validate_spec_data(spec_data)
    
    if not is_valid:
        print(f"❌ Missing required fields: {', '.join(missing)}")
        sys.exit(1)
    
    # Generate Markdown
    markdown = generate_spec_markdown(spec_data)
    
    # Save
    output_path = csv_path.replace('.csv', '_规格书解析.md')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(markdown)
    
    print(f"✅ Specification parsed successfully")
    print(f"   Output: {output_path}")


if __name__ == '__main__':
    main()
