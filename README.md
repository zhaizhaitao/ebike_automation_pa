# eBike Automation Plugin

**版本**: 1.0.0  
**作者**: Anker Team  
**描述**: eBike firmware test submission automation system for KD86 and other display models

---

## 📋 目录

- [概述](#概述)
- [功能特性](#功能特性)
- [系统架构](#系统架构)
- [快速开始](#快速开始)
- [使用方法](#使用方法)
- [配置说明](#配置说明)
- [常见问题](#常见问题)
- [开发指南](#开发指南)

---

## 概述

本插件提供了完整的 eBike 仪表固件自动化提测系统,支持从规格书解析到固件交付的全流程自动化。

### 支持的产品

- **KD86_CAN**: ESP32S3 + TFT彩屏 + LVGL + CAN通信
- **KD226_UART**: AT32F413 + 段码屏 + UART通信
- *(更多产品可通过配置扩展)*

### 核心目标

- ⏱️ **效率提升 62%**: 单订单处理时间从 120分钟降至 45分钟
- 🎯 **准确率提升 80%**: 提测错误率从 10% 降至 2%
- 📊 **可追溯性**: 订单-规格书-源码-固件全流程记录

---

## 功能特性

### 🤖 主 Agent: test-submission-orchestrator

自动化编排完整的提测流程(10步):

1. ✅ **规格书处理** - CSV解析 + Markdown生成
2. 📁 **目录管理** - 自动创建标准化目录结构
3. 📋 **规格书归档** - 移动和组织规格书文件
4. 🔍 **智能匹配** - 多维度相似度计算,推荐最佳源码
5. 📝 **源码选择** - 用户确认或AI辅助决策
6. 🔧 **源码准备** - 复制代码 + 创建Git分支
7. 🤖 **AI辅助修改** - 根据差异自动生成代码修改
8. 🔨 **编译测试** - ESP-IDF/Keil自动编译 + 错误分析
9. 📦 **固件管理** - 打包/重命名/校验和生成
10. 📄 **文档生成** - 提测信息 + 订单索引更新

### 🧩 专项 Skills

#### spec-parser
- CSV规格书解析(支持多种编码)
- 结构化数据提取
- Markdown文档生成

#### code-matcher
- 5维度相似度计算(协议40% + 特殊要求30% + 参数20% + ...)
- Top 3 推荐 + 对比表生成
- 差异分析和解释

#### esp32-builder
- ESP-IDF环境验证
- ESP32S3项目编译
- 错误分类和修复建议
- LVGL/CAN专项支持

#### firmware-packager
- KD86: ZIP格式打包(含bootloader + partition)
- AT32/STM32: HEX/BIN格式
- 标准化命名: `{PRODUCT}-{TYPE}-{SPEC}-{VERSION}-{DATE}`
- MD5/SHA256校验和
- 元数据JSON生成

---

## 系统架构

```
ebike-automation/
├── plugin.json                 # 插件元数据
├── agents/
│   └── test-submission-orchestrator.md    # 主Agent
├── skills/
│   ├── spec-parser.md          # 规格书解析Skill
│   ├── code-matcher.md         # 代码匹配Skill
│   ├── esp32-builder.md        # ESP32编译Skill
│   └── firmware-packager.md    # 固件打包Skill
├── scripts/
│   ├── __init__.py
│   ├── utils.py                # 工具函数
│   └── spec_parser.py          # 规格书解析脚本
└── resources/
    ├── product_config.yaml     # 产品配置
    └── test_info_template.md   # 提测信息模板
```

---

## 快速开始

### 前置要求

1. **Python 3.9+**
   ```bash
   python --version
   ```

2. **ESP-IDF 5.1+** (用于KD86 ESP32项目)
   ```bash
   # Windows
   C:\esp\esp-idf\export.bat
   idf.py --version
   ```

3. **Git**
   ```bash
   git --version
   ```

### 安装插件

#### 方式1: Git克隆 (推荐)

```bash
# Windows
cd C:\Users\你的用户名\.claude\plugins
git clone https://your-repo/ebike-automation.git

# Mac/Linux
cd ~/.claude/plugins
git clone https://your-repo/ebike-automation.git
```

#### 方式2: 手动复制

1. 将整个 `ebike-automation` 文件夹复制到:
   - Windows: `C:\Users\你的用户名\.claude\plugins\`
   - Mac/Linux: `~/.claude/plugins/`

2. 重启 Claude Code

### 验证安装

在 Claude Code 中输入:
```
检查 ebike-automation 插件是否加载成功
```

应该能看到 `test-submission-orchestrator` agent 可用。

---

## 使用方法

### 典型工作流程

#### 步骤1: 准备规格书

从ERP下载规格书CSV文件到:
```
C:/自动提测订单/temp/规格书.csv
```

#### 步骤2: 触发自动化

在 Claude Code 中输入以下任一指令:

```
我下载了一个KD86的规格书到temp目录,帮我处理这个订单的提测流程
```

或者:

```
自动化处理这个eBike仪表订单,从规格书到固件打包
```

或者(如果知道订单号):

```
处理订单86XC52A00755N0101W的提测,需要编译ESP32固件
```

#### 步骤3: 跟随交互提示

Agent会引导你完成整个流程,在关键节点请求确认:

1. **规格书解析后** - 确认订单信息是否正确
2. **相似订单推荐** - 选择Top 3中的哪个作为源码基础
3. **代码修改计划** - 批准AI生成的修改方案
4. **编译失败时** - 选择自动修复或手动修复
5. **固件测试** - 可选的烧录测试

#### 步骤4: 检查输出

完成后,检查生成的文件:

```
C:/自动提测订单/
└── KD86_CAN/
    └── 富士达自行车/
        └── 86XC52A00755N0101W_CAN-溧水协议-双驱-V1.11_202605201830/
            ├── 86XC52A00755N0101W_提测信息.md    ← 完整提测文档
            ├── 规格书/
            │   ├── 86XC52A00755N0101W.csv
            │   └── 86XC52A00755N0101W_规格书解析.md
            ├── 源码/
            │   └── 86XC52A00755N0101W_CAN-溧水协议-双驱-V1.11/
            │       └── (完整ESP-IDF项目)
            └── 固件/
                ├── KD86-C-755-01W-V2-08-00-02-00-2024-10-21_13-32.zip
                ├── KD86-C-755-01W-V2-08-00-02-00-2024-10-21_13-32.zip.sha256
                └── KD86-C-755-01W-V2-08-00-02-00-2024-10-21_13-32.zip.json
```

---

## 配置说明

### 产品配置 (product_config.yaml)

位置: `resources/product_config.yaml`

#### 添加新产品型号

```yaml
products:
  - name: "新产品名称"
    description: "产品描述"
    chip: "芯片型号"
    screen: "屏幕类型"
    interface: "通信接口"
    protocols:
      - "支持的协议1"
      - "支持的协议2"
    build_tool: "esp-idf" 或 "keil"
    firmware_format: "zip" 或 "hex"
```

#### 修改编译工具路径

```yaml
build_tools:
  esp-idf:
    path: "你的ESP-IDF路径/export.bat"
    default_port: "你的串口号"
```

#### 修改根目录

```yaml
directories:
  root: "你的订单管理根目录"
  temp: "你的临时文件目录"
```

---

## 常见问题

### Q1: Agent没有被触发?

**A**: 确保触发词包含以下任一关键词:
- "提测", "自动提测", "处理订单"
- "KD86订单", "ESP32固件"
- "规格书处理", "firmware submission"

### Q2: ESP-IDF编译失败?

**A**: 检查:
1. ESP-IDF环境是否正确配置:
   ```bash
   C:\esp\esp-idf\export.bat
   idf.py --version
   ```

2. 项目结构是否完整:
   - `CMakeLists.txt`
   - `sdkconfig`
   - `main/CMakeLists.txt`

3. 组件依赖是否满足:
   ```bash
   cd 项目目录
   idf.py reconfigure
   ```

### Q3: 找不到相似的历史订单?

**A**: 
- 如果是新客户:选择其他客户的相似订单作为参考
- 如果协议不同:手动指定模板代码
- 系统会在订单索引中记录所有处理过的订单

### Q4: 固件打包格式不对?

**A**: 
- KD86 (ESP32S3): 必须是 **ZIP 格式**
- KD226 (AT32): **HEX 格式**
- 检查 `product_config.yaml` 中的 `firmware_format` 设置

### Q5: 如何手动运行脚本?

**A**: 
```bash
# 解析规格书
python scripts/spec_parser.py temp/规格书.csv

# 其他脚本类似
```

---

## 开发指南

### 扩展新功能

#### 添加新Skill

1. 创建 `skills/new-skill.md`
2. 按照标准格式编写Skill内容
3. 在 Agent 的 `Available Skills` 部分添加说明
4. 可选:在 `scripts/` 中添加对应的Python实现

#### 添加新Agent

1. 创建 `agents/new-agent.md`
2. 填写 YAML frontmatter:
   ```yaml
   ---
   name: agent-identifier
   description: Use this agent when... Examples: <example>...
   model: inherit
   color: blue
   tools: ["Read", "Write", "Bash"]
   ---
   ```

3. 编写Agent系统提示词

### 调试技巧

#### 查看Agent是否被触发

```
列出当前会话中使用的agents
```

#### 测试Skill加载

```python
# 在 Claude Code 中
load_skill("spec-parser")
# 查看Skill内容是否正确加载
```

#### 检查配置文件

```
读取 resources/product_config.yaml 并验证格式
```

---

## 更新日志

### v1.0.0 (2026-05-20)

**初始版本发布**:
- ✅ 主Agent: test-submission-orchestrator
- ✅ 4个专项Skills (spec-parser, code-matcher, esp32-builder, firmware-packager)
- ✅ Python脚本支持
- ✅ 产品配置系统
- ✅ KD86 ESP32S3 完整支持
- ✅ KD226 AT32 基础支持

---

## 贡献指南

欢迎贡献代码和建议!

### 报告问题

在团队飞书群或内部Git Issues中反馈:
- Bug描述
- 复现步骤
- 期望行为
- 实际行为
- 相关日志

### 提交代码

1. Fork本仓库
2. 创建feature分支: `git checkout -b feature/new-feature`
3. 提交修改: `git commit -m "Add: new feature description"`
4. 推送到分支: `git push origin feature/new-feature`
5. 创建Pull Request

---

## 许可证

MIT License

Copyright (c) 2026 Anker Team

---

## 联系方式

- **项目负责人**: [姓名]
- **技术支持**: [邮箱]
- **问题反馈**: [飞书群 / Git Issues]

---

**享受自动化带来的效率提升! 🚀**
