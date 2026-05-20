# ESP32 Builder Skill

This skill provides expertise in ESP32S3 firmware compilation using ESP-IDF, error analysis, and fix suggestions specific to eBike KD86 display projects.

## Expertise Domain

- ESP-IDF build system (v5.1+)
- ESP32S3 chip configuration
- LVGL graphics library integration
- CAN bus communication setup
- Common compilation errors and fixes
- Build optimization for embedded systems

## ESP-IDF Build System

### Environment Setup

```python
import subprocess
import os

def setup_esp_idf_environment() -> bool:
    """
    Verify ESP-IDF environment is properly configured
    
    Returns:
        is_ready: Whether environment is ready for compilation
    """
    # Check if ESP-IDF is installed
    esp_idf_path = os.environ.get('IDF_PATH', 'C:/esp/esp-idf')
    
    if not os.path.exists(esp_idf_path):
        print(f"❌ ESP-IDF not found at: {esp_idf_path}")
        print("Please install ESP-IDF or set IDF_PATH environment variable")
        return False
    
    # Check idf.py is accessible
    try:
        result = subprocess.run(['idf.py', '--version'], 
                              capture_output=True, 
                              text=True,
                              timeout=10)
        
        if result.returncode == 0:
            version = result.stdout.strip()
            print(f"✓ ESP-IDF found: {version}")
            return True
        else:
            print("❌ idf.py command not found")
            print("Run: C:/esp/esp-idf/export.bat")
            return False
            
    except FileNotFoundError:
        print("❌ idf.py not in PATH")
        print("Need to source ESP-IDF environment:")
        print("  Windows: C:\\esp\\esp-idf\\export.bat")
        print("  Linux/Mac: source ~/esp/esp-idf/export.sh")
        return False
```

### Project Structure Validation

```python
def validate_esp32_project(project_path: str) -> tuple[bool, str]:
    """
    Validate project has required ESP-IDF structure
    
    Returns:
        (is_valid, error_message)
    """
    required_files = [
        'CMakeLists.txt',      # Top-level CMake file
        'sdkconfig',           # ESP32 configuration
        'main/CMakeLists.txt', # Main component CMake
        'main/main.c'          # Entry point (or main.cpp)
    ]
    
    missing = []
    
    for file in required_files:
        file_path = os.path.join(project_path, file)
        if not os.path.exists(file_path):
            # For main.c, also check main.cpp
            if file == 'main/main.c':
                cpp_path = os.path.join(project_path, 'main/main.cpp')
                if os.path.exists(cpp_path):
                    continue
            missing.append(file)
    
    if missing:
        return False, f"Missing required files: {', '.join(missing)}"
    
    return True, ""
```

### Compilation Process

```python
def compile_esp32_project(project_path: str, 
                         clean: bool = False,
                         verbose: bool = False) -> Dict:
    """
    Compile ESP32 project using ESP-IDF
    
    Args:
        project_path: Path to ESP-IDF project root
        clean: Whether to clean before building
        verbose: Enable verbose output
    
    Returns:
        result: {
            'success': bool,
            'build_path': str,
            'firmware_files': List[str],
            'error': str,
            'warnings': List[str],
            'duration': float
        }
    """
    import time
    
    start_time = time.time()
    
    # Step 1: Optional clean
    if clean:
        print("🧹 Cleaning build directory...")
        clean_cmd = f'cd "{project_path}" && idf.py fullclean'
        subprocess.run(clean_cmd, shell=True, capture_output=True)
    
    # Step 2: Build
    print("🔨 Compiling ESP32S3 project...")
    
    build_cmd = f'cd "{project_path}" && idf.py build'
    if verbose:
        build_cmd += ' -v'
    
    try:
        result = subprocess.run(
            build_cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=600  # 10 minutes timeout
        )
        
        duration = time.time() - start_time
        
        if result.returncode == 0:
            # Success
            build_path = os.path.join(project_path, 'build')
            
            # Find generated firmware files
            firmware_files = []
            for file in os.listdir(build_path):
                if file.endswith('.bin'):
                    firmware_files.append(os.path.join(build_path, file))
            
            # Extract warnings
            warnings = extract_warnings(result.stdout)
            
            return {
                'success': True,
                'build_path': build_path,
                'firmware_files': firmware_files,
                'error': None,
                'warnings': warnings,
                'duration': duration
            }
        else:
            # Compilation failed
            return {
                'success': False,
                'build_path': None,
                'firmware_files': [],
                'error': result.stderr or result.stdout,
                'warnings': [],
                'duration': duration
            }
            
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'build_path': None,
            'firmware_files': [],
            'error': 'Compilation timeout (10 minutes)',
            'warnings': [],
            'duration': 600
        }
    except Exception as e:
        return {
            'success': False,
            'build_path': None,
            'firmware_files': [],
            'error': str(e),
            'warnings': [],
            'duration': time.time() - start_time
        }


def extract_warnings(build_output: str) -> List[str]:
    """
    Extract warning messages from build output
    """
    import re
    
    warnings = []
    
    # Match lines containing "warning:"
    warning_pattern = re.compile(r'.*warning:.*', re.IGNORECASE)
    
    for line in build_output.split('\n'):
        if warning_pattern.match(line):
            warnings.append(line.strip())
    
    return warnings
```

## Common ESP32 Compilation Errors

### Error Category Classification

```python
ERROR_CATEGORIES = {
    'component_dependency': {
        'patterns': [
            'Could not find component',
            'No such component',
            'CMake Error at.*component'
        ],
        'severity': 'high',
        'fixable': True
    },
    'sdkconfig_conflict': {
        'patterns': [
            'Configuration conflict',
            'sdkconfig.*error',
            'menuconfig'
        ],
        'severity': 'medium',
        'fixable': True
    },
    'header_not_found': {
        'patterns': [
            'No such file or directory',
            'fatal error:.*\\.h',
            'cannot find include'
        ],
        'severity': 'high',
        'fixable': True
    },
    'lvgl_config': {
        'patterns': [
            'lv_conf.h',
            'LVGL.*error',
            'lvgl.*not defined'
        ],
        'severity': 'medium',
        'fixable': True
    },
    'linker_error': {
        'patterns': [
            'undefined reference',
            'ld returned.*exit status',
            'cannot find -l'
        ],
        'severity': 'high',
        'fixable': False
    },
    'syntax_error': {
        'patterns': [
            'error:.*expected',
            'parse error',
            'syntax error'
        ],
        'severity': 'high',
        'fixable': False
    }
}


def classify_error(error_message: str) -> str:
    """
    Classify error into category
    
    Returns:
        category_name or 'unknown'
    """
    import re
    
    for category, info in ERROR_CATEGORIES.items():
        for pattern in info['patterns']:
            if re.search(pattern, error_message, re.IGNORECASE):
                return category
    
    return 'unknown'
```

### Error Analysis

```python
def analyze_build_error(error_log: str, 
                       project_path: str) -> Dict:
    """
    Analyze compilation error and suggest fixes
    
    Returns:
        analysis: {
            'category': str,
            'severity': str,
            'fixable': bool,
            'errors': List[Dict],
            'suggestions': List[str],
            'explanation': str
        }
    """
    import re
    
    errors = []
    
    # Parse error messages
    # ESP-IDF errors typically in format:
    # /path/file.c:123:45: error: message
    
    error_pattern = re.compile(
        r'([^:]+):(\d+):(\d+):\s*(error|warning):\s*(.+)'
    )
    
    for line in error_log.split('\n'):
        match = error_pattern.search(line)
        if match:
            errors.append({
                'file': match.group(1),
                'line': int(match.group(2)),
                'column': int(match.group(3)),
                'type': match.group(4),
                'message': match.group(5)
            })
    
    if not errors:
        # Try to find CMake errors
        if 'CMake Error' in error_log:
            errors.append({
                'file': 'CMakeLists.txt',
                'line': 0,
                'column': 0,
                'type': 'error',
                'message': 'CMake configuration error'
            })
    
    # Classify primary error
    category = 'unknown'
    if errors:
        category = classify_error(errors[0]['message'])
    elif error_log:
        category = classify_error(error_log)
    
    # Generate suggestions based on category
    suggestions = generate_fix_suggestions(category, errors, project_path)
    
    # Generate explanation
    explanation = generate_error_explanation(category, errors)
    
    # Determine if fixable
    fixable = ERROR_CATEGORIES.get(category, {}).get('fixable', False)
    severity = ERROR_CATEGORIES.get(category, {}).get('severity', 'unknown')
    
    return {
        'category': category,
        'severity': severity,
        'fixable': fixable,
        'errors': errors,
        'suggestions': suggestions,
        'explanation': explanation
    }


def generate_fix_suggestions(category: str, 
                            errors: List[Dict], 
                            project_path: str) -> List[str]:
    """
    Generate actionable fix suggestions based on error category
    """
    suggestions = []
    
    if category == 'component_dependency':
        suggestions.append("检查 idf_component.yml 文件")
        suggestions.append("运行: idf.py reconfigure")
        suggestions.append("确认所需组件已添加到 dependencies")
        
    elif category == 'sdkconfig_conflict':
        suggestions.append("删除 sdkconfig 文件")
        suggestions.append("运行: idf.py menuconfig 重新配置")
        suggestions.append("检查 sdkconfig.defaults 是否有冲突配置")
        
    elif category == 'header_not_found':
        if errors:
            missing_header = extract_missing_header(errors[0]['message'])
            suggestions.append(f"缺少头文件: {missing_header}")
            suggestions.append("检查文件路径是否正确")
            suggestions.append("确认组件的 CMakeLists.txt 包含正确的 INCLUDE_DIRS")
        
    elif category == 'lvgl_config':
        suggestions.append("检查 lv_conf.h 配置文件")
        suggestions.append("确认 LVGL 版本与代码兼容")
        suggestions.append("查看 managed_components/lvgl/ 目录")
        
    elif category == 'linker_error':
        suggestions.append("检查是否有未定义的函数调用")
        suggestions.append("确认所有必要的源文件都已编译")
        suggestions.append("查看 main/CMakeLists.txt 的 SRCS 列表")
        
    elif category == 'syntax_error':
        if errors:
            suggestions.append(f"修复 {errors[0]['file']} 第 {errors[0]['line']} 行")
            suggestions.append(f"错误: {errors[0]['message']}")
    
    return suggestions


def generate_error_explanation(category: str, errors: List[Dict]) -> str:
    """
    Generate human-readable explanation of error
    """
    explanations = {
        'component_dependency': 
            "ESP-IDF 组件依赖问题。通常是因为 idf_component.yml 中缺少必要的组件声明。",
        
        'sdkconfig_conflict':
            "ESP32 配置冲突。sdkconfig 文件中的配置项不兼容或缺少必要的配置。",
        
        'header_not_found':
            "找不到头文件。可能是路径配置错误或组件未正确添加。",
        
        'lvgl_config':
            "LVGL 图形库配置问题。lv_conf.h 配置可能不正确或版本不兼容。",
        
        'linker_error':
            "链接错误。存在未定义的函数引用或缺少必要的库文件。需要手动修复代码。",
        
        'syntax_error':
            "C/C++ 语法错误。代码中存在语法问题,需要手动修复。"
    }
    
    explanation = explanations.get(category, "未知错误类型")
    
    if errors:
        explanation += f"\n\n发现 {len(errors)} 个错误:"
        for i, error in enumerate(errors[:3], 1):  # Show first 3
            explanation += f"\n{i}. {error['file']}:{error['line']} - {error['message']}"
        
        if len(errors) > 3:
            explanation += f"\n... 还有 {len(errors) - 3} 个错误"
    
    return explanation
```

## ESP32-Specific Knowledge

### KD86 Project Structure

```
KD86_Project/
├── CMakeLists.txt              # Top-level build config
├── sdkconfig                   # ESP32S3 configuration
├── sdkconfig.defaults          # Default configs
├── main/
│   ├── CMakeLists.txt          # Main component build
│   ├── main.c                  # Entry point
│   ├── protocol_config.h       # Protocol settings
│   ├── device_config.h         # Device parameters
│   ├── features/
│   │   ├── dual_battery.c      # Dual battery feature
│   │   └── cruise_control.c    # Cruise control
│   ├── ui/                     # LVGL UI code
│   └── resources/              # Images, fonts
├── components/                 # Custom components
│   └── can_driver/             # CAN bus driver
└── managed_components/         # ESP-IDF managed
    └── lvgl/                   # LVGL graphics library
```

### Critical Configuration Files

**CMakeLists.txt** (Top-level):
```cmake
cmake_minimum_required(VERSION 3.16)

include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(kd86_can)
```

**main/CMakeLists.txt**:
```cmake
idf_component_register(
    SRCS 
        "main.c"
        "protocol_handler.c"
        "features/dual_battery.c"
        "features/cruise_control.c"
    INCLUDE_DIRS 
        "."
        "features"
    REQUIRES 
        lvgl
        driver
        esp_timer
)
```

**idf_component.yml** (for LVGL):
```yaml
dependencies:
  lvgl/lvgl:
    version: "^8.3.0"
```

### Common Build Issues and Fixes

| Issue | Symptoms | Fix |
|-------|----------|-----|
| LVGL not found | `lvgl.h: No such file` | Run `idf.py reconfigure` to download |
| sdkconfig outdated | CMake errors | Delete sdkconfig, regenerate |
| Component cache stale | Random errors | Run `idf.py fullclean` |
| Memory overflow | Linker error: region overflow | Adjust partition table in menuconfig |
| CAN driver conflict | Multiple definition errors | Check component registration |

## Automated Fix Application

```python
def apply_automatic_fix(project_path: str, 
                       error_analysis: Dict) -> bool:
    """
    Attempt to automatically fix common errors
    
    Returns:
        success: Whether fix was applied
    """
    category = error_analysis['category']
    
    if category == 'component_dependency':
        # Reconfigure project to fetch dependencies
        print("🔧 Reconfiguring project to fetch dependencies...")
        cmd = f'cd "{project_path}" && idf.py reconfigure'
        result = subprocess.run(cmd, shell=True, capture_output=True)
        return result.returncode == 0
        
    elif category == 'sdkconfig_conflict':
        # Delete sdkconfig and regenerate
        print("🔧 Regenerating sdkconfig...")
        sdkconfig_path = os.path.join(project_path, 'sdkconfig')
        if os.path.exists(sdkconfig_path):
            os.remove(sdkconfig_path)
        cmd = f'cd "{project_path}" && idf.py reconfigure'
        result = subprocess.run(cmd, shell=True, capture_output=True)
        return result.returncode == 0
    
    # Other categories not auto-fixable
    return False
```

## Best Practices

1. **Always clean when switching branches** - `idf.py fullclean`
2. **Verify environment before building** - Check IDF_PATH is set
3. **Monitor memory usage** - ESP32S3 has limited RAM, watch partition sizes
4. **Use managed components** - Let ESP-IDF handle LVGL and other libraries
5. **Preserve sdkconfig.defaults** - Don't commit generated sdkconfig
6. **Test incrementally** - Build after each significant change
7. **Keep build logs** - Save full logs for error analysis

## Integration Example

```python
# Load skill
load_skill("esp32-builder")

# Validate project
is_valid, error = validate_esp32_project(source_path)
if not is_valid:
    print(f"❌ Invalid project: {error}")
    return

# Setup environment
if not setup_esp_idf_environment():
    print("❌ ESP-IDF environment not ready")
    return

# Compile
result = compile_esp32_project(source_path, clean=False, verbose=False)

if result['success']:
    print(f"✅ Compilation successful ({result['duration']:.1f}s)")
    print(f"Generated files: {len(result['firmware_files'])}")
    
    if result['warnings']:
        print(f"⚠️  Warnings: {len(result['warnings'])}")
else:
    print(f"❌ Compilation failed ({result['duration']:.1f}s)")
    
    # Analyze error
    analysis = analyze_build_error(result['error'], source_path)
    
    print(f"\n错误类型: {analysis['category']}")
    print(f"严重程度: {analysis['severity']}")
    print(f"\n{analysis['explanation']}")
    
    if analysis['fixable']:
        print("\n建议修复方案:")
        for i, suggestion in enumerate(analysis['suggestions'], 1):
            print(f"{i}. {suggestion}")
        
        # Try automatic fix
        if apply_automatic_fix(source_path, analysis):
            print("✅ 自动修复成功,重新编译...")
            # Retry compilation
```

## Testing Checklist

- ✅ Can detect ESP-IDF installation
- ✅ Validates project structure correctly
- ✅ Compiles clean KD86 project successfully
- ✅ Catches compilation errors properly
- ✅ Classifies errors into correct categories
- ✅ Provides actionable fix suggestions
- ✅ Handles timeout gracefully
- ✅ Extracts warnings from output
- ✅ Works with Chinese file paths
