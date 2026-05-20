# eBike 固件自动化提测系统 - OpenCode 配置

> **OpenCode 配置仓库** - 支持 KD86/KD226 eBike 仪表固件的完整自动化提测流程

---

## 📋 项目简介

本仓库提供 **OpenCode** 配置，用于自动化处理 eBike 仪表固件从规格书解析到固件交付的完整流程。

### 支持产品

- **KD86_CAN** (ESP32S3 平台)
- **KD226_UART** (AT32F413 平台)

### 核心功能

1. **规格书智能解析** - CSV 自动解析 + Markdown 生成
2. **历史订单智能匹配** - 5 维度相似度算法（协议、功能、参数等）
3. **Git 版本管理** - 自动分支创建和代码追溯
4. **AI 辅助代码修改** - 自动分析规格差异并生成修改方案
5. **ESP32S3 专家编译** - ESP-IDF 深度集成，编译错误 AI 诊断
6. **固件智能打包** - 自动 ZIP 打包（ESP32）+ 多重校验和
7. **完整流程追溯** - 全生命周期文档记录

---

## 🚀 快速开始

### 前置要求

- **OpenCode** 1.4.3+ (独立应用或 VS Code 扩展)
- **Python** 3.9+
- **Git** 2.x+
- **ESP-IDF** v5.1+ (仅 KD86/ESP32S3 订单需要)

### 安装步骤

#### 1. 克隆仓库

```bash
git clone git@github.com:zhaizhaitao/ebike_automation_pa.git
cd ebike_automation_pa
```

#### 2. 切换到 OpenCode 分支

```bash
git checkout opencode-config
```

#### 3. 启动 OpenCode

```bash
# 在项目目录中启动 OpenCode
opencode

# 或直接运行（携带消息）
opencode "帮我处理 KD86 订单的提测流程"
```

OpenCode 会自动加载项目级配置：
- Agent: `test-submission-orchestrator`
- Skills: `spec-parser`, `code-matcher`, `esp32-builder`, `firmware-packager`

---

## 📂 目录结构

```
ebike-automation/                    # OpenCode 配置仓库
├── opencode.json                    # Agent 配置（手动加载）
├── .opencode/
│   └── skills/                      # Skills 模块（项目级）
│       ├── spec-parser.md
│       ├── code-matcher.md
│       ├── esp32-builder.md
│       └── firmware-packager.md
├── scripts/                         # Python 实现脚本
│   ├── __init__.py
│   ├── utils.py
│   └── spec_parser.py
├── resources/                       # 配置和模板
│   ├── product_config.yaml
│   └── test_info_template.md
└── README.md                        # 使用文档（本文件）
```

---

## 🎯 使用方法

### 方式 1：直接触发完整流程

```bash
opencode "帮我处理 KD86 订单 86XC52A00755N0101W 的提测"
```

### 方式 2：交互式步骤

```bash
# 启动 OpenCode
opencode

# 在会话中输入
> 我下载了一个 KD86 的规格书到 temp 目录，帮我自动提测

# 或者使用更简洁的命令
> 自动化处理这个 eBike 仪表订单
```

### 方式 3：指定 Agent 运行

OpenCode 会根据触发词自动选择 `test-submission-orchestrator` Agent：

**触发词**：
- "提测"
- "自动提测"
- "处理订单"
- "KD86订单"
- "ESP32固件"
- "规格书处理"
- "firmware submission"

---

## 🔧 配置说明

### 修改 Agent 配置

编辑 `opencode.json`：

```json
{
  "$schema": "https://opencode.ai/config.json",
  "agent": {
    "test-submission-orchestrator": {
      "description": "eBike firmware test submission orchestrator",
      "mode": "subagent",
      "model": "inherit",
      "color": "#22C55E",
      "prompt": "..."
    }
  }
}
```

**注意**: OpenCode 的 Agent 是 **项目级配置**，不能通过插件分发。团队成员需要：
1. 克隆仓库
2. 在项目目录中运行 OpenCode

### 修改产品配置

编辑 `resources/product_config.yaml`：

```yaml
products:
  KD86_CAN:
    chip: ESP32S3
    idf_path: C:/esp/esp-idf
    serial_port: COM3
    # ...其他配置
```

---

## 📚 完整工作流（10步）

| 步骤 | 功能 | Skills 加载 | 用户确认 |
|------|------|------------|---------|
| **Step 0** | 前置检查（Python, ESP-IDF, 目录） | - | - |
| **Step 1** | 规格书解析 | `spec-parser` | ✅ 确认订单详情 |
| **Step 2** | 订单目录创建 | - | - |
| **Step 3** | 规格书归档 | - | - |
| **Step 4** | 历史订单匹配 | `code-matcher` | ✅ 选择源订单 |
| **Step 5** | 源码基底确认 | - | ✅ 确认选择 |
| **Step 6** | 源码准备 + Git 分支 | - | - |
| **Step 7** | AI 辅助代码修改 | `esp32-builder` | ✅ 批准修改方案 |
| **Step 8** | 编译 + 测试 | `esp32-builder` | ⚠️ 编译失败时选择修复策略 |
| **Step 9** | 固件打包 + 校验和 | `firmware-packager` | - |
| **Step 10** | 提测文档 + 索引更新 | - | ✅ 确认完成 |

---

## 🛠️ 故障排查

### OpenCode 未识别 Agent

**症状**: 输入触发词后没有响应

**解决**:
1. 确认在项目根目录运行 OpenCode
2. 检查 `opencode.json` 是否存在
3. 尝试显式调用：
   ```bash
   opencode --agent test-submission-orchestrator "处理提测"
   ```

### Skills 未加载

**症状**: Agent 提示找不到 Skill

**解决**:
1. 确认 `.opencode/skills/` 目录存在
2. 检查 Skill 文件格式（Markdown + YAML frontmatter）
3. 查看 OpenCode 日志：
   ```bash
   opencode --log-level DEBUG
   ```

### ESP-IDF 编译失败

**症状**: `idf.py build` 报错

**解决**:
1. 确认 ESP-IDF 环境已激活：
   ```bat
   C:\esp\esp-idf\export.bat
   ```
2. 手动测试编译：
   ```bash
   cd {订单目录}/源码/{项目名}
   idf.py build
   ```
3. 查看 Agent 生成的修复建议

### Python 脚本导入错误

**症状**: `ModuleNotFoundError: No module named 'scripts'`

**解决**:
1. 确认在项目根目录运行
2. 检查 `scripts/__init__.py` 存在
3. 手动测试：
   ```bash
   python -c "from scripts.spec_parser import parse_spec_csv"
   ```

---

## 📖 Skills 使用示例

### 手动调用 Skill（调试用）

```bash
# 在 OpenCode 会话中
> 使用 spec-parser skill 解析 temp/规格书.csv

> 使用 code-matcher skill 匹配历史订单

> 使用 esp32-builder skill 编译固件

> 使用 firmware-packager skill 打包固件
```

---

## 🔄 与 Claude Code 版本对比

| 特性 | Claude Code 插件 | OpenCode 配置 |
|------|------------------|---------------|
| **Agent 分发** | ✅ 插件自带 | ❌ 手动配置 `opencode.json` |
| **Skills 分发** | ✅ 插件自带 | ✅ 项目级 `.opencode/skills/` |
| **安装方式** | 复制到 `~/.claude/plugins/` | `git clone` 项目 |
| **触发方式** | 自动识别触发词 | 自动识别触发词（相同） |
| **编排能力** | ✅ Agent 完整编排 | ✅ Agent 完整编排（相同） |
| **团队分发** | 一次性拷贝 | Git 仓库共享 |

**选择建议**:
- **团队用 OpenCode** → 使用此分支（opencode-config）
- **团队用 Claude Code** → 切换到 main 分支

---

## 🤝 团队协作

### 新成员上手

```bash
# 1. 克隆仓库
git clone git@github.com:zhaizhaitao/ebike_automation_pa.git
cd ebike_automation_pa

# 2. 切换到 OpenCode 分支
git checkout opencode-config

# 3. 启动 OpenCode
opencode

# 4. 开始使用
# 在 OpenCode 中输入："帮我处理 KD86 订单的提测"
```

### 配置共享

所有配置已存储在仓库中：
- Agent 定义：`opencode.json`
- Skills：`.opencode/skills/`
- Python 脚本：`scripts/`
- 产品配置：`resources/product_config.yaml`

团队成员无需额外配置，直接使用。

### 更新配置

```bash
# 拉取最新配置
git pull origin opencode-config

# OpenCode 自动重新加载配置
```

---

## 📝 最佳实践

### 1. 规格书准备

- 将 CSV 文件放入 `C:/自动提测订单/temp/`
- 文件名无要求，Agent 会自动识别

### 2. 编译环境

- KD86 订单：确保 ESP-IDF 环境已激活
  ```bat
  C:\esp\esp-idf\export.bat
  ```
- 每次打开新终端都需要重新激活

### 3. Git 提交

- Agent 会自动创建 Git 分支和提交
- 分支命名规范：`{产品}-{规格书号}-{协议简称}`
- 示例：`KD86-86XC52A00755N0101W-LISHUI`

### 4. 固件交付

- 固件自动打包到 `{订单目录}/固件/`
- 文件名格式：`KD86-C-{规格书简写}-{版本}-{时间戳}.zip`
- 包含 MD5 和 SHA256 校验和

---

## 🐛 已知问题

1. **Windows 路径兼容性**:
   - 配置中使用 `/` 而非 `\`
   - Agent 会自动转换

2. **中文路径**:
   - 支持中文路径和文件名
   - 确保终端编码为 UTF-8

3. **OpenCode Agent 限制**:
   - Agent 不能通过插件分发（OpenCode 架构限制）
   - 必须使用项目级 `opencode.json` 配置

---

## 📞 技术支持

- **GitHub Issues**: https://github.com/zhaizhaitao/ebike_automation_pa/issues
- **分支**: `opencode-config` (OpenCode 版本) / `main` (Claude Code 版本)

---

## 📜 许可证

MIT License

---

## 🎉 致谢

- **OpenCode** - AI 编程助手基础设施
- **ESP-IDF** - ESP32 开发框架
- **Oh-My-OpenAgent** - OpenCode 插件系统

---

**最后更新**: 2026-05-20
