# Specification Parser Skill

This skill provides expertise in parsing eBike specification CSV files and generating structured Markdown documentation.

## Expertise Domain

- CSV file format understanding (eBike specification standard)
- Data extraction and validation
- Structured Markdown generation
- Chinese/English mixed text handling

## CSV Specification Format

### Required Fields

The specification CSV must contain these mandatory fields:

| Field Name (Chinese) | Field Name (English) | Type | Example |
|---------------------|---------------------|------|---------|
| 规格书号 | spec_number | String | 86XC52A00755N0101W (V00) |
| 客户名称 | customer_name | String | 富士达自行车 |
| 仪表型号 | product_model | String | KD86_CAN |
| 协议类型 | protocol_type | String | CAN-溧水协议 |
| 芯片平台 | chip_platform | String | ESP32S3 |

### Optional Fields

| Field Name | Type | Example |
|-----------|------|---------|
| 屏幕类型 | String | TFT彩屏（LVGL） |
| 屏幕尺寸 | String | 2.4寸 |
| 通信接口 | String | CAN |
| 固件版本 | String | V1.11 |
| 特殊要求 | Text | 双驱、双电池、巡航功能 |

### Parameter Fields

Parameters are typically in key-value format within the CSV:

- 速度参数 (Speed): 最大速度、速度单位
- 电池参数 (Battery): 电压范围、电量显示、低电报警
- 助力档位 (Assist Levels): 档位数量、各档功率
- 驱动配置 (Drive): 驱动类型、电机功率
- UI定制 (UI): Logo文件、启动动画、背光控制

## Parsing Process

### Step 1: File Validation

```python
def validate_csv_file(csv_path: str) -> tuple[bool, str]:
    """
    Validate CSV file exists and is readable
    
    Returns:
        (is_valid, error_message)
    """
    if not os.path.exists(csv_path):
        return False, f"文件不存在: {csv_path}"
    
    if not csv_path.endswith('.csv'):
        return False, "文件格式错误，必须是 .csv 文件"
    
    try:
        with open(csv_path, 'r', encoding='utf-8-sig') as f:
            # Try reading first line
            f.readline()
        return True, ""
    except UnicodeDecodeError:
        try:
            with open(csv_path, 'r', encoding='gbk') as f:
                f.readline()
            return True, ""
        except Exception as e:
            return False, f"文件编码错误: {str(e)}"
    except Exception as e:
        return False, f"文件读取错误: {str(e)}"
```

### Step 2: CSV Parsing

```python
import csv
from typing import Dict, Any

def parse_csv(csv_path: str) -> Dict[str, Any]:
    """
    Parse specification CSV file
    
    Returns:
        spec_data: Dictionary containing parsed specification
    """
    spec_data = {
        'basic_info': {},
        'hardware_info': {},
        'protocol_params': {},
        'special_requirements': []
    }
    
    # Try different encodings
    encodings = ['utf-8-sig', 'utf-8', 'gbk', 'gb2312']
    
    for encoding in encodings:
        try:
            with open(csv_path, 'r', encoding=encoding, newline='') as f:
                reader = csv.reader(f)
                rows = list(reader)
                
                # Parse based on actual format
                # Format 1: Key-Value pairs (most common)
                for row in rows:
                    if len(row) >= 2:
                        key = row[0].strip()
                        value = row[1].strip()
                        
                        # Categorize fields
                        if key in ['规格书号', 'spec_number']:
                            spec_data['basic_info']['spec_number'] = value
                        elif key in ['客户名称', 'customer_name']:
                            spec_data['basic_info']['customer_name'] = value
                        # ... handle all fields
                
                return spec_data
        except Exception:
            continue
    
    raise ValueError("无法解析CSV文件，尝试了所有编码")
```

### Step 3: Data Validation

```python
def validate_spec_data(spec_data: Dict[str, Any]) -> tuple[bool, list[str]]:
    """
    Validate required fields are present
    
    Returns:
        (is_valid, missing_fields)
    """
    required_fields = [
        'spec_number',
        'customer_name', 
        'product_model',
        'protocol_type',
        'chip_platform'
    ]
    
    missing = []
    basic_info = spec_data.get('basic_info', {})
    
    for field in required_fields:
        if field not in basic_info or not basic_info[field]:
            missing.append(field)
    
    return len(missing) == 0, missing
```

### Step 4: Markdown Generation

```python
def generate_spec_markdown(spec_data: Dict[str, Any]) -> str:
    """
    Generate structured Markdown document from parsed data
    
    Returns:
        markdown_content: Well-formatted Markdown string
    """
    basic = spec_data['basic_info']
    hardware = spec_data['hardware_info']
    protocol = spec_data['protocol_params']
    special = spec_data['special_requirements']
    
    md = f"""# 规格书解析 - {basic['spec_number']}

## 基本信息
- **规格书号**: {basic['spec_number']}
- **客户名称**: {basic['customer_name']}
- **仪表型号**: {basic['product_model']}
- **协议类型**: {basic['protocol_type']}
- **创建日期**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

## 硬件信息
- **芯片平台**: {hardware.get('chip_platform', '未指定')}
- **屏幕类型**: {hardware.get('screen_type', '未指定')}
- **通信接口**: {hardware.get('interface', '未指定')}
- **屏幕尺寸**: {hardware.get('screen_size', '未指定')}

## 协议参数

"""
    
    # Add protocol parameters by category
    if 'speed' in protocol:
        md += "### 速度参数\n"
        for k, v in protocol['speed'].items():
            md += f"- **{k}**: {v}\n"
        md += "\n"
    
    if 'battery' in protocol:
        md += "### 电池参数\n"
        for k, v in protocol['battery'].items():
            md += f"- **{k}**: {v}\n"
        md += "\n"
    
    # ... more sections
    
    if special:
        md += "## 特殊要求\n"
        for req in special:
            md += f"- {req}\n"
    
    return md
```

## Error Handling

### Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| 文件编码错误 | CSV saved in wrong encoding | Try UTF-8-BOM, GBK, GB2312 |
| 缺少必填字段 | Incomplete specification | Prompt user for missing fields |
| 格式不统一 | Different CSV layouts | Support multiple parsing strategies |
| 中文乱码 | Encoding mismatch | Auto-detect encoding with chardet |

### Encoding Detection

```python
import chardet

def detect_encoding(file_path: str) -> str:
    """
    Auto-detect file encoding
    """
    with open(file_path, 'rb') as f:
        raw_data = f.read()
        result = chardet.detect(raw_data)
        return result['encoding']
```

## Output Format

### Markdown Structure

The generated Markdown should follow this structure:

```markdown
# 规格书解析 - {spec_number}

## 基本信息
- Required fields listed

## 硬件信息
- Hardware configuration

## 协议参数
### 速度参数
### 电池参数
### 助力档位
### 驱动配置

## 特殊要求
- List of special requirements

## 其他说明
- Additional notes
```

### File Naming

Generated file: `{spec_number}_规格书解析.md`

Example: `86XC52A00755N0101W (V00)_规格书解析.md`

## Best Practices

1. **Always try multiple encodings** - Chinese text may be in UTF-8, GBK, or GB2312
2. **Validate before processing** - Check required fields before generating Markdown
3. **Preserve original values** - Don't modify specification values during parsing
4. **Handle missing data gracefully** - Use "未指定" (Not specified) for optional fields
5. **Format consistently** - Use consistent Markdown formatting for readability
6. **Include timestamps** - Add parsing timestamp to track when file was processed

## Integration Points

This skill is typically used in Step 1 of the test submission workflow:

```python
# Load skill
load_skill("spec-parser")

# Parse specification
spec_data = parse_csv("temp/specification.csv")

# Validate
is_valid, missing = validate_spec_data(spec_data)

if not is_valid:
    print(f"缺少必填字段: {', '.join(missing)}")
    # Prompt user for missing fields

# Generate Markdown
markdown_content = generate_spec_markdown(spec_data)

# Save output
save_file(f"temp/{spec_data['spec_number']}_规格书解析.md", markdown_content)
```

## Testing Checklist

Before deploying, verify:

- ✅ Can parse UTF-8 encoded CSV
- ✅ Can parse GBK encoded CSV
- ✅ Handles Chinese characters correctly
- ✅ Validates required fields
- ✅ Generates well-formatted Markdown
- ✅ Handles missing optional fields
- ✅ File paths work on Windows
- ✅ Error messages are clear and actionable
