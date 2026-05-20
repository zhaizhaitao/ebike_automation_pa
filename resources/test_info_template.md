# 提测信息模板

## 订单基本信息
- **规格书号**: {spec_number}
- **客户名称**: {customer_name}
- **仪表型号**: {product_model}
- **协议类型**: {protocol_type}
- **固件版本**: {firmware_version}

## 源码信息
- **基于订单**: {source_order}
- **源码路径**: `源码/{source_code_folder}/`
- **Git分支**: `{git_branch}`
- **基础分支**: `{base_branch}`

## 代码修改说明
### 主要修改点

1. **协议配置** (main/protocol_config.h)
   - 启用{protocol_type}
   - 配置通信参数
   
2. **参数配置** (main/device_config.h)
   - 修改设备参数
   - 调整范围和默认值
   
3. **功能配置**
   - 启用/禁用特定功能
   - 配置功能参数

### Git Commit
- **Commit ID**: {commit_id}
- **Commit Message**: {commit_message}
- **修改文件数**: {files_changed}

## 固件信息
- **固件文件名**: {firmware_name}
- **固件路径**: `固件/{firmware_name}`
- **文件格式**: {firmware_format}
- **文件大小**: {firmware_size} MB
- **生成时间**: {build_time}
- **校验和(MD5)**: {md5}
- **校验和(SHA256)**: {sha256}

## 编译信息
- **编译工具**: {build_tool}
- **芯片型号**: {chip_platform}
- **编译时间**: {compile_time}
- **编译结果**: 成功
- **编译警告**: {warning_count}
- **优化等级**: -O2 -DNDEBUG

## 测试信息
### 自测项目
- [ ] 编译通过
- [ ] 烧录成功
- [ ] 基础功能测试
  - [ ] 开机显示正常
  - [ ] 通信正常
  - [ ] 参数显示正确
  - [ ] 功能响应正常
- [ ] 完整功能测试（待测试部门）

### 已知问题
无

## 提测状态
- **提测人**: {submitter}
- **提测时间**: {submit_time}
- **提测状态**: 待提测
- **ERP状态**: 待上传

## 备注
（补充说明）
