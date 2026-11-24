# Changelog

## v9.2

### 新增
- 包完整性检查：扫描清单格式、UUID、版本、缺失依赖及当前世界包配置引用
- 检查报告可导出为文本文件
- 记住浅色/深色主题、窗口尺寸和布局

### 改进
- 重排主工作区为任务标签页；行为包、资源包分别切换，避免窄栏与列表挤压
- 列表列宽随窗口调整，降低最小窗口尺寸并记住上次打开的工作页
- 统一主窗口、输入框、列表、按钮、标签页和状态栏样式
- 包配置修改后提示重新运行完整性检查，避免沿用过期结果

## v9.1 (2025)

### 重大重构
- **移除 minecraft_nbt_editor-0.3.0 依赖** — 不再依赖第三方 NBT 库
- **移除 src/ 包装层** — 项目自包含，仅依赖 PyQt6
- **新增 nbt_util.py** — 自包含 NBT 读写工具，零外部依赖，支持全部 NBT 标签类型
- **NbtStudio 兼容格式** — 文件格式 [Magic=8|StorageVersion=10] + 压缩/未压缩 NBT

### 新增功能
- server.properties 列表编辑器：3列表格（参数名 / 值 / 功能说明），自动过滤注释行
- 新增"重置为默认值"按钮，一键恢复参数默认值
- NBT 编辑器重构：左侧树 + 右侧详情面板，搜索过滤，值映射双击自动填入
- 启动命令功能：服务器启动后自动执行命令列表（解决 BDS 覆盖 game rule 问题）
- 保存时自动同步 level.dat_old，防止 BDS 回滚

### 改进
- NBT 保存格式完全匹配 BDS 原始格式（StorageVersion=10 + 未压缩 NBT / NbtStudio Magic=8 + zlib）
- convert_value_with_type() auto 模式优先检测数字/布尔，再回退字符串
- 编辑 NBT 时自动匹配原始数据类型（byte/short/int/long/float/double/string）
- 保存文件自动备份 (.bak)，保存失败自动从备份恢复
- 更新 .gitignore，清理临时生成文件

### 修复
- **修复 BDS 启动后 NBT 编辑失效** — 文件格式不兼容导致 BDS 无法读取，自动创建新 level.dat 覆盖
- **修复 StorageVersion=10 格式未检测** — 原版 BDS level.dat 用 StorageVersion=10 头部，非 Magic=8
- **修复 Size 字段错误** — 写入时 Size 包含头部 8 字节，应为纯 NBT 数据大小
- **修复 NbtList 缺少 __len__** — 树构建时 len(nbt_list) 引发 TypeError
- **修复 setData 参数顺序** — QTreeWidgetItem.setData() 的 column 和 role 参数写反
- **修复 convert_value_with_type 类型推断** — auto 模式将 "1" 误判为字符串而非数字

## v9.0 (2025)

### 新增功能
- NBT 编辑器：支持读取、设定、新增、删除 NBT 路径
- NBT 参数中文说明（基于 nbt字典.py，147 个参数）
- 枚举值自动翻译（如 GameType=0 → "生存模式"）
- 深色/浅色主题切换
- 导入 .mcpack / .mcaddon 文件

### 修复
- 修复 NBT 保存后文件损坏（Bedrock 8 字节头部写入逻辑重写）

## v8.3 (2025)

### 新增功能
- 服务器控制台标签页，支持实时日志查看与命令发送
- 服务器包搜索与排序（名称、UUID、版本、修改时间）
- 一键添加服务器包到世界配置

### 修复
- 修复世界包配置 JSON 写入格式问题
- 修复 .mcaddon 文件中嵌套 .mcpack 的提取逻辑

## v8.2 (2025)

- 初始功能重构，迁移至 PyQt6
- 基础世界管理与包管理功能
- 服务器包列表显示
- 世界备份与恢复
