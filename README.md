# Minecraft Bedrock 服务器与存档管理器

> 基于 PyQt6 的 Minecraft 基岩版 (Bedrock Edition) 服务器和存档管理工具

![screenshot](./qt.png)

## 功能特性

- **服务器根目录加载** — 选择并加载 Minecraft 基岩版服务器根目录
- **世界管理**
  - 显示服务器下所有世界列表
  - 加载与管理世界的行为包 / 资源包配置 (world_behavior_packs.json / world_resource_packs.json)
  - 导出 / 导入世界包配置
  - 备份与恢复世界（支持文件夹复制与 ZIP 压缩）
  - 编辑 levelname.txt 等文本配置
- **服务器包管理**
  - 显示 behavior_packs / resource_packs 文件夹中的包列表
  - 从 manifest.json 读取名称、UUID、版本、修改日期
  - 搜索与排序（按名称、UUID、版本、修改时间）
  - 一键将服务器包添加到世界配置
  - 完整性检查：发现无效清单、重复 UUID、缺失依赖、世界包引用缺失或版本不匹配，并可导出报告
- **包导入工具**
  - 支持 .mcpack / .mcaddon 文件导入
  - 导入到服务器级文件夹或当前世界文件夹
- **服务器控制台**
  - 实时日志输出
  - 启动 / 停止 bedrock_server
  - 编辑 server.properties
  - 向运行中的服务器发送命令
- **NBT 编辑器**
  - 直接编辑世界的 level.dat 文件
  - 树形结构展示 NBT 数据
  - 读取、设定、新增、删除 NBT 路径
  - 中文参数说明（基于 nbt字典.py）
  - 枚举值自动翻译（如 GameType=0 → "生存模式"）
- **快速访问** — 一键打开 worlds、behavior_packs、resource_packs 文件夹
- **深色/浅色主题切换** — 统一控件样式并记住主题选择
- **窗口状态记忆** — 记住上次的窗口尺寸与布局
- **状态栏** — 操作反馈与提示

## 环境要求

- Python 3.6+
- PyQt6

## 安装

```bash
pip install -r requirements.txt
```

下载项目文件，确保 main_qt.py、nbt字典.py、requirements.txt 在同一目录即可运行。

## 使用方法

**启动程序：**
```bash
python main_qt.py
```

**加载服务器：** 点击「加载服务器根目录」，选择 bedrock_server.exe（Windows）或 bedrock_server（Linux/macOS）所在目录。

其余功能详见各标签页内操作指引。

## 文件说明

| 文件 | 说明 |
|------|------|
| main_qt.py | 主程序入口 |
| nbt字典.py | NBT 参数中文字典（JSON 格式） |
| requirements.txt | Python 依赖 |
| src/ | NBT 编辑库桥接模块 |
| minecraft_nbt_editor-0.3.0/ | NBT 编辑核心库 |

## 注意事项

- 备份/修改世界文件前建议先停止服务器，避免文件占用或数据损坏
- 编辑 server.properties 或世界配置后需重启服务器生效
- 编辑 NBT 文件前建议备份世界
- 导入 .mcaddon 文件时确保格式正确

## License

MIT
