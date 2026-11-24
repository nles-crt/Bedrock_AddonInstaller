import sys
import os
import json
import uuid
import shutil
import zipfile
import tempfile
import re
from datetime import datetime
import platform # Added for OS detection

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                            QPushButton, QLabel, QFileDialog, QMessageBox, QTreeWidget,
                            QTreeWidgetItem, QLineEdit, QFrame, QSplitter, QRadioButton,
                            QCheckBox, QGroupBox, QInputDialog, QStatusBar, QComboBox, QDialog,
                            QTextEdit, QStyle, QTabWidget, QScrollArea, QSizePolicy,
                            QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView)
from PyQt6.QtCore import Qt, QSize, QProcess, QUrl, QSettings, QPoint, QTimer # Added QSettings
from PyQt6.QtGui import QFont, QIcon, QPalette, QColor, QDesktopServices, QTextCursor # 添加 QTextCursor

# NBT Editor 導入 (已通过 pip 安装)
from nbt_util import (
    NbtFile, NbtTag, NbtCompound, NbtList, NbtPath,
    NbtByte, NbtShort, NbtInt, NbtLong, NbtFloat, NbtDouble, NbtString,
    NbtByteArray, NbtIntArray,
    read_nbt_file, write_nbt_file, detect_file_format,
    get_node, apply_edit_tag, auto_convert_to_nbt, convert_value_with_type,
    NbtSetEdit, NbtAddEdit, NbtRemoveEdit
)

SERVER_PROPERTIES_DESC = {
    'accepts-transfers': {'desc': '是否接受服务器间玩家传送', 'default': '', 'allowed': ''},
    'allow-cheats': {'desc': '是否允许使用命令（作弊模式）', 'default': '', 'allowed': ''},
    'allow-flight': {'desc': '是否允许玩家飞行（防止飞行被踢）', 'default': '', 'allowed': ''},
    'allow-inbound-script-debugging': {'desc': '允许脚本调试器监听模式', 'default': '', 'allowed': ''},
    'allow-list': {'desc': '是否启用白名单（需配合 allowlist.json）', 'default': '', 'allowed': ''},
    'allow-outbound-script-debugging': {'desc': '允许脚本调试器连接模式', 'default': '', 'allowed': ''},
    'block-network-ids-are-hashes': {'desc': '使用哈希值作为方块网络ID（跨版本兼容）', 'default': '', 'allowed': ''},
    'broadcast-console-to-ops': {'desc': '控制台输出是否广播给管理员', 'default': '', 'allowed': ''},
    'broadcast-rcon-to-ops': {'desc': '远程控制台输出是否广播给管理员', 'default': '', 'allowed': ''},
    'bug-report-link': {'desc': '自定义错误报告链接', 'default': '', 'allowed': ''},
    'chat-restriction': {'desc': '聊天限制级别：None/Dropped/Disabled', 'default': '', 'allowed': ''},
    'client-side-chunk-generation-enabled': {'desc': '允许客户端在视野外生成区块（视觉优化）', 'default': '', 'allowed': ''},
    'compression-algorithm': {'desc': '网络数据压缩算法（zlib/snappy）', 'default': '', 'allowed': ''},
    'compression-threshold': {'desc': '网络数据压缩阈值（最小压缩大小）', 'default': '', 'allowed': ''},
    'content-log-console-output-enabled': {'desc': '启用内容错误日志输出到控制台', 'default': '', 'allowed': ''},
    'content-log-file-enabled': {'desc': '启用内容错误日志输出到文件', 'default': '', 'allowed': ''},
    'content-log-level': {'desc': '内容日志级别（error/info等）', 'default': '', 'allowed': ''},
    'default-player-permission-level': {'desc': '新玩家默认权限等级（visitor/member/operator）', 'default': '', 'allowed': ''},
    'difficulty': {'desc': '世界难度：peaceful=和平, easy=简单, normal=普通, hard=困难', 'default': '', 'allowed': ''},
    'disable-custom-skins': {'desc': '禁止使用自定义皮肤（仅允许官方皮肤）', 'default': '', 'allowed': ''},
    'disable-persona': {'desc': '内部使用，禁止角色功能', 'default': '', 'allowed': ''},
    'disable-player-interaction': {'desc': '禁止玩家间交互（非强制）', 'default': '', 'allowed': ''},
    'enable-code-of-conduct': {'desc': '启用行为准则', 'default': '', 'allowed': ''},
    'enable-jmx-monitoring': {'desc': '启用JMX监控（Java管理扩展）', 'default': '', 'allowed': ''},
    'enable-lan-visibility': {'desc': '启用局域网广播可见性', 'default': '', 'allowed': ''},
    'enable-query': {'desc': '启用GameSpy4协议查询', 'default': '', 'allowed': ''},
    'enable-rcon': {'desc': '启用远程控制台（RCON）', 'default': '', 'allowed': ''},
    'enable-status': {'desc': '在服务器列表中显示为在线', 'default': '', 'allowed': ''},
    'enforce-secure-profile': {'desc': '强制要求安全资料（微软账号验证）', 'default': '', 'allowed': ''},
    'enforce-whitelist': {'desc': '强制白名单（白名单外的玩家踢出）', 'default': '', 'allowed': ''},
    'entity-broadcast-range-percentage': {'desc': '实体广播范围百分比', 'default': '', 'allowed': ''},
    'force-gamemode': {'desc': '强制使用服务器设定的游戏模式（覆盖玩家存档）', 'default': '', 'allowed': ''},
    'function-permission-level': {'desc': '函数权限等级', 'default': '', 'allowed': ''},
    'gamemode': {'desc': '新玩家默认游戏模式：survival=生存, creative=创造, adventure=冒险', 'default': '', 'allowed': ''},
    'generate-structures': {'desc': '是否生成结构（村庄、神庙等）', 'default': '', 'allowed': ''},
    'generator-settings': {'desc': '世界生成器自定义设置（JSON格式）', 'default': '', 'allowed': ''},
    'hardcore': {'desc': '是否启用极限模式（死后无法重生）', 'default': '', 'allowed': ''},
    'hide-online-players': {'desc': '隐藏在线玩家列表', 'default': '', 'allowed': ''},
    'initial-disabled-packs': {'desc': '初始禁用的资源/行为包列表', 'default': '', 'allowed': ''},
    'initial-enabled-packs': {'desc': '初始启用的资源/行为包（默认vanilla）', 'default': '', 'allowed': ''},
    'level-name': {'desc': '世界名称（存档文件夹名）', 'default': '', 'allowed': ''},
    'level-seed': {'desc': '世界种子（留空随机）', 'default': '', 'allowed': ''},
    'level-type': {'desc': '世界类型：minecraft:normal=标准, minecraft:flat=超平坦', 'default': '', 'allowed': ''},
    'log-ips': {'desc': '是否记录玩家IP地址', 'default': '', 'allowed': ''},
    'management-server-allowed-origins': {'desc': '管理服务器允许的来源域名', 'default': '', 'allowed': ''},
    'management-server-enabled': {'desc': '是否启用管理服务器（Web API）', 'default': '', 'allowed': ''},
    'management-server-host': {'desc': '管理服务器绑定地址', 'default': '', 'allowed': ''},
    'management-server-port': {'desc': '管理服务器端口', 'default': '', 'allowed': ''},
    'management-server-secret': {'desc': '管理服务器密钥（随机文本）', 'default': '', 'allowed': ''},
    'management-server-tls-enabled': {'desc': '管理服务器启用TLS加密', 'default': '', 'allowed': ''},
    'management-server-tls-keystore': {'desc': 'TLS密钥库文件路径', 'default': '', 'allowed': ''},
    'management-server-tls-keystore-password': {'desc': 'TLS密钥库密码', 'default': '', 'allowed': ''},
    'max-chained-neighbor-updates': {'desc': '最大连锁方块更新次数', 'default': '', 'allowed': ''},
    'max-players': {'desc': '最大同时在线玩家数', 'default': '', 'allowed': ''},
    'max-threads': {'desc': '服务器最大线程数（0=自动）', 'default': '', 'allowed': ''},
    'max-tick-time': {'desc': '每 tick 最大耗时毫秒数（超时看门狗重启）', 'default': '', 'allowed': ''},
    'max-world-size': {'desc': '世界最大半径（方块数）', 'default': '', 'allowed': ''},
    'motd': {'desc': '服务器列表显示的描述信息', 'default': '', 'allowed': ''},
    'network-compression-threshold': {'desc': '网络压缩阈值（字节）', 'default': '', 'allowed': ''},
    'online-mode': {'desc': '是否启用Xbox Live正版验证（推荐开启）', 'default': '', 'allowed': ''},
    'op-permission-level': {'desc': '管理员权限等级（1-4）', 'default': '', 'allowed': ''},
    'pause-when-empty-seconds': {'desc': '无人时暂停服务器运行（秒数）', 'default': '', 'allowed': ''},
    'player-idle-timeout': {'desc': '玩家挂机踢出时间（分钟，0=不踢）', 'default': '', 'allowed': ''},
    'player-movement-action-direction-threshold': {'desc': '玩家攻击方向容差值', 'default': '', 'allowed': ''},
    'player-position-acceptance-threshold': {'desc': '玩家位置同步容差值', 'default': '', 'allowed': ''},
    'prevent-proxy-connections': {'desc': '阻止代理连接', 'default': '', 'allowed': ''},
    'query.port': {'desc': 'GameSpy4查询端口', 'default': '', 'allowed': ''},
    'rate-limit': {'desc': '速率限制（每秒数据包数，0=不限）', 'default': '', 'allowed': ''},
    'rcon.password': {'desc': 'RCON远程控制台密码', 'default': '', 'allowed': ''},
    'rcon.port': {'desc': 'RCON远程控制台端口', 'default': '', 'allowed': ''},
    'region-file-compression': {'desc': '区域文件压缩算法（deflate/zlib）', 'default': '', 'allowed': ''},
    'require-resource-pack': {'desc': '强制要求客户端使用资源包', 'default': '', 'allowed': ''},
    'resource-pack': {'desc': '资源包下载URL', 'default': '', 'allowed': ''},
    'resource-pack-id': {'desc': '资源包UUID', 'default': '', 'allowed': ''},
    'resource-pack-prompt': {'desc': '资源包提示信息', 'default': '', 'allowed': ''},
    'resource-pack-sha1': {'desc': '资源包SHA1校验值', 'default': '', 'allowed': ''},
    'script-debugger-auto-attach': {'desc': '脚本调试器自动附加模式：disabled/connect/listen', 'default': '', 'allowed': ''},
    'server-authoritative-block-breaking-pick-range-scalar': {'desc': '服务端权威方块破坏范围缩放比率', 'default': '', 'allowed': ''},
    'server-authoritative-dismount-strict': {'desc': '严格模式：骑乘物下客位置验证', 'default': '', 'allowed': ''},
    'server-authoritative-entity-interactions-strict': {'desc': '严格模式：实体交互验证', 'default': '', 'allowed': ''},
    'server-authoritative-movement-strict': {'desc': '严格模式：玩家移动验证（防加速/瞬移）', 'default': '', 'allowed': ''},
    'server-build-radius-ratio': {'desc': '建筑半径比例（限制玩家建筑范围）', 'default': '', 'allowed': ''},
    'server-ip': {'desc': '服务器绑定IP地址（留空=所有网卡）', 'default': '', 'allowed': ''},
    'server-name': {'desc': '服务器显示名称', 'default': '', 'allowed': ''},
    'server-port': {'desc': '服务器IPv4端口（默认19132）', 'default': '', 'allowed': ''},
    'server-portv6': {'desc': '服务器IPv6端口（默认19133）', 'default': '', 'allowed': ''},
    'simulation-distance': {'desc': '模拟距离（区块数）', 'default': '', 'allowed': ''},
    'spawn-protection': {'desc': '出生点保护半径（区块数）', 'default': '', 'allowed': ''},
    'status-heartbeat-interval': {'desc': '状态心跳间隔（毫秒）', 'default': '', 'allowed': ''},
    'sync-chunk-writes': {'desc': '同步写入区块数据（防数据损坏）', 'default': '', 'allowed': ''},
    'text-filtering-config': {'desc': '文本过滤配置文件路径', 'default': '', 'allowed': ''},
    'text-filtering-version': {'desc': '文本过滤版本号', 'default': '', 'allowed': ''},
    'texturepack-required': {'desc': '强制要求使用纹理包', 'default': '', 'allowed': ''},
    'tick-distance': {'desc': 'Tick模拟距离（玩家周围区块数）', 'default': '', 'allowed': ''},
    'use-native-transport': {'desc': '使用原生传输优化（Linux推荐开启）', 'default': '', 'allowed': ''},
    'view-distance': {'desc': '视距（区块数）', 'default': '', 'allowed': ''},
    'white-list': {'desc': '是否启用白名单（旧版，建议用allow-list）', 'default': '', 'allowed': ''},
}
class PackManagerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Minecraft Bedrock 服务器与存档管理器 v9.2")
        self.setMinimumSize(1080, 720)

        # 配置存储
        self.settings = QSettings("Minecraft", "BedrockAddonInstaller")

        # Data storage
        self.server_root_path = ""
        self.loaded_world_name = ""
        self.loaded_world_path = ""
        self.world_behavior_packs_data = []
        self.world_resource_packs_data = []
        self.world_behavior_json_path = ""
        self.world_resource_json_path = ""
        self.server_pack_uuid_to_manifest_details = {} # New: To map UUID to manifest name & other details

        # Server Process
        self.server_process = None
        if platform.system() == "Windows":
            self.server_executable_name = "bedrock_server.exe"
        elif platform.system() == "Linux":
            self.server_executable_name = "bedrock_server" # May need chmod +x
        else: # macOS or other
            self.server_executable_name = "bedrock_server" # Adjust as needed
            QMessageBox.information(self, "提示", f"服务器可执行文件名默认为 '{self.server_executable_name}'. 如果不同,请在代码中修改.")


        # Set styles
        self.setup_styles()

        # Create main window widget
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(14, 14, 14, 10)
        main_layout.setSpacing(12)

        # Create top control bar
        self.create_top_controls(main_layout)

        # 主工作区使用一级标签导航，每个任务页面可使用完整窗口宽度。
        self.workspace_tabs = QTabWidget()
        self.workspace_tabs.setObjectName("workspaceTabs")
        self.workspace_tabs.setDocumentMode(True)
        main_layout.addWidget(self.workspace_tabs, 1)

        world_management_group = self.create_world_management_section()
        self.workspace_tabs.addTab(world_management_group, "世界与备份")

        server_pack_management_group = self.create_server_pack_management_section()
        self.workspace_tabs.addTab(server_pack_management_group, "服务器包")
        
        server_control_group = self.create_server_control_section()
        self.workspace_tabs.addTab(server_control_group, "控制台")

        world_packs_page = QWidget()
        world_packs_layout = QVBoxLayout(world_packs_page)
        world_packs_layout.setContentsMargins(10, 10, 10, 10)
        world_packs_layout.setSpacing(12)
        self.create_pack_import_section(world_packs_layout)
        self.create_world_pack_management_section(world_packs_layout)
        self.workspace_tabs.addTab(world_packs_page, "世界包配置")

        # Create status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.update_status("请先加载服务器根目录")

        # Initialize disable all world related controls
        self.disable_all_world_specific_controls()
        self.disable_server_specific_controls() # New: disable server controls initially

        saved_geometry = self.settings.value("geometry")
        if saved_geometry:
            self.restoreGeometry(saved_geometry)
        saved_window_state = self.settings.value("windowState")
        if saved_window_state:
            self.restoreState(saved_window_state)
        saved_workspace_tab = self.settings.value("workspaceTab", 0, type=int)
        if 0 <= saved_workspace_tab < self.workspace_tabs.count():
            self.workspace_tabs.setCurrentIndex(saved_workspace_tab)

        # 恢复上次的工作目录
        self.restore_last_directory()

    def restore_last_directory(self):
        """恢复上次的工作目录"""
        last_path = self.settings.value("lastServerPath", "")
        if last_path and os.path.isdir(last_path):
            self.server_root_path = last_path
            self.server_root_display_edit.setText(last_path)
            self.server_root_label.setText(f"目录: {last_path}")
            self.server_root_label.setToolTip(last_path)
            self.update_status(f"已恢复目录: {last_path}", "success")
            
            self.refresh_worlds_list()
            self.refresh_server_packs_list()
            self.enable_server_specific_controls()
            
            self.reset_world_specific_ui()
            self.disable_all_world_specific_controls()
            
            are_quick_access_buttons_enabled = bool(self.server_root_path)
            self.quick_access_worlds_btn.setEnabled(are_quick_access_buttons_enabled)
            self.quick_access_bp_btn.setEnabled(are_quick_access_buttons_enabled)
            self.quick_access_rp_btn.setEnabled(are_quick_access_buttons_enabled)
        else:
            self.update_status("请选择服务器根目录", "info")

    def setup_styles(self):
        """设置应用程序样式"""
        app_font = QFont("Microsoft YaHei", 10)
        QApplication.setFont(app_font)

        self.dark_palette = QPalette()
        self.dark_palette.setColor(QPalette.ColorRole.Window, QColor(53, 53, 53))
        self.dark_palette.setColor(QPalette.ColorRole.WindowText, QColor(255, 255, 255))
        self.dark_palette.setColor(QPalette.ColorRole.Base, QColor(35, 35, 35)) # For QTextEdit background
        self.dark_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(45, 45, 45))
        self.dark_palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(25, 25, 25))
        self.dark_palette.setColor(QPalette.ColorRole.ToolTipText, QColor(255, 255, 255))
        self.dark_palette.setColor(QPalette.ColorRole.Text, QColor(255, 255, 255)) # For QTextEdit text
        self.dark_palette.setColor(QPalette.ColorRole.Button, QColor(53, 53, 53))
        self.dark_palette.setColor(QPalette.ColorRole.ButtonText, QColor(255, 255, 255))
        self.dark_palette.setColor(QPalette.ColorRole.Link, QColor(42, 130, 218))
        self.dark_palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
        self.dark_palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))

        self.light_palette = QPalette()
        self.setPalette(self.light_palette)

        self.dark_mode_btn = QPushButton("切换深色模式")
        self.dark_mode_btn.clicked.connect(self.toggle_dark_mode)
        self.dark_mode_btn.setCheckable(True)
        self.dark_mode_btn.setChecked(self.settings.value("darkMode", False, type=bool))
        self.apply_theme()

    def apply_theme(self):
        """应用统一的浅色或深色界面样式。"""
        dark = self.dark_mode_btn.isChecked()
        if dark:
            QApplication.instance().setPalette(self.dark_palette)
            colors = {
                "window": "#171b24", "surface": "#202631", "raised": "#28313e",
                "input": "#151a22", "text": "#e7edf5", "muted": "#a2adbb",
                "border": "#354152", "hover": "#303b4b", "selection": "#315f93",
                "accent": "#67a8f5", "accent_hover": "#82b8f7", "disabled": "#768293"
            }
            self.dark_mode_btn.setText("切换浅色模式")
        else:
            QApplication.instance().setPalette(self.light_palette)
            colors = {
                "window": "#f3f6fa", "surface": "#ffffff", "raised": "#f7f9fc",
                "input": "#ffffff", "text": "#1c2735", "muted": "#657386",
                "border": "#d8e0ea", "hover": "#edf2f8", "selection": "#dcecff",
                "accent": "#246fca", "accent_hover": "#185cae", "disabled": "#98a3b2"
            }
            self.dark_mode_btn.setText("切换深色模式")

        QApplication.instance().setStyleSheet(f"""
            QWidget {{ color: {colors['text']}; }}
            QMainWindow, QDialog {{ background: {colors['window']}; }}
            QFrame#headerBar {{ background: {colors['surface']}; border: 1px solid {colors['border']}; border-radius: 12px; }}
            QGroupBox {{ background: {colors['surface']}; border: 1px solid {colors['border']}; border-radius: 10px; margin-top: 12px; padding: 14px 10px 10px 10px; font-weight: 600; }}
            QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 5px; color: {colors['muted']}; }}
            QLabel#packAuditSummary {{ color: {colors['muted']}; padding: 2px 3px; }}
            QPushButton {{ background: {colors['raised']}; border: 1px solid {colors['border']}; border-radius: 7px; padding: 7px 12px; min-height: 20px; }}
            QPushButton:hover {{ background: {colors['hover']}; border-color: {colors['accent']}; }}
            QPushButton:pressed {{ background: {colors['selection']}; }}
            QPushButton:disabled {{ color: {colors['disabled']}; background: {colors['window']}; border-color: {colors['border']}; }}
            QPushButton[primary="true"] {{ color: white; background: {colors['accent']}; border-color: {colors['accent']}; font-weight: 600; }}
            QPushButton[primary="true"]:hover {{ background: {colors['accent_hover']}; }}
            QLineEdit, QTextEdit, QTreeWidget, QTableWidget, QComboBox {{ background: {colors['input']}; border: 1px solid {colors['border']}; border-radius: 7px; padding: 6px; selection-background-color: {colors['selection']}; }}
            QLineEdit:focus, QTextEdit:focus, QTreeWidget:focus, QComboBox:focus {{ border: 1px solid {colors['accent']}; }}
            QTreeWidget, QTableWidget {{ alternate-background-color: {colors['raised']}; }}
            QTreeWidget::item, QTableWidget::item {{ padding: 5px 3px; }}
            QTreeWidget::item:selected, QTableWidget::item:selected {{ background: {colors['selection']}; }}
            QHeaderView::section {{ background: {colors['raised']}; color: {colors['muted']}; border: 0; border-bottom: 1px solid {colors['border']}; padding: 7px 6px; font-weight: 600; }}
            QTabWidget::pane {{ border: 1px solid {colors['border']}; border-radius: 8px; background: {colors['surface']}; top: -1px; }}
            QTabWidget#workspaceTabs::pane {{ border: 0; background: transparent; top: 0; }}
            QTabBar::tab {{ background: {colors['raised']}; border: 1px solid {colors['border']}; padding: 9px 14px; margin-right: 4px; border-top-left-radius: 7px; border-top-right-radius: 7px; }}
            QTabBar::tab:selected {{ background: {colors['surface']}; color: {colors['accent']}; border-bottom-color: {colors['surface']}; font-weight: 600; }}
            QTabBar::tab:hover {{ background: {colors['hover']}; }}
            QStatusBar {{ background: {colors['surface']}; border-top: 1px solid {colors['border']}; }}
            QSplitter::handle {{ background: {colors['border']}; }}
            QScrollBar:vertical {{ background: {colors['window']}; width: 10px; margin: 2px; }}
            QScrollBar::handle:vertical {{ background: {colors['border']}; border-radius: 4px; min-height: 24px; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
            QToolTip {{ background: {colors['surface']}; color: {colors['text']}; border: 1px solid {colors['border']}; padding: 5px; }}
        """)
        self.dark_mode_btn.setText("切换浅色模式" if dark else "切换深色模式")

    def create_top_controls(self, parent_layout):
        """创建顶部控制栏"""
        top_frame = QFrame()
        top_frame.setObjectName("headerBar")
        top_frame.setFrameStyle(QFrame.Shape.StyledPanel)
        top_controls_layout = QHBoxLayout(top_frame)
        top_controls_layout.setContentsMargins(14, 10, 14, 10)
        top_controls_layout.setSpacing(10)

        load_server_btn = QPushButton("加载服务器根目录")
        load_server_btn.setProperty("primary", True)
        load_server_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DirOpenIcon))
        load_server_btn.clicked.connect(self.select_server_root_directory)
        top_controls_layout.addWidget(load_server_btn)

        self.server_root_label = QLabel("未加载服务器根目录")
        self.server_root_label.setObjectName("serverRootLabel")
        self.server_root_label.setToolTip("当前服务器根目录")
        self.server_root_label.setMinimumWidth(80)
        self.server_root_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        top_controls_layout.addWidget(self.server_root_label, 1)
        
        quick_access_group = QGroupBox("快速访问")
        quick_access_layout = QHBoxLayout(quick_access_group)

        btn_open_worlds = QPushButton("Worlds")
        btn_open_worlds.clicked.connect(lambda: self.open_server_folder("worlds"))
        quick_access_layout.addWidget(btn_open_worlds)
        self.quick_access_worlds_btn = btn_open_worlds

        btn_open_bp = QPushButton("Behavior Packs")
        btn_open_bp.clicked.connect(lambda: self.open_server_folder("behavior_packs"))
        quick_access_layout.addWidget(btn_open_bp)
        self.quick_access_bp_btn = btn_open_bp

        btn_open_rp = QPushButton("Resource Packs")
        btn_open_rp.clicked.connect(lambda: self.open_server_folder("resource_packs"))
        quick_access_layout.addWidget(btn_open_rp)
        self.quick_access_rp_btn = btn_open_rp
        
        top_controls_layout.addWidget(quick_access_group)

        top_controls_layout.addWidget(self.dark_mode_btn)

        parent_layout.addWidget(top_frame)

    # --- 修改 create_..._section 方法,移除 parent_layout 参数,返回 QGroupBox ---
    def create_world_management_section(self): # 移除 parent_layout
        group = QGroupBox("世界管理")
        layout = QVBoxLayout(group)

        dir_layout = QHBoxLayout()
        self.server_root_display_edit = QLineEdit()
        self.server_root_display_edit.setReadOnly(True)
        dir_layout.addWidget(QLabel("服务器根目录:"))
        dir_layout.addWidget(self.server_root_display_edit)

        self.select_server_root_btn = QPushButton("选择目录")
        self.select_server_root_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DirOpenIcon))
        self.select_server_root_btn.clicked.connect(self.select_server_root_directory)
        dir_layout.addWidget(self.select_server_root_btn)
        layout.addLayout(dir_layout)

        self.worlds_list = QTreeWidget()
        self.worlds_list.setHeaderLabels(["世界名称", "最后修改时间"])
        self.worlds_list.setColumnWidth(0, 200)
        self.worlds_list.setColumnWidth(1, 150)
        self.worlds_list.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.worlds_list.header().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.worlds_list.itemSelectionChanged.connect(self.on_world_select)
        layout.addWidget(self.worlds_list)

        buttons_layout = QHBoxLayout()
        self.load_world_btn = QPushButton("加载选中世界")
        self.load_world_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowRight))
        self.load_world_btn.clicked.connect(self.load_selected_world)
        buttons_layout.addWidget(self.load_world_btn)

        self.backup_world_btn = QPushButton("备份选中世界")
        self.backup_world_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
        self.backup_world_btn.clicked.connect(self.backup_selected_world)
        buttons_layout.addWidget(self.backup_world_btn)
        
        self.restore_world_btn = QPushButton("从备份恢复")
        self.restore_world_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogResetButton))
        self.restore_world_btn.clicked.connect(self.restore_world_dialog)
        buttons_layout.addWidget(self.restore_world_btn)

        self.edit_world_settings_btn = QPushButton("编辑世界设置")
        self.edit_world_settings_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileIcon))
        self.edit_world_settings_btn.clicked.connect(self.edit_world_settings)
        buttons_layout.addWidget(self.edit_world_settings_btn)

        self.edit_nbt_btn = QPushButton("编辑 NBT")
        self.edit_nbt_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView))
        self.edit_nbt_btn.clicked.connect(self.open_nbt_editor)
        buttons_layout.addWidget(self.edit_nbt_btn)

        layout.addLayout(buttons_layout)
        
        self.load_world_btn.setEnabled(False)
        self.backup_world_btn.setEnabled(False)
        self.restore_world_btn.setEnabled(False)
        self.edit_world_settings_btn.setEnabled(False)
        self.edit_nbt_btn.setEnabled(False)
        
        return group


    def create_server_pack_management_section(self):
        group = QGroupBox("服务器包管理")
        layout = QVBoxLayout(group)

        search_sort_layout = QHBoxLayout()
        self.server_pack_search = QLineEdit()
        self.server_pack_search.setPlaceholderText("按名称, UUID, 版本等搜索包...")
        self.server_pack_search.textChanged.connect(self.filter_server_packs)
        search_sort_layout.addWidget(QLabel("搜索:"))
        search_sort_layout.addWidget(self.server_pack_search)

        self.server_pack_sort = QComboBox()
        self.server_pack_sort.addItems(["按名称 (Manifest)", "按文件夹名", "按版本", "按修改时间 (manifest)"]) # Updated sort options
        self.server_pack_sort.currentTextChanged.connect(self.sort_server_packs)
        search_sort_layout.addWidget(QLabel("排序:"))
        search_sort_layout.addWidget(self.server_pack_sort)
        layout.addLayout(search_sort_layout)

        self.pack_audit_summary = QLabel("完整性检查：加载服务器目录后可扫描包清单与世界配置")
        self.pack_audit_summary.setObjectName("packAuditSummary")
        layout.addWidget(self.pack_audit_summary)

        self.server_bp_tree = QTreeWidget()
        # Updated headers for server pack trees
        self.server_bp_tree.setHeaderLabels(["文件夹名", "名称 (Manifest)", "UUID", "版本", "修改日期"])
        self.server_bp_tree.setColumnWidth(0, 150) # Folder Name
        self.server_bp_tree.setColumnWidth(1, 180) # Manifest Name
        self.server_bp_tree.setColumnWidth(2, 220) # UUID
        self.server_bp_tree.setColumnWidth(3, 70)  # Version
        self.server_bp_tree.setColumnWidth(4, 120) # Mod Date
        self.server_bp_tree.header().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.server_bp_tree.itemSelectionChanged.connect(self.on_server_pack_select)

        self.server_rp_tree = QTreeWidget()
        self.server_rp_tree.setHeaderLabels(["文件夹名", "名称 (Manifest)", "UUID", "版本", "修改日期"])
        self.server_rp_tree.setColumnWidth(0, 150) # Folder Name
        self.server_rp_tree.setColumnWidth(1, 180) # Manifest Name
        self.server_rp_tree.setColumnWidth(2, 220) # UUID
        self.server_rp_tree.setColumnWidth(3, 70)  # Version
        self.server_rp_tree.setColumnWidth(4, 120) # Mod Date
        self.server_rp_tree.header().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.server_rp_tree.itemSelectionChanged.connect(self.on_server_pack_select)

        self.server_pack_type_tabs = QTabWidget()
        self.server_pack_type_tabs.setDocumentMode(True)
        self.server_pack_type_tabs.addTab(self.server_bp_tree, "行为包")
        self.server_pack_type_tabs.addTab(self.server_rp_tree, "资源包")
        self.server_pack_type_tabs.currentChanged.connect(self.on_server_pack_type_tab_changed)
        layout.addWidget(self.server_pack_type_tabs, 1)

        buttons_layout = QHBoxLayout()
        self.refresh_server_packs_btn = QPushButton("刷新列表")
        self.refresh_server_packs_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))        
        self.refresh_server_packs_btn.clicked.connect(self.refresh_server_packs_list)
        buttons_layout.addWidget(self.refresh_server_packs_btn)

        self.quick_add_server_pack_btn = QPushButton("快速添加选中包到世界")
        self.quick_add_server_pack_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        self.quick_add_server_pack_btn.clicked.connect(self.quick_add_selected_server_pack_to_world)
        buttons_layout.addWidget(self.quick_add_server_pack_btn)
        self.audit_packs_btn = QPushButton("检查包完整性")
        self.audit_packs_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxInformation))
        self.audit_packs_btn.clicked.connect(self.audit_pack_integrity)
        buttons_layout.addWidget(self.audit_packs_btn)
        layout.addLayout(buttons_layout)

        self.refresh_server_packs_btn.setEnabled(False)
        self.quick_add_server_pack_btn.setEnabled(False)
        self.audit_packs_btn.setEnabled(False)
        
        return group


    def create_server_control_section(self):
        group = QGroupBox("服务器控制台")
        layout = QVBoxLayout(group)

        actions_layout = QHBoxLayout()
        self.start_server_btn = QPushButton("启动服务器")
        self.start_server_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        self.start_server_btn.clicked.connect(self.start_server)
        actions_layout.addWidget(self.start_server_btn)

        self.stop_server_btn = QPushButton("停止服务器")
        self.stop_server_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaStop))
        self.stop_server_btn.clicked.connect(self.stop_server)
        actions_layout.addWidget(self.stop_server_btn)
        
        self.edit_server_properties_btn = QPushButton("编辑 server.properties")
        self.edit_server_properties_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileIcon)) 
        self.edit_server_properties_btn.clicked.connect(self.edit_server_properties)
        actions_layout.addWidget(self.edit_server_properties_btn)
        layout.addLayout(actions_layout)

        self.server_log_display = QTextEdit()
        self.server_log_display.setReadOnly(True)
        self.server_log_display.setFont(QFont("Consolas", 9)) 
        layout.addWidget(self.server_log_display)

        command_layout = QHBoxLayout()
        self.server_command_input = QLineEdit()
        self.server_command_input.setPlaceholderText("输入服务器命令 (例如: list, say Hello)...")
        self.server_command_input.returnPressed.connect(self.send_server_command) 
        command_layout.addWidget(self.server_command_input)

        self.send_command_btn = QPushButton("发送")
        self.send_command_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOkButton))
        self.send_command_btn.clicked.connect(self.send_server_command)
        command_layout.addWidget(self.send_command_btn)
        layout.addLayout(command_layout)

        # === 启动命令 ===
        startup_group = QGroupBox("启动时自动执行命令")
        startup_group.setStyleSheet("QGroupBox { font-size: 11px; color: #888; }")
        startup_vbox = QVBoxLayout(startup_group)
        startup_hint = QLabel("每行一条命令，服务器启动后自动发送（如 /gamerule showcoordinates true）")
        startup_hint.setStyleSheet("color: #888; font-size: 10px;")
        startup_vbox.addWidget(startup_hint)
        self.startup_commands_edit = QTextEdit()
        self.startup_commands_edit.setMaximumHeight(80)
        self.startup_commands_edit.setPlaceholderText("/gamerule showcoordinates true\n/gamerule dodaylightcycle true\n/time set day")
        startup_vbox.addWidget(self.startup_commands_edit)
        save_startup_btn = QPushButton("保存启动命令")
        save_startup_btn.setStyleSheet("font-size: 10px; padding: 2px 8px;")
        save_startup_btn.clicked.connect(self._save_startup_commands)
        startup_vbox.addWidget(save_startup_btn)
        layout.addWidget(startup_group)

        # 加载已保存的启动命令
        saved_cmds = self.settings.value("startup_commands", "")
        if saved_cmds:
            self.startup_commands_edit.setPlainText(saved_cmds)

        self.update_server_controls_state() 
        return group

    def _save_startup_commands(self):
        cmds = self.startup_commands_edit.toPlainText()
        self.settings.setValue("startup_commands", cmds)
        self.update_status("启动命令已保存", "success")

    def _run_startup_commands(self):
        """服务器启动后执行配置的命令"""
        cmds_text = self.settings.value("startup_commands", "")
        if not cmds_text:
            return
        cmds = [c.strip() for c in cmds_text.split('\n') if c.strip()]
        if not cmds:
            return
        self.server_log_display.append("\n=== 执行启动命令 ===")
        self._send_cmd_sequence(cmds, 0)

    def _send_cmd_sequence(self, cmds, idx):
        """递归发送命令序列，每条间隔 1.5 秒"""
        if idx >= len(cmds):
            self.server_log_display.append("=== 启动命令执行完毕 ===\n")
            return
        cmd = cmds[idx]
        if self.server_process and self.server_process.state() == QProcess.ProcessState.Running:
            self.server_process.write((cmd + '\n').encode('utf-8'))
            self.server_log_display.append("> " + cmd)
        QTimer.singleShot(1500, lambda: self._send_cmd_sequence(cmds, idx + 1))


    def create_pack_import_section(self, parent_layout):
        group_box = QGroupBox("包导入工具")
        layout = QVBoxLayout(group_box)

        import_layout = QHBoxLayout()
        self.import_pack_btn = QPushButton("选择 .mcaddon/.mcpack 导入")
        self.import_pack_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOpenButton))
        self.import_pack_btn.clicked.connect(self.import_pack_dialog)
        import_layout.addWidget(self.import_pack_btn)

        target_layout = QVBoxLayout()
        self.import_target_server_radio = QRadioButton("导入到服务器级文件夹")
        self.import_target_server_radio.setChecked(True)
        self.import_target_server_radio.toggled.connect(self.update_import_options_state)
        target_layout.addWidget(self.import_target_server_radio)

        self.import_target_world_radio = QRadioButton("导入到当前加载的存档")
        self.import_target_world_radio.toggled.connect(self.update_import_options_state)
        target_layout.addWidget(self.import_target_world_radio)
        import_layout.addLayout(target_layout)

        self.import_to_world_subdirs_check = QCheckBox("同时复制包文件到存档文件夹内")
        self.import_to_world_subdirs_check.setChecked(True) 
        import_layout.addWidget(self.import_to_world_subdirs_check)
        layout.addLayout(import_layout)
        parent_layout.addWidget(group_box)

        self.import_pack_btn.setEnabled(False)
        self.import_target_server_radio.setEnabled(False)
        self.import_target_world_radio.setEnabled(False)
        self.import_to_world_subdirs_check.setEnabled(False)

    def create_world_pack_management_section(self, parent_layout):
        pack_config_tabs = QTabWidget()
        pack_config_tabs.setDocumentMode(True)

        behavior_group = QGroupBox("行为包 (world_behavior_packs.json)")
        behavior_layout = QVBoxLayout(behavior_group)
        self.behavior_pack_group_box = behavior_group

        file_controls_bp = QHBoxLayout()
        self.world_behavior_save_btn = QPushButton("保存更改")
        self.world_behavior_save_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
        self.world_behavior_save_btn.clicked.connect(lambda: self.save_world_json_file("behavior"))
        file_controls_bp.addWidget(self.world_behavior_save_btn)

        self.world_behavior_file_status = QLabel("JSON未加载")
        file_controls_bp.addWidget(self.world_behavior_file_status, 1)

        self.world_behavior_export_btn = QPushButton("导出配置")
        self.world_behavior_export_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowUp))
        self.world_behavior_export_btn.clicked.connect(lambda: self.export_pack_config("behavior"))
        file_controls_bp.addWidget(self.world_behavior_export_btn)

        self.world_behavior_import_btn = QPushButton("导入配置")
        self.world_behavior_import_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowDown))
        self.world_behavior_import_btn.clicked.connect(lambda: self.import_pack_config("behavior"))
        file_controls_bp.addWidget(self.world_behavior_import_btn)
        behavior_layout.addLayout(file_controls_bp)

        self.world_behavior_tree = QTreeWidget()
        # Updated headers for world pack trees
        self.world_behavior_tree.setHeaderLabels(["名称 (Manifest)", "Pack ID (UUID)", "版本"])
        self.world_behavior_tree.setColumnWidth(0, 200) # Manifest Name
        self.world_behavior_tree.setColumnWidth(1, 250) # UUID
        self.world_behavior_tree.setColumnWidth(2, 80)  # Version
        self.world_behavior_tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.world_behavior_tree.itemSelectionChanged.connect(lambda: self.on_world_pack_json_entry_select("behavior"))
        behavior_layout.addWidget(self.world_behavior_tree)

        edit_group_bp = QGroupBox("添加/编辑选中条目")
        edit_layout_bp = QVBoxLayout(edit_group_bp)
        id_layout_bp = QHBoxLayout()
        id_layout_bp.addWidget(QLabel("Pack ID (UUID):"))
        self.world_behavior_id_entry = QLineEdit()
        id_layout_bp.addWidget(self.world_behavior_id_entry)
        edit_layout_bp.addLayout(id_layout_bp)
        version_layout_bp = QHBoxLayout()
        version_layout_bp.addWidget(QLabel("版本 (例: 1,0,0):"))
        self.world_behavior_version_entry = QLineEdit()
        version_layout_bp.addWidget(self.world_behavior_version_entry)
        edit_layout_bp.addLayout(version_layout_bp)
        buttons_layout_bp = QHBoxLayout()
        self.world_behavior_add_btn = QPushButton("添加/更新")
        self.world_behavior_add_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        self.world_behavior_add_btn.clicked.connect(lambda: self.add_pack_entry_to_world_json("behavior"))
        buttons_layout_bp.addWidget(self.world_behavior_add_btn)
        self.world_behavior_remove_btn = QPushButton("移除选中")
        self.world_behavior_remove_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon))
        self.world_behavior_remove_btn.clicked.connect(lambda: self.remove_pack_entry_from_world_json("behavior"))
        buttons_layout_bp.addWidget(self.world_behavior_remove_btn)
        self.world_behavior_clear_btn = QPushButton("清空输入")
        self.world_behavior_clear_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogResetButton))
        self.world_behavior_clear_btn.clicked.connect(lambda: self.clear_world_pack_json_entry_fields("behavior"))
        buttons_layout_bp.addWidget(self.world_behavior_clear_btn)
        edit_layout_bp.addLayout(buttons_layout_bp)
        behavior_layout.addWidget(edit_group_bp)
        pack_config_tabs.addTab(behavior_group, "行为包配置")

        resource_group = QGroupBox("资源包 (world_resource_packs.json)")
        resource_layout = QVBoxLayout(resource_group)
        self.resource_pack_group_box = resource_group

        file_controls_rp = QHBoxLayout()
        self.world_resource_save_btn = QPushButton("保存更改")
        self.world_resource_save_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
        self.world_resource_save_btn.clicked.connect(lambda: self.save_world_json_file("resource"))
        file_controls_rp.addWidget(self.world_resource_save_btn)
        self.world_resource_file_status = QLabel("JSON未加载")
        file_controls_rp.addWidget(self.world_resource_file_status, 1)
        self.world_resource_export_btn = QPushButton("导出配置")
        self.world_resource_export_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowUp))
        self.world_resource_export_btn.clicked.connect(lambda: self.export_pack_config("resource"))
        file_controls_rp.addWidget(self.world_resource_export_btn)
        self.world_resource_import_btn = QPushButton("导入配置")
        self.world_resource_import_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowDown))
        self.world_resource_import_btn.clicked.connect(lambda: self.import_pack_config("resource"))
        file_controls_rp.addWidget(self.world_resource_import_btn)
        resource_layout.addLayout(file_controls_rp)

        self.world_resource_tree = QTreeWidget()
        self.world_resource_tree.setHeaderLabels(["名称 (Manifest)", "Pack ID (UUID)", "版本"])
        self.world_resource_tree.setColumnWidth(0, 200) # Manifest Name
        self.world_resource_tree.setColumnWidth(1, 250) # UUID
        self.world_resource_tree.setColumnWidth(2, 80)  # Version
        self.world_resource_tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.world_resource_tree.itemSelectionChanged.connect(lambda: self.on_world_pack_json_entry_select("resource"))
        resource_layout.addWidget(self.world_resource_tree)

        edit_group_rp = QGroupBox("添加/编辑选中条目")
        edit_layout_rp = QVBoxLayout(edit_group_rp)
        id_layout_rp = QHBoxLayout()
        id_layout_rp.addWidget(QLabel("Pack ID (UUID):"))
        self.world_resource_id_entry = QLineEdit()
        id_layout_rp.addWidget(self.world_resource_id_entry)
        edit_layout_rp.addLayout(id_layout_rp)
        version_layout_rp = QHBoxLayout()
        version_layout_rp.addWidget(QLabel("版本 (例: 1,0,0):"))
        self.world_resource_version_entry = QLineEdit()
        version_layout_rp.addWidget(self.world_resource_version_entry)
        edit_layout_rp.addLayout(version_layout_rp)
        buttons_layout_rp = QHBoxLayout()
        self.world_resource_add_btn = QPushButton("添加/更新")
        self.world_resource_add_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        self.world_resource_add_btn.clicked.connect(lambda: self.add_pack_entry_to_world_json("resource"))
        buttons_layout_rp.addWidget(self.world_resource_add_btn)
        self.world_resource_remove_btn = QPushButton("移除选中")
        self.world_resource_remove_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon))
        self.world_resource_remove_btn.clicked.connect(lambda: self.remove_pack_entry_from_world_json("resource"))
        buttons_layout_rp.addWidget(self.world_resource_remove_btn)
        self.world_resource_clear_btn = QPushButton("清空输入")
        self.world_resource_clear_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogResetButton))
        self.world_resource_clear_btn.clicked.connect(lambda: self.clear_world_pack_json_entry_fields("resource"))
        buttons_layout_rp.addWidget(self.world_resource_clear_btn)
        edit_layout_rp.addLayout(buttons_layout_rp)
        resource_layout.addWidget(edit_group_rp)
        pack_config_tabs.addTab(resource_group, "资源包配置")
        parent_layout.addWidget(pack_config_tabs, 1)

        self.world_behavior_save_btn.setEnabled(False)
        self.world_resource_save_btn.setEnabled(False)
        self.world_behavior_export_btn.setEnabled(False)
        self.world_behavior_import_btn.setEnabled(False)
        self.world_resource_export_btn.setEnabled(False)
        self.world_resource_import_btn.setEnabled(False)


    def update_status(self, message, level="info"):
        color_map = {
            "info": "black" if not self.dark_mode_btn.isChecked() else "white",
            "warning": "darkorange",
            "error": "red",
            "success": "green"
        }
        color = color_map.get(level.lower(), "black" if not self.dark_mode_btn.isChecked() else "white")
        
        if self.dark_mode_btn.isChecked() and color == "black":
            color = "lightgray"

        self.status_bar.showMessage(message)
        self.status_bar.setStyleSheet(f"color: {color};")

    def select_server_root_directory(self):
        dir_path = QFileDialog.getExistingDirectory(self, "选择服务器根目录", "", QFileDialog.Option.ShowDirsOnly)
        if dir_path:
            self.server_root_path = dir_path
            self.server_root_display_edit.setText(dir_path) 
            self.server_root_label.setText(f"服务器根目录: {dir_path}")
            self.server_root_label.setToolTip(dir_path)
            self.update_status(f"已加载服务器根目录: {dir_path}", "success")

            self.refresh_worlds_list()
            self.refresh_server_packs_list() # This will also populate server_pack_uuid_to_manifest_details
            self.enable_server_specific_controls()
            
            self.reset_world_specific_ui()
            self.disable_all_world_specific_controls()

            are_quick_access_buttons_enabled = bool(self.server_root_path)
            self.quick_access_worlds_btn.setEnabled(are_quick_access_buttons_enabled)
            self.quick_access_bp_btn.setEnabled(are_quick_access_buttons_enabled)
            self.quick_access_rp_btn.setEnabled(are_quick_access_buttons_enabled)

            # 保存路径
            self.settings.setValue("lastServerPath", dir_path)

    def reset_world_specific_ui(self):
        self.loaded_world_name = ""
        self.loaded_world_path = ""
        self.world_behavior_packs_data = []
        self.world_resource_packs_data = []
        self.world_behavior_json_path = ""
        self.world_resource_json_path = ""

        self.world_behavior_tree.clear()
        self.world_resource_tree.clear()
        self.world_behavior_file_status.setText("JSON未加载")
        self.world_resource_file_status.setText("JSON未加载")
        self.behavior_pack_group_box.setTitle("行为包 (未加载存档 - world_behavior_packs.json)")
        self.resource_pack_group_box.setTitle("资源包 (未加载存档 - world_resource_packs.json)")
        
        self.clear_world_pack_json_entry_fields("behavior")
        self.clear_world_pack_json_entry_fields("resource")


    def refresh_worlds_list(self):
        self.worlds_list.clear()
        self.on_world_select() 

        if not self.server_root_path:
            return

        worlds_dir = os.path.join(self.server_root_path, "worlds")
        if not os.path.exists(worlds_dir):
            self.update_status("未找到 'worlds' 目录", "warning")
            self.restore_world_btn.setEnabled(False)
            return
        
        self.restore_world_btn.setEnabled(True)

        world_count = 0
        for world_name in os.listdir(worlds_dir):
            world_path = os.path.join(worlds_dir, world_name)
            if os.path.isdir(world_path):
                if not (os.path.exists(os.path.join(world_path, "levelname.txt")) or \
                        os.path.exists(os.path.join(world_path, "level.dat"))):
                    continue 

                mtime = os.path.getmtime(world_path)
                mtime_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
                item = QTreeWidgetItem([world_name, mtime_str])
                self.worlds_list.addTopLevelItem(item)
                world_count += 1
        self.update_status(f"已刷新世界列表, 共 {world_count} 个世界", "info")


    def on_world_select(self):
        selected_items = self.worlds_list.selectedItems()
        has_selection = len(selected_items) > 0

        self.load_world_btn.setEnabled(has_selection)
        self.backup_world_btn.setEnabled(has_selection)
        self.edit_world_settings_btn.setEnabled(has_selection and bool(self.loaded_world_name) and self.loaded_world_name == selected_items[0].text(0) if has_selection else False)
        self.edit_nbt_btn.setEnabled(has_selection)


    def load_selected_world(self):
        selected_items = self.worlds_list.selectedItems()
        if not selected_items:
            return

        world_name = selected_items[0].text(0)
        world_path = os.path.join(self.server_root_path, "worlds", world_name)

        if not os.path.exists(world_path):
            QMessageBox.critical(self, "错误", f"世界目录不存在: {world_path}")
            return

        self.loaded_world_name = world_name
        self.loaded_world_path = world_path
        
        self.behavior_pack_group_box.setTitle(f"行为包 ({world_name} - world_behavior_packs.json)")
        self.resource_pack_group_box.setTitle(f"资源包 ({world_name} - world_resource_packs.json)")

        self.world_behavior_json_path = os.path.join(world_path, "world_behavior_packs.json")
        self.world_resource_json_path = os.path.join(world_path, "world_resource_packs.json")

        self.world_behavior_packs_data = [] 
        if os.path.exists(self.world_behavior_json_path):
            try:
                with open(self.world_behavior_json_path, 'r', encoding='utf-8') as f:
                    self.world_behavior_packs_data = json.load(f)
                self.world_behavior_file_status.setText("JSON已加载")
            except json.JSONDecodeError as e:
                QMessageBox.warning(self, "警告", f"加载行为包JSON失败: {str(e)}\n文件可能已损坏.将使用空列表.")
                self.world_behavior_file_status.setText(f"JSON加载失败: {e}")
            except Exception as e:
                QMessageBox.warning(self, "警告", f"加载行为包JSON时发生未知错误: {str(e)}")
                self.world_behavior_file_status.setText(f"JSON加载错误: {e}")
        else:
            self.world_behavior_file_status.setText("JSON不存在 (将创建)")
        self.refresh_world_packs_tree("behavior")


        self.world_resource_packs_data = []
        if os.path.exists(self.world_resource_json_path):
            try:
                with open(self.world_resource_json_path, 'r', encoding='utf-8') as f:
                    self.world_resource_packs_data = json.load(f)
                self.world_resource_file_status.setText("JSON已加载")
            except json.JSONDecodeError as e:
                QMessageBox.warning(self, "警告", f"加载资源包JSON失败: {str(e)}\n文件可能已损坏.将使用空列表.")
                self.world_resource_file_status.setText(f"JSON加载失败: {e}")
            except Exception as e:
                QMessageBox.warning(self, "警告", f"加载资源包JSON时发生未知错误: {str(e)}")
                self.world_resource_file_status.setText(f"JSON加载错误: {e}")
        else:
            self.world_resource_file_status.setText("JSON不存在 (将创建)")
        self.refresh_world_packs_tree("resource")

        self.enable_all_world_specific_controls()
        self.pack_audit_summary.setText(f"世界 {world_name} 已加载，尚未重新检查包配置。")
        self.update_status(f"已加载世界: {world_name}", "success")
        self.on_world_select()

    def backup_selected_world(self):
        selected_items = self.worlds_list.selectedItems()
        if not selected_items:
            return

        world_name = selected_items[0].text(0)

        if not self.server_root_path:
            QMessageBox.warning(self, "错误", "服务器根目录未设置,无法备份.")
            return
        
        world_path = os.path.join(self.server_root_path, "worlds", world_name)

        if not os.path.exists(world_path):
            QMessageBox.critical(self, "错误", f"世界目录不存在: {world_path}")
            return

        backup_dir = os.path.join(self.server_root_path, "world_backups")
        try:
            os.makedirs(backup_dir, exist_ok=True)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"创建备份目录失败: {str(e)}")
            return

        backup_name_base = f"{world_name}_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        backup_type, ok = QInputDialog.getItem(self, "选择备份类型", "请选择备份方式:", ["文件夹复制", "ZIP压缩包"], 0, False)
        if not ok:
            return

        if backup_type == "文件夹复制":
            backup_path = os.path.join(backup_dir, backup_name_base)
            try:
                shutil.copytree(world_path, backup_path)
                self.update_status(f"已创建世界备份 (文件夹): {backup_name_base}", "success")
                QMessageBox.information(self, "成功", f"文件夹备份 '{backup_name_base}' 创建成功!")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"备份世界 (文件夹) 失败: {str(e)}")
        
        elif backup_type == "ZIP压缩包":
            backup_zip_path = os.path.join(backup_dir, f"{backup_name_base}.zip")
            try:
                with zipfile.ZipFile(backup_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    for root, _, files in os.walk(world_path):
                        for file in files:
                            file_full_path = os.path.join(root, file)
                            archive_name = os.path.relpath(file_full_path, world_path)
                            zipf.write(file_full_path, archive_name)
                self.update_status(f"已创建世界备份 (ZIP): {backup_name_base}.zip", "success")
                QMessageBox.information(self, "成功", f"ZIP备份 '{backup_name_base}.zip' 创建成功!")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"备份世界 (ZIP) 失败: {str(e)}")


    def restore_world_dialog(self):
        if not self.server_root_path:
            QMessageBox.warning(self, "警告", "请先加载服务器根目录.")
            return
            
        selected_items = self.worlds_list.selectedItems()
        if not selected_items:
            QMessageBox.information(self, "提示", "请先在左侧世界列表中选择要恢复到的目标世界.")
            return
        target_world_name = selected_items[0].text(0)

        backup_dir = os.path.join(self.server_root_path, "world_backups")
        if not os.path.exists(backup_dir) or not os.listdir(backup_dir):
            QMessageBox.information(self, "提示", "没有找到 'world_backups' 目录或备份为空.")
            return

        backups = []
        for f_name in os.listdir(backup_dir):
            if f_name.startswith(target_world_name + "_backup_") and \
               (os.path.isdir(os.path.join(backup_dir, f_name)) or f_name.endswith(".zip")):
                backups.append(f_name)
        
        if not backups:
            QMessageBox.information(self, "提示", f"没有找到 '{target_world_name}' 的可用备份.")
            return

        backups.sort(reverse=True) 
        backup_to_restore, ok = QInputDialog.getItem(self, "选择要恢复的备份", f"恢复到世界 '{target_world_name}':", backups, 0, False)

        if ok and backup_to_restore:
            self.restore_world(target_world_name, backup_to_restore, backup_dir)

    def restore_world(self, world_name, backup_name, backup_dir_path):
        target_world_path = os.path.join(self.server_root_path, "worlds", world_name)
        source_backup_path = os.path.join(backup_dir_path, backup_name)

        if not os.path.exists(source_backup_path):
            QMessageBox.critical(self, "错误", f"备份源不存在: {source_backup_path}")
            return

        reply = QMessageBox.warning(self, "确认恢复",
                                   f"确定要用备份 '{backup_name}' 覆盖世界 '{world_name}' 吗?\n当前世界 '{world_name}' 的内容将被删除!",
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                   QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.No:
            return

        try:
            if os.path.exists(target_world_path):
                shutil.rmtree(target_world_path)
            
            if os.path.isdir(source_backup_path): 
                shutil.copytree(source_backup_path, target_world_path)
                self.update_status(f"已从文件夹备份恢复世界: {world_name}", "success")
            elif backup_name.endswith(".zip"): 
                os.makedirs(target_world_path, exist_ok=True)
                with zipfile.ZipFile(source_backup_path, 'r') as zip_ref:
                    zip_ref.extractall(target_world_path)
                self.update_status(f"已从ZIP备份恢复世界: {world_name}", "success")
            else:
                QMessageBox.critical(self, "错误", f"未知的备份格式: {backup_name}")
                return

            self.refresh_worlds_list()
            if self.loaded_world_name == world_name: 
                self.load_selected_world() 
        except Exception as e:
            QMessageBox.critical(self, "错误", f"恢复世界失败: {str(e)}")


    def enable_server_specific_controls(self):
        is_root_loaded = bool(self.server_root_path)
        self.import_pack_btn.setEnabled(is_root_loaded)
        self.import_target_server_radio.setEnabled(is_root_loaded)
        self.refresh_server_packs_btn.setEnabled(is_root_loaded)
        self.audit_packs_btn.setEnabled(is_root_loaded)
        self.restore_world_btn.setEnabled(is_root_loaded and os.path.exists(os.path.join(self.server_root_path, "worlds")))

        self.edit_server_properties_btn.setEnabled(is_root_loaded)
        self.update_server_controls_state()

        self.quick_access_worlds_btn.setEnabled(is_root_loaded)
        self.quick_access_bp_btn.setEnabled(is_root_loaded)
        self.quick_access_rp_btn.setEnabled(is_root_loaded)

    def disable_server_specific_controls(self):
        self.import_pack_btn.setEnabled(False)
        self.import_target_server_radio.setEnabled(False)
        self.refresh_server_packs_btn.setEnabled(False)
        self.audit_packs_btn.setEnabled(False)
        self.restore_world_btn.setEnabled(False)
        
        self.edit_server_properties_btn.setEnabled(False)
        self.update_server_controls_state() 

        self.quick_access_worlds_btn.setEnabled(False)
        self.quick_access_bp_btn.setEnabled(False)
        self.quick_access_rp_btn.setEnabled(False)


    def enable_all_world_specific_controls(self):
        is_world_loaded = bool(self.loaded_world_name)
        self.import_target_world_radio.setEnabled(is_world_loaded)
        self.update_import_options_state()

        for pack_type in ["behavior", "resource"]:
            id_entry = getattr(self, f"world_{pack_type}_id_entry")
            version_entry = getattr(self, f"world_{pack_type}_version_entry")
            add_btn = getattr(self, f"world_{pack_type}_add_btn")
            clear_btn = getattr(self, f"world_{pack_type}_clear_btn")
            save_btn = getattr(self, f"world_{pack_type}_save_btn")
            export_btn = getattr(self, f"world_{pack_type}_export_btn")
            import_btn = getattr(self, f"world_{pack_type}_import_btn")

            id_entry.setEnabled(is_world_loaded)
            version_entry.setEnabled(is_world_loaded)
            add_btn.setEnabled(is_world_loaded)
            clear_btn.setEnabled(is_world_loaded)
            save_btn.setEnabled(is_world_loaded)
            export_btn.setEnabled(is_world_loaded)
            import_btn.setEnabled(is_world_loaded)
        
        self.quick_add_server_pack_btn.setEnabled(is_world_loaded and (len(self.server_bp_tree.selectedItems()) > 0 or len(self.server_rp_tree.selectedItems()) > 0))
        self.on_world_pack_json_entry_select("behavior") 
        self.on_world_pack_json_entry_select("resource")


    def disable_all_world_specific_controls(self):
        self.import_target_world_radio.setEnabled(False)
        self.import_to_world_subdirs_check.setEnabled(False) 
        self.quick_add_server_pack_btn.setEnabled(False)
        self.edit_world_settings_btn.setEnabled(False)


        for pack_type in ["behavior", "resource"]:
            getattr(self, f"world_{pack_type}_id_entry").setEnabled(False)
            getattr(self, f"world_{pack_type}_version_entry").setEnabled(False)
            getattr(self, f"world_{pack_type}_add_btn").setEnabled(False)
            getattr(self, f"world_{pack_type}_remove_btn").setEnabled(False)
            getattr(self, f"world_{pack_type}_clear_btn").setEnabled(False)
            getattr(self, f"world_{pack_type}_save_btn").setEnabled(False)
            getattr(self, f"world_{pack_type}_export_btn").setEnabled(False)
            getattr(self, f"world_{pack_type}_import_btn").setEnabled(False)


    def refresh_server_packs_list(self):
        self.server_bp_tree.clear()
        self.server_rp_tree.clear()
        self.server_pack_uuid_to_manifest_details.clear() # Clear the map before repopulating
        self.on_server_pack_select()

        if not self.server_root_path:
            return

        pack_dirs = {
            "behavior": os.path.join(self.server_root_path, "behavior_packs"),
            "resource": os.path.join(self.server_root_path, "resource_packs")
        }
        trees = {"behavior": self.server_bp_tree, "resource": self.server_rp_tree}

        for pack_type, pack_dir_path in pack_dirs.items():
            tree = trees[pack_type]
            if os.path.exists(pack_dir_path):
                for pack_folder_name in os.listdir(pack_dir_path): # pack_folder_name is the directory name
                    pack_path = os.path.join(pack_dir_path, pack_folder_name)
                    if os.path.isdir(pack_path):
                        manifest_path = os.path.join(pack_path, "manifest.json")
                        mod_time_str = ""
                        manifest_name_str = "N/A"
                        uuid_str = "N/A"
                        version_str_display = "N/A"
                        version_list = [0,0,0]

                        if os.path.exists(manifest_path):
                            try:
                                with open(manifest_path, 'r', encoding='utf-8') as f:
                                    manifest = json.load(f)
                                header = manifest.get("header", {})
                                manifest_name_str = header.get("name", "N/A")
                                # Attempt to decode if it's a pack name string like "pack.name"
                                if manifest_name_str.startswith("pack.") or manifest_name_str.startswith("resourcePack.") or manifest_name_str.startswith("behaviorPack.") :
                                    # Look for texts/en_US.lang (or other lang)
                                    lang_path_us = os.path.join(pack_path, "texts", "en_US.lang")
                                    # lang_path_cn = os.path.join(pack_path, "texts", "zh_CN.lang") # Example for Chinese
                                    # selected_lang_path = lang_path_cn if os.path.exists(lang_path_cn) else lang_path_us
                                    selected_lang_path = lang_path_us # Default to en_US for simplicity

                                    if os.path.exists(selected_lang_path):
                                        try:
                                            with open(selected_lang_path, 'r', encoding='utf-8') as lang_f:
                                                for line in lang_f:
                                                    if '=' in line:
                                                        key, value = line.split('=', 1)
                                                        if key.strip() == manifest_name_str:
                                                            manifest_name_str = value.strip()
                                                            break
                                        except Exception:
                                            pass # Keep original manifest_name_str if lang file parsing fails

                                uuid_str = header.get("uuid", "N/A")
                                version_list = header.get("version", [0,0,0])
                                if isinstance(version_list, list) and len(version_list) > 0:
                                     version_str_display = '.'.join(map(str, version_list))
                                else:
                                     version_list = [0,0,0] # ensure it's a list for storing
                                     version_str_display = "0.0.0"

                                mod_time = os.path.getmtime(manifest_path)
                                mod_time_str = datetime.fromtimestamp(mod_time).strftime("%Y-%m-%d %H:%M")

                                if uuid_str != "N/A":
                                    self.server_pack_uuid_to_manifest_details[uuid_str] = {
                                        "name": manifest_name_str,
                                        "version_list": version_list,
                                        "type": pack_type,
                                        "folder_name": pack_folder_name
                                    }
                            except Exception as e:
                                self.update_status(f"读取 {pack_folder_name} manifest.json 失败: {e}", "warning")
                        
                        # Columns: Folder Name, Manifest Name, UUID, Version, Mod Date
                        item = QTreeWidgetItem([pack_folder_name, manifest_name_str, uuid_str, version_str_display, mod_time_str])
                        item.setData(0, Qt.ItemDataRole.UserRole, os.path.getmtime(pack_path)) 
                        if mod_time_str: 
                             item.setData(4, Qt.ItemDataRole.UserRole, mod_time) # For sorting by manifest mod time (col 4)
                        tree.addTopLevelItem(item)
            
        self.filter_server_packs() 
        self.sort_server_packs() 
        self.update_status("已刷新服务器包列表", "info")
        # After refreshing server packs, also refresh world packs if a world is loaded,
        # as the names might have updated.
        if self.loaded_world_name:
            self.refresh_world_packs_tree("behavior")
            self.refresh_world_packs_tree("resource")
        self.pack_audit_summary.setText("包列表已刷新，尚未重新运行完整性检查。")


    def audit_pack_integrity(self):
        """检查服务器包清单和当前加载世界的包配置。"""
        if not self.server_root_path:
            QMessageBox.information(self, "完整性检查", "请先加载服务器根目录。")
            return

        issues = []
        pack_records = []
        id_occurrences = {}
        dependency_records = []
        scanned_count = 0
        pack_dirs = {
            "behavior": os.path.join(self.server_root_path, "behavior_packs"),
            "resource": os.path.join(self.server_root_path, "resource_packs"),
        }
        type_labels = {"behavior": "行为包", "resource": "资源包"}

        def add_issue(category, location, detail):
            issues.append(f"[{category}] {location}：{detail}")

        def parse_uuid(value):
            try:
                return str(uuid.UUID(str(value))).lower()
            except (ValueError, TypeError, AttributeError):
                return None

        def valid_version(value):
            return (isinstance(value, list) and len(value) == 3 and
                    all(type(part) is int and part >= 0 for part in value))

        for pack_type, pack_dir in pack_dirs.items():
            if not os.path.isdir(pack_dir):
                add_issue("目录缺失", type_labels[pack_type], f"未找到 {os.path.basename(pack_dir)} 文件夹")
                continue
            try:
                with os.scandir(pack_dir) as scan_entries:
                    entries = sorted(scan_entries, key=lambda entry: entry.name.lower())
                for entry in entries:
                    if not entry.is_dir(follow_symlinks=False):
                        continue
                    scanned_count += 1
                    manifest_path = os.path.join(entry.path, "manifest.json")
                    location = f"{type_labels[pack_type]}/{entry.name}"
                    if not os.path.isfile(manifest_path):
                        add_issue("缺少清单", location, "找不到 manifest.json")
                        continue
                    try:
                        with open(manifest_path, "r", encoding="utf-8-sig") as manifest_file:
                            manifest = json.load(manifest_file)
                    except Exception as error:
                        add_issue("清单无法读取", location, str(error))
                        continue

                    if not isinstance(manifest, dict):
                        add_issue("清单格式错误", location, "manifest.json 顶层必须是对象")
                        continue
                    header = manifest.get("header")
                    if not isinstance(header, dict):
                        add_issue("清单格式错误", location, "缺少有效的 header 对象")
                        continue
                    header_version = header.get("version")
                    if not valid_version(header_version):
                        add_issue("版本无效", location, "header.version 应为三个非负整数，例如 [1, 0, 0]")

                    pack_id = parse_uuid(header.get("uuid"))
                    if not pack_id:
                        add_issue("UUID 无效", location, "header.uuid 缺失或格式不正确")
                    else:
                        record = {
                            "id": pack_id, "type": pack_type, "location": location,
                            "version": header_version,
                        }
                        pack_records.append(record)
                        id_occurrences.setdefault(pack_id, []).append(record)

                    dependencies = manifest.get("dependencies", [])
                    if not isinstance(dependencies, list):
                        add_issue("依赖格式错误", location, "dependencies 必须是列表")
                    else:
                        for dependency in dependencies:
                            if not isinstance(dependency, dict) or "uuid" not in dependency:
                                continue
                            dependency_id = parse_uuid(dependency.get("uuid"))
                            if not dependency_id:
                                add_issue("依赖 UUID 无效", location, f"依赖项 UUID 格式不正确：{dependency.get('uuid')}")
                            else:
                                dependency_records.append((location, dependency_id))
            except OSError as error:
                add_issue("目录读取失败", pack_dir, str(error))

        for pack_id, records in id_occurrences.items():
            if len(records) > 1:
                locations = "、".join(record["location"] for record in records)
                add_issue("重复 UUID", pack_id, f"同时出现在：{locations}")

        installed_ids = set(id_occurrences)
        for source, dependency_id in dependency_records:
            if dependency_id not in installed_ids:
                add_issue("依赖包缺失", source, f"依赖的包 UUID {dependency_id} 未安装在服务器")

        if self.loaded_world_name:
            records_by_type = {
                pack_type: {record["id"]: record for record in pack_records if record["type"] == pack_type}
                for pack_type in pack_dirs
            }
            for pack_type in pack_dirs:
                config = getattr(self, f"world_{pack_type}_packs_data", [])
                if not isinstance(config, list):
                    add_issue("世界配置格式错误", f"{self.loaded_world_name}/{pack_type}", "包配置必须是 JSON 列表")
                    continue
                seen_world_ids = set()
                for index, item in enumerate(config, 1):
                    location = f"{self.loaded_world_name}/{type_labels[pack_type]} 第 {index} 项"
                    if not isinstance(item, dict):
                        add_issue("世界配置格式错误", location, "条目必须是对象")
                        continue
                    pack_id = parse_uuid(item.get("pack_id"))
                    if not pack_id:
                        add_issue("世界配置 UUID 无效", location, f"pack_id 格式不正确：{item.get('pack_id')}")
                        continue
                    if pack_id in seen_world_ids:
                        add_issue("世界配置重复", location, f"UUID {pack_id} 重复启用")
                    seen_world_ids.add(pack_id)

                    installed_pack = records_by_type[pack_type].get(pack_id)
                    if not installed_pack:
                        other_type = next((candidate for candidate in pack_dirs
                                           if candidate != pack_type and pack_id in records_by_type[candidate]), None)
                        if other_type:
                            add_issue("包类型不匹配", location, f"该 UUID 安装为{type_labels[other_type]}，当前配置要求{type_labels[pack_type]}")
                        else:
                            add_issue("世界引用缺失", location, f"服务器中未找到包 UUID {pack_id}")
                        continue

                    configured_version = item.get("version")
                    if not valid_version(configured_version):
                        add_issue("世界配置版本无效", location, "version 应为三个非负整数")
                    elif valid_version(installed_pack["version"]) and configured_version != installed_pack["version"]:
                        add_issue("版本不匹配", location,
                                  f"配置为 {'.'.join(map(str, configured_version))}，服务器包为 {'.'.join(map(str, installed_pack['version']))}")

        if issues:
            summary = f"检查完成：扫描 {scanned_count} 个包文件夹，发现 {len(issues)} 个问题。"
        else:
            summary = f"检查通过：扫描 {scanned_count} 个包文件夹，未发现清单或世界配置问题。"
        if self.loaded_world_name:
            summary += f" 已检查世界：{self.loaded_world_name}。"
        else:
            summary += " 加载一个世界后可同时检查该世界的包配置。"

        self.pack_audit_summary.setText(summary)
        self.update_status(summary, "warning" if issues else "success")

        dialog = QDialog(self)
        dialog.setWindowTitle("包完整性检查报告")
        dialog.resize(760, 540)
        dialog_layout = QVBoxLayout(dialog)
        summary_label = QLabel(summary)
        summary_label.setWordWrap(True)
        dialog_layout.addWidget(summary_label)
        report_text = QTextEdit()
        report_text.setReadOnly(True)
        clean_report = ("未发现问题。服务器包清单和已加载世界的包引用均正常。"
                        if self.loaded_world_name else "未发现服务器包清单问题。加载世界后可检查世界包配置。")
        report_text.setPlainText("\n".join(issues) if issues else clean_report)
        dialog_layout.addWidget(report_text, 1)
        action_layout = QHBoxLayout()
        export_btn = QPushButton("导出报告")
        export_btn.clicked.connect(lambda: self._export_audit_report(summary, issues))
        action_layout.addWidget(export_btn)
        action_layout.addStretch(1)
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(dialog.accept)
        action_layout.addWidget(close_btn)
        dialog_layout.addLayout(action_layout)
        dialog.exec()

    def _export_audit_report(self, summary, issues):
        """将最近一次完整性检查结果写入文本文件。"""
        default_name = f"bedrock_pack_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        file_path, _ = QFileDialog.getSaveFileName(self, "导出检查报告", default_name, "文本文件 (*.txt)")
        if not file_path:
            return
        try:
            with open(file_path, "w", encoding="utf-8") as report_file:
                report_file.write(summary + "\n\n")
                report_file.write("\n".join(issues) if issues else "未发现问题。")
            self.update_status(f"检查报告已导出：{os.path.basename(file_path)}", "success")
        except OSError as error:
            QMessageBox.critical(self, "导出失败", f"无法保存检查报告：{error}")


    def on_server_pack_select(self):
        bp_selected = len(self.server_bp_tree.selectedItems()) > 0
        rp_selected = len(self.server_rp_tree.selectedItems()) > 0
        has_selection = bp_selected or rp_selected
        
        self.quick_add_server_pack_btn.setEnabled(has_selection and bool(self.loaded_world_name))

    def on_server_pack_type_tab_changed(self, index):
        """切换包类型时清除隐藏列表的选择，避免快速添加错类型。"""
        if index == 0:
            self.server_rp_tree.clearSelection()
        else:
            self.server_bp_tree.clearSelection()
        self.on_server_pack_select()


    def quick_add_selected_server_pack_to_world(self):
        if not self.loaded_world_name:
            QMessageBox.warning(self, "警告", "请先加载一个世界.")
            return

        selected_item = None
        pack_type = None

        if self.server_bp_tree.selectedItems():
            selected_item = self.server_bp_tree.selectedItems()[0]
            pack_type = "behavior"
        elif self.server_rp_tree.selectedItems():
            selected_item = self.server_rp_tree.selectedItems()[0]
            pack_type = "resource"
        
        if not selected_item or not pack_type:
            QMessageBox.warning(self, "警告", "请在服务器包列表中选择一个包.")
            return

        # Column indices: 0:Folder, 1:ManifestName, 2:UUID, 3:Version, 4:ModDate
        pack_id = selected_item.text(2) # UUID
        version_str_display = selected_item.text(3) # Version string e.g., "1.0.0"
        
        if pack_id == "N/A" or version_str_display == "N/A":
            QMessageBox.warning(self, "警告", "选中的包缺少有效的 UUID 或版本信息.")
            return

        try:
            version_list = [int(v) for v in version_str_display.split('.')]
            if len(version_list) != 3: # Should be already handled by manifest reading, but good check
                raise ValueError("版本号必须是三段式,如 1.0.0")
        except ValueError as e:
            QMessageBox.warning(self, "警告", f"包版本格式无效: {version_str_display}. 错误: {e}")
            return

        data_list = self.world_behavior_packs_data if pack_type == "behavior" else self.world_resource_packs_data
        
        for entry in data_list:
            if entry.get("pack_id") == pack_id:
                reply = QMessageBox.question(self, "确认", f"ID为 '{pack_id}' 的包已存在于世界配置中.\n是否要用版本 {version_str_display} 更新它?",
                                             QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                if reply == QMessageBox.StandardButton.Yes:
                    entry["version"] = version_list
                    self.save_world_json_file(pack_type) 
                    self.refresh_world_packs_tree(pack_type)
                    self.update_status(f"{pack_type.capitalize()}包 '{pack_id}' 版本已更新.", "success")
                return 

        new_entry = {"pack_id": pack_id, "version": version_list}
        data_list.append(new_entry)
        self.save_world_json_file(pack_type) 
        self.refresh_world_packs_tree(pack_type)
        self.update_status(f"已添加 {pack_type} 包 '{pack_id}' 到世界.", "success")


    def import_pack_dialog(self):
        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            "选择要导入的包文件 (.mcpack, .mcaddon)",
            self.server_root_path, 
            "Minecraft 包文件 (*.mcpack *.mcaddon);;所有文件 (*.*)"
        )
        
        if file_paths:
            imported_count = 0
            failed_count = 0
            for file_path in file_paths:
                if self.import_pack(file_path):
                    imported_count +=1
                else:
                    failed_count +=1
            
            summary_message = f"导入完成: {imported_count} 个成功"
            if failed_count > 0:
                summary_message += f", {failed_count} 个失败."
            else:
                summary_message += "."
            self.update_status(summary_message, "info" if failed_count == 0 else "warning")
            self.refresh_server_packs_list() # This will update UUID map and refresh world trees if loaded


    def import_pack(self, file_path):
        if not os.path.exists(file_path):
            QMessageBox.critical(self, "错误", f"文件不存在: {file_path}")
            return False

        file_extension = os.path.splitext(file_path)[1].lower()
        is_mcaddon = file_extension == ".mcaddon"
        
        temp_dir_outer = tempfile.mkdtemp()
        successful_extraction_overall = False
        try:
            with zipfile.ZipFile(file_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir_outer)
            
            packs_to_process_paths = [] # Store paths to actual pack content directories
            temp_dirs_to_clean = [] # Store paths of temporary directories created for inner mcpacks

            if is_mcaddon:
                for item_name in os.listdir(temp_dir_outer):
                    item_path = os.path.join(temp_dir_outer, item_name)
                    if item_name.lower().endswith(".mcpack") and os.path.isfile(item_path):
                        temp_dir_inner_mcpack = tempfile.mkdtemp()
                        temp_dirs_to_clean.append(temp_dir_inner_mcpack)
                        with zipfile.ZipFile(item_path, 'r') as inner_zip_ref:
                            inner_zip_ref.extractall(temp_dir_inner_mcpack)
                        # The content of inner_mcpack might be directly the pack, or a folder containing the pack
                        # Check if manifest.json is in temp_dir_inner_mcpack directly
                        if os.path.exists(os.path.join(temp_dir_inner_mcpack, "manifest.json")):
                            packs_to_process_paths.append(temp_dir_inner_mcpack)
                        else: # manifest might be in a subfolder
                            for sub_item_name in os.listdir(temp_dir_inner_mcpack):
                                sub_item_path = os.path.join(temp_dir_inner_mcpack, sub_item_name)
                                if os.path.isdir(sub_item_path) and os.path.exists(os.path.join(sub_item_path, "manifest.json")):
                                    packs_to_process_paths.append(sub_item_path)
                                    break # Assuming one pack per mcpack file

                    elif os.path.isdir(item_path): 
                        if os.path.exists(os.path.join(item_path, "manifest.json")):
                             packs_to_process_paths.append(item_path) 
            else: # It's an mcpack
                # Check if manifest.json is in temp_dir_outer directly
                if os.path.exists(os.path.join(temp_dir_outer, "manifest.json")):
                     packs_to_process_paths.append(temp_dir_outer)
                else: # manifest might be in a subfolder
                    for sub_item_name in os.listdir(temp_dir_outer):
                        sub_item_path = os.path.join(temp_dir_outer, sub_item_name)
                        if os.path.isdir(sub_item_path) and os.path.exists(os.path.join(sub_item_path, "manifest.json")):
                            packs_to_process_paths.append(sub_item_path)
                            break # Assuming one pack per mcpack file


            if not packs_to_process_paths:
                QMessageBox.warning(self, "警告", f"文件 '{os.path.basename(file_path)}' 中未找到有效的包内容.")
                return False

            for extracted_pack_content_path in packs_to_process_paths:
                manifest_path = os.path.join(extracted_pack_content_path, "manifest.json")
                # Already checked existence, but double check doesn't hurt if logic changes
                if not os.path.exists(manifest_path):
                    self.update_status(f"跳过无效包 (无 manifest.json): {os.path.basename(extracted_pack_content_path)}", "warning")
                    continue

                with open(manifest_path, 'r', encoding='utf-8') as f:
                    manifest = json.load(f)
                
                module_type = "unknown"
                if "modules" in manifest and manifest["modules"]:
                    module_type_from_manifest = manifest["modules"][0].get("type", "unknown").lower()
                    if module_type_from_manifest == "data": 
                        module_type = "behavior"
                    elif module_type_from_manifest == "resources": 
                        module_type = "resource"
                    elif module_type_from_manifest == "script": # Script packs are often behavior packs
                        module_type = "behavior" 


                if module_type == "unknown":
                    pack_folder_basename = os.path.basename(extracted_pack_content_path).lower()
                    if "behavior" in pack_folder_basename or "bp" in pack_folder_basename:
                        module_type = "behavior"
                    elif "resource" in pack_folder_basename or "rp" in pack_folder_basename:
                        module_type = "resource"
                    else:
                        QMessageBox.warning(self, "导入错误", f"无法确定包类型 (行为包/资源包) 从 manifest.json: {os.path.basename(extracted_pack_content_path)}")
                        continue 

                # Use the name of the folder containing manifest.json as the pack_folder_name for destination
                pack_folder_name_for_dest = os.path.basename(extracted_pack_content_path)

                target_base_dir_server = os.path.join(self.server_root_path, f"{module_type}_packs")
                final_pack_dir_server = os.path.join(target_base_dir_server, pack_folder_name_for_dest)

                os.makedirs(target_base_dir_server, exist_ok=True)
                if os.path.exists(final_pack_dir_server):
                    shutil.rmtree(final_pack_dir_server)
                shutil.copytree(extracted_pack_content_path, final_pack_dir_server) # Copy the content path
                self.update_status(f"包 '{pack_folder_name_for_dest}' 已导入到服务器.", "info")
                successful_extraction_overall = True


                if self.import_target_world_radio.isChecked() and self.loaded_world_name and self.import_to_world_subdirs_check.isChecked():
                    target_base_dir_world = os.path.join(self.loaded_world_path, f"{module_type}_packs") # e.g. worlds/MyWorld/behavior_packs
                    final_pack_dir_world = os.path.join(target_base_dir_world, pack_folder_name_for_dest)
                    os.makedirs(target_base_dir_world, exist_ok=True)
                    if os.path.exists(final_pack_dir_world):
                        shutil.rmtree(final_pack_dir_world)
                    shutil.copytree(extracted_pack_content_path, final_pack_dir_world)
                    self.update_status(f"包 '{pack_folder_name_for_dest}' 也已复制到世界 '{self.loaded_world_name}'.", "info")
            
        except zipfile.BadZipFile:
            QMessageBox.critical(self, "错误", f"导入包失败: '{os.path.basename(file_path)}' 不是有效的ZIP/包文件.")
            return False
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导入包 '{os.path.basename(file_path)}' 失败: {str(e)}")
            return False
        finally:
            shutil.rmtree(temp_dir_outer, ignore_errors=True) 
            if 'temp_dirs_to_clean' in locals():
                for temp_dir in temp_dirs_to_clean:
                    shutil.rmtree(temp_dir, ignore_errors=True)
        
        return successful_extraction_overall


    def update_import_options_state(self):
        is_world_target = self.import_target_world_radio.isChecked()
        is_world_loaded = bool(self.loaded_world_name)
        
        self.import_to_world_subdirs_check.setEnabled(is_world_target and is_world_loaded)
        if not (is_world_target and is_world_loaded):
            self.import_to_world_subdirs_check.setChecked(False) 
        else:
            # Keep previous state if conditions are met, or default to True
            # self.import_to_world_subdirs_check.setChecked(True) # Re-evaluate if this should always be true
            pass


    def refresh_world_packs_tree(self, pack_type):
        tree = getattr(self, f"world_{pack_type}_tree")
        data = getattr(self, f"world_{pack_type}_packs_data")
        tree.clear()

        if not isinstance(data, list): 
            self.update_status(f"世界{pack_type}包数据格式错误 (不是列表),已清空.", "error")
            setattr(self, f"world_{pack_type}_packs_data", []) 
            data = []

        for entry in data:
            if not isinstance(entry, dict): continue 
            pack_id = entry.get("pack_id", "N/A")
            version_list = entry.get("version", [0,0,0])
            if not isinstance(version_list, list) or not all(isinstance(v, int) for v in version_list):
                version_list = [0,0,0] 
            version_str = '.'.join(map(str, version_list))
            
            # Get pack name from the map
            manifest_details = self.server_pack_uuid_to_manifest_details.get(pack_id)
            pack_display_name = "N/A"
            if manifest_details:
                pack_display_name = manifest_details["name"]
            elif pack_id != "N/A":
                 pack_display_name = f"未知 (ID: {pack_id[:8]}...)"


            # Columns: Manifest Name, Pack ID (UUID), Version
            item = QTreeWidgetItem([pack_display_name, pack_id, version_str])
            tree.addTopLevelItem(item)
        self.update_status(f"已刷新世界 {pack_type} 包列表", "info")
        self.on_world_pack_json_entry_select(pack_type)


    def on_world_pack_json_entry_select(self, pack_type):
        tree = getattr(self, f"world_{pack_type}_tree")
        id_entry = getattr(self, f"world_{pack_type}_id_entry")
        version_entry = getattr(self, f"world_{pack_type}_version_entry")
        remove_btn = getattr(self, f"world_{pack_type}_remove_btn")

        selected_items = tree.selectedItems()
        has_selection = len(selected_items) > 0
        
        remove_btn.setEnabled(has_selection and bool(self.loaded_world_name))

        if has_selection:
            item = selected_items[0]
            # Columns: 0:Manifest Name, 1:UUID, 2:Version
            id_entry.setText(item.text(1)) # UUID from column 1
            version_entry.setText(item.text(2).replace('.',',')) # Version from column 2
        


    def add_pack_entry_to_world_json(self, pack_type):
        if not self.loaded_world_name:
            QMessageBox.warning(self, "警告", "请先加载一个世界.")
            return

        id_entry = getattr(self, f"world_{pack_type}_id_entry")
        version_entry = getattr(self, f"world_{pack_type}_version_entry")
        data_list = getattr(self, f"world_{pack_type}_packs_data")

        pack_id = id_entry.text().strip()
        version_str_input = version_entry.text().strip() 

        if not pack_id:
            QMessageBox.warning(self, "警告", "请输入Pack ID (UUID).")
            return
        try:
            uuid.UUID(pack_id)
        except ValueError:
            QMessageBox.warning(self, "警告", "Pack ID (UUID) 格式无效.")
            return

        if not version_str_input:
            QMessageBox.warning(self, "警告", "请输入版本号.")
            return
        try:
            version_parts = [int(x.strip()) for x in version_str_input.split(',')]
            if len(version_parts) != 3:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "警告", "版本格式无效.请使用三个逗号分隔的数字 (例如: 1,0,0).")
            return

        updated = False
        for i, entry in enumerate(data_list):
            if entry.get("pack_id") == pack_id:
                data_list[i]["version"] = version_parts
                updated = True
                break
        
        if not updated:
            data_list.append({"pack_id": pack_id, "version": version_parts})

        self.save_world_json_file(pack_type) 
        self.refresh_world_packs_tree(pack_type)
        self.update_status(f"世界 {pack_type} 包列表已{'更新' if updated else '添加'}.", "success")


    def remove_pack_entry_from_world_json(self, pack_type):
        if not self.loaded_world_name:
            QMessageBox.warning(self, "警告", "请先加载一个世界.")
            return

        tree = getattr(self, f"world_{pack_type}_tree")
        data_list = getattr(self, f"world_{pack_type}_packs_data")
        
        selected_items = tree.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "警告", "请先选择要移除的包条目.")
            return
        
        pack_id_to_remove = selected_items[0].text(1) # UUID is in column 1

        reply = QMessageBox.question(self, "确认移除", f"确定要从世界配置中移除 {pack_type} 包 '{pack_id_to_remove}' 吗?",
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            original_len = len(data_list)
            setattr(self, f"world_{pack_type}_packs_data", [entry for entry in data_list if entry.get("pack_id") != pack_id_to_remove])
            
            if len(getattr(self, f"world_{pack_type}_packs_data")) < original_len :
                self.save_world_json_file(pack_type) 
                self.refresh_world_packs_tree(pack_type)
                self.update_status(f"已从世界配置中移除 {pack_type} 包 '{pack_id_to_remove}'.", "success")
                self.clear_world_pack_json_entry_fields(pack_type) 
            else:
                self.update_status(f"未找到要移除的 {pack_type} 包 '{pack_id_to_remove}'.", "warning")


    def clear_world_pack_json_entry_fields(self, pack_type):
        getattr(self, f"world_{pack_type}_id_entry").clear()
        getattr(self, f"world_{pack_type}_version_entry").clear()
        getattr(self, f"world_{pack_type}_tree").clearSelection()


    def save_world_json_file(self, pack_type):
        if not self.loaded_world_name:
            QMessageBox.warning(self, "警告", "没有加载世界,无法保存.")
            return

        data = getattr(self, f"world_{pack_type}_packs_data")
        json_path = getattr(self, f"world_{pack_type}_json_path")

        if not json_path: 
            QMessageBox.critical(self, "错误", f"未找到 {pack_type} JSON 路径.")
            return

        try:
            os.makedirs(os.path.dirname(json_path), exist_ok=True)
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False) 
            self.update_status(f"世界 {pack_type} 包JSON文件已保存.", "success")
            self.pack_audit_summary.setText("世界包配置已修改，请重新运行完整性检查。")
            file_status_label = getattr(self, f"world_{pack_type}_file_status")
            if file_status_label.text() != "JSON已加载":
                 file_status_label.setText("JSON已加载")

        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存世界 {pack_type} 包JSON失败: {str(e)}")


    def filter_server_packs(self):
        search_text = self.server_pack_search.text().lower()
        for tree in [self.server_bp_tree, self.server_rp_tree]:
            for i in range(tree.topLevelItemCount()):
                item = tree.topLevelItem(i)
                # Search in FolderName (0), ManifestName (1), UUID (2), Version (3)
                match = any(search_text in item.text(col).lower() for col in range(4))
                item.setHidden(not match)

    def sort_server_packs(self):
        sort_option = self.server_pack_sort.currentText()
        
        for tree in [self.server_bp_tree, self.server_rp_tree]:
            sort_column = 0 
            # Columns: 0:Folder, 1:ManifestName, 2:UUID, 3:Version, 4:ModDate
            if sort_option == "按名称 (Manifest)":
                sort_column = 1 
            elif sort_option == "按文件夹名":
                sort_column = 0
            elif sort_option == "按版本":
                sort_column = 3
                def version_key(item_text):
                    try:
                        return [int(p) for p in item_text.split('.')]
                    except:
                        return [0,0,0] 
                key_func = lambda item: version_key(item.text(sort_column))
            elif sort_option == "按修改时间 (manifest)":
                sort_column = 4 # UserRole data for manifest mod time is on col 4
                key_func = lambda item: item.data(sort_column, Qt.ItemDataRole.UserRole) or 0 
            else: # Default or fallback (should not happen with QComboBox)
                key_func = lambda item: item.text(sort_column).lower()

            if sort_option not in ["按版本", "按修改时间 (manifest)"]: 
                tree.sortItems(sort_column, Qt.SortOrder.AscendingOrder)
            else: 
                items = []
                for i in range(tree.topLevelItemCount()):
                    items.append(tree.takeTopLevelItem(0)) 
                
                items.sort(key=key_func)
                
                for item in items: 
                    tree.addTopLevelItem(item)
    
    def edit_world_settings(self):
        if not self.loaded_world_name:
            QMessageBox.warning(self, "警告", "请先加载一个世界.")
            return

        target_file_path = os.path.join(self.loaded_world_path, "levelname.txt")
        file_description = "levelname.txt"

        if not os.path.exists(target_file_path):
            QMessageBox.information(self, "信息", f"文件 '{file_description}' 在世界目录中未找到.")
            reply = QMessageBox.question(self, "创建文件?", 
                                       f"文件 '{file_description}' 未找到.\n是否要创建它 (如果适用)?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.No:
                return
            content = self.loaded_world_name 
        else:
            try:
                with open(target_file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            except Exception as e:
                QMessageBox.critical(self, "错误", f"读取 '{file_description}' 失败: {str(e)}")
                return

        dialog = QDialog(self)
        dialog.setWindowTitle(f"编辑世界文件: {file_description}")
        dialog.setMinimumSize(600, 400)
        layout = QVBoxLayout(dialog)
        editor = QTextEdit()
        editor.setPlainText(content)
        layout.addWidget(editor)
        buttons = QHBoxLayout()
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(lambda: self.save_generic_world_file(editor.toPlainText(), target_file_path, dialog, file_description))
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        buttons.addWidget(save_btn)
        buttons.addWidget(cancel_btn)
        layout.addLayout(buttons)
        dialog.exec()

    def save_generic_world_file(self, content, file_path, dialog, file_description="文件"):
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            QMessageBox.information(self, "成功", f"'{file_description}' 已保存.")
            dialog.accept()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存 '{file_description}' 失败: {str(e)}")


    def export_pack_config(self, pack_type):
        if not self.loaded_world_name:
            QMessageBox.warning(self, "警告", "请先加载一个世界.")
            return

        data = getattr(self, f"world_{pack_type}_packs_data")
        if not data: 
            QMessageBox.information(self, "信息", f"当前世界没有 {pack_type} 包配置可导出.")
            return

        default_filename = f"{self.loaded_world_name}_{pack_type}_packs_{datetime.now().strftime('%Y%m%d')}.json"
        file_path, _ = QFileDialog.getSaveFileName(self, f"导出 {pack_type} 包配置",
                                                 os.path.join(self.server_root_path or "", default_filename),
                                                 "JSON 文件 (*.json)")
        if not file_path:
            return

        export_data = {
            "manager_version": "9.0", 
            "export_time": datetime.now().isoformat(),
            "world_name": self.loaded_world_name,
            "pack_type": pack_type,
            "packs": data
        }
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            self.update_status(f"{pack_type.capitalize()} 包配置已导出到: {os.path.basename(file_path)}", "success")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出 {pack_type} 包配置失败: {str(e)}")


    def import_pack_config(self, pack_type):
        if not self.loaded_world_name:
            QMessageBox.warning(self, "警告", "请先加载一个世界.")
            return

        file_path, _ = QFileDialog.getOpenFileName(self, f"导入 {pack_type} 包配置",
                                                 self.server_root_path or "", 
                                                 "JSON 文件 (*.json)")
        if not file_path:
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                imported_data = json.load(f)

            if not isinstance(imported_data, dict) or "packs" not in imported_data or \
               not isinstance(imported_data["packs"], list):
                raise ValueError("无效的配置文件格式.缺少 'packs' 列表.")
            
            imported_pack_type = imported_data.get("pack_type")
            if imported_pack_type != pack_type:
                raise ValueError(f"配置文件类型不匹配.期望 '{pack_type}' 包配置, 得到 '{imported_pack_type}'.")

            num_packs = len(imported_data["packs"])
            reply = QMessageBox.question(self, "确认导入",
                                       f"确定要导入 {num_packs} 个 {pack_type} 包配置吗?\n这将覆盖当前加载世界的 {pack_type} 包配置.",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                       QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                setattr(self, f"world_{pack_type}_packs_data", imported_data["packs"])
                self.save_world_json_file(pack_type) 
                self.refresh_world_packs_tree(pack_type)
                self.update_status(f"{pack_type.capitalize()} 包配置已从 '{os.path.basename(file_path)}' 导入.", "success")

        except json.JSONDecodeError:
            QMessageBox.critical(self, "错误", "导入失败: 文件不是有效的JSON.")
        except ValueError as ve: 
             QMessageBox.critical(self, "错误", f"导入失败: {str(ve)}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导入 {pack_type} 包配置时发生未知错误: {str(e)}")

    def toggle_dark_mode(self):
        self.settings.setValue("darkMode", self.dark_mode_btn.isChecked())
        self.apply_theme()
        current_message = self.status_bar.currentMessage()
        if current_message:
            self.update_status(current_message, "info")
        

    def update_server_controls_state(self):
        server_running = self.server_process is not None and \
                         self.server_process.state() != QProcess.ProcessState.NotRunning
        
        root_loaded = bool(self.server_root_path)

        self.start_server_btn.setEnabled(root_loaded and not server_running)
        self.stop_server_btn.setEnabled(root_loaded and server_running)
        self.server_command_input.setEnabled(root_loaded and server_running)
        self.send_command_btn.setEnabled(root_loaded and server_running)
        self.edit_server_properties_btn.setEnabled(root_loaded)

        if not root_loaded: 
            self.start_server_btn.setEnabled(False)
            self.stop_server_btn.setEnabled(False)
            self.server_command_input.setEnabled(False)
            self.send_command_btn.setEnabled(False)
            self.edit_server_properties_btn.setEnabled(False)


    def start_server(self):
        if not self.server_root_path:
            QMessageBox.warning(self, "错误", "请先加载服务器根目录.")
            return

        server_exe_path = os.path.join(self.server_root_path, self.server_executable_name)
        if not os.path.exists(server_exe_path):
            QMessageBox.critical(self, "错误", f"服务器可执行文件未找到: {server_exe_path}\n请确保 '{self.server_executable_name}' 在服务器根目录中.")
            return
        
        if self.server_process and self.server_process.state() != QProcess.ProcessState.NotRunning:
            QMessageBox.information(self, "提示", "服务器已在运行中.")
            return

        self.server_process = QProcess(self)
        self.server_process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels) 
        self.server_process.readyReadStandardOutput.connect(self.handle_server_output)
        self.server_process.started.connect(self.handle_server_started)
        self.server_process.finished.connect(self.handle_server_finished) 
        self.server_process.errorOccurred.connect(self.handle_server_error)
        
        self.server_process.setWorkingDirectory(self.server_root_path)
        
        self.server_log_display.clear()
        self.server_log_display.append(f"正在启动服务器: {server_exe_path}...")
        
        if platform.system() == "Linux" and not os.access(server_exe_path, os.X_OK):
             self.server_log_display.append(f"警告: {self.server_executable_name} 可能没有执行权限.请尝试 'chmod +x {self.server_executable_name}'.")

        self.server_process.start(server_exe_path, [])

    def stop_server(self):
        if self.server_process and self.server_process.state() != QProcess.ProcessState.NotRunning:
            self.server_log_display.append("正在发送 'stop' 命令到服务器...")
            self.server_process.write("stop\n".encode('utf-8')) 
            self.server_process.waitForBytesWritten(1000)

            if not self.server_process.waitForFinished(5000): 
                self.server_log_display.append("服务器未能优雅停止,正在强制终止...")
                self.server_process.terminate() 
                if not self.server_process.waitForFinished(2000): 
                    self.server_log_display.append("服务器未能终止,正在强制杀死进程...")
                    self.server_process.kill() 
        else:
            self.server_log_display.append("服务器未运行或已停止.")
        self.update_server_controls_state()

    def send_server_command(self):
        if self.server_process and self.server_process.state() != QProcess.ProcessState.NotRunning:
            command = self.server_command_input.text().strip()
            if command:
                self.server_log_display.append(f"> {command}") 
                self.server_process.write((command + "\n").encode('utf-8'))
                self.server_process.waitForBytesWritten(500)
                self.server_command_input.clear()
        else:
            QMessageBox.warning(self, "错误", "服务器未运行.")

    def handle_server_output(self):
        if not self.server_process: return
        data = self.server_process.readAllStandardOutput().data().decode('utf-8', errors='replace')
        
        self.server_log_display.moveCursor(QTextCursor.MoveOperation.End)
        self.server_log_display.insertPlainText(data)

    def handle_server_started(self):
        self.server_log_display.append("服务器已启动.\n")
        self.update_status("服务器运行中", "success")
        self.update_server_controls_state()
        # 等待 3 秒后执行启动命令（等服务器完全就绪）
        QTimer.singleShot(3000, self._run_startup_commands)

    def handle_server_finished(self, exit_code, exit_status):
        status_msg = "已停止" if exit_status == QProcess.ExitStatus.NormalExit else "意外终止"
        self.server_log_display.append(f"\n服务器进程 {status_msg} (退出码: {exit_code}).")
        self.update_status(f"服务器 {status_msg}", "info")
        self.server_process = None 
        self.update_server_controls_state()

    def handle_server_error(self, error):
        error_map = {
            QProcess.ProcessError.FailedToStart: "启动失败", QProcess.ProcessError.Crashed: "崩溃",
            QProcess.ProcessError.Timedout: "超时", QProcess.ProcessError.ReadError: "读取错误",
            QProcess.ProcessError.WriteError: "写入错误", QProcess.ProcessError.UnknownError: "未知错误"
        }
        error_string = error_map.get(error, "未知错误")
        self.server_log_display.append(f"服务器进程错误: {error_string}")
        self.update_status(f"服务器错误: {error_string}", "error")
        self.server_process = None 
        self.update_server_controls_state()
        
    def open_nbt_editor(self):
        selected_items = self.worlds_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "警告", "請先選擇一個世界.")
            return

        world_name = selected_items[0].text(0)
        world_path = os.path.join(self.server_root_path, "worlds", world_name)
        level_dat_path = os.path.join(world_path, "level.dat")

        if not os.path.exists(level_dat_path):
            QMessageBox.warning(self, "警告", f"level.dat 文件不存在於:\n{level_dat_path}")
            return

        dialog = NbtEditorDialog(self, level_dat_path, world_path)
        dialog.exec()

    def edit_server_properties(self):
        """server.properties 列表式编辑器（显示功能说明，自动过滤注释）"""
        if not self.server_root_path:
            QMessageBox.warning(self, "警告", "请先加载服务器根目录.")
            return

        properties_path = os.path.join(self.server_root_path, "server.properties")

        entries = []
        header_comments = []

        if os.path.exists(properties_path):
            try:
                with open(properties_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        stripped = line.strip()
                        if stripped.startswith('#') or not stripped:
                            if not entries and stripped.startswith('#'):
                                header_comments.append(line)
                            continue
                        if '=' in stripped:
                            key, val = stripped.split('=', 1)
                            key = key.strip()
                            val = val.strip()
                            desc = SERVER_PROPERTIES_DESC.get(key, {}).get('desc', '')
                            entries.append({"key": key, "value": val, "desc": desc})
            except Exception as e:
                QMessageBox.critical(self, "错误", "读取 server.properties 失败: " + str(e))
                return
        else:
            QMessageBox.information(self, "提示", "server.properties 文件未找到于: " + properties_path + "\n如果保存,将会创建一个新文件.")
            for key, info in SERVER_PROPERTIES_DESC.items():
                entries.append({"key": key, "value": info.get('default', ''), "desc": info.get('desc', '')})

        if not entries:
            QMessageBox.information(self, "提示", "文件中没有找到有效的参数.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("编辑 server.properties")
        dialog.setMinimumSize(950, 550)
        layout = QVBoxLayout(dialog)

        hint = QLabel("共 " + str(len(entries)) + " 个参数  |  注释行已自动过滤，保存时会恢复")
        hint.setStyleSheet("color: #888; font-size: 12px;")
        layout.addWidget(hint)

        table = QTableWidget()
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(["参数名 (Key)", "值 (Value)", "功能说明"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        table.setColumnWidth(0, 200)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        table.verticalHeader().setVisible(False)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setAlternatingRowColors(True)

        table.setRowCount(len(entries))
        for row, entry in enumerate(entries):
            key_item = QTableWidgetItem(entry["key"])
            key_item.setFlags(key_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            table.setItem(row, 0, key_item)

            val_item = QTableWidgetItem(entry["value"])
            table.setItem(row, 1, val_item)

            desc_text = entry["desc"] if entry["desc"] else "（无说明）"
            desc_item = QTableWidgetItem(desc_text)
            desc_item.setFlags(desc_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            desc_item.setForeground(QColor("#888"))
            table.setItem(row, 2, desc_item)

        layout.addWidget(table)

        btn_bar = QHBoxLayout()
        add_btn = QPushButton("➕ 添加参数")
        add_btn.clicked.connect(lambda: self._props_add_row(table))
        btn_bar.addWidget(add_btn)

        remove_btn = QPushButton("🗑️ 删除选中")
        remove_btn.clicked.connect(lambda: self._props_remove_row(table))
        btn_bar.addWidget(remove_btn)

        btn_bar.addStretch()

        reset_btn = QPushButton("🔄 重置为默认值")
        reset_btn.clicked.connect(lambda: self._props_reset_default(table, SERVER_PROPERTIES_DESC))
        btn_bar.addWidget(reset_btn)

        save_btn = QPushButton("💾 保存")
        save_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
        save_btn.clicked.connect(lambda: self._props_save(table, properties_path, header_comments, dialog))

        cancel_btn = QPushButton("取消")
        cancel_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogCancelButton))
        cancel_btn.clicked.connect(dialog.reject)

        btn_bar.addWidget(save_btn)
        btn_bar.addWidget(cancel_btn)
        layout.addLayout(btn_bar)

        dialog.exec()

    def _props_add_row(self, table):
        """添加一行新参数"""
        row = table.rowCount()
        table.insertRow(row)
        key_item = QTableWidgetItem("new-param")
        table.setItem(row, 0, key_item)
        table.setItem(row, 1, QTableWidgetItem(""))
        desc_item = QTableWidgetItem("（自定义参数）")
        desc_item.setFlags(desc_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        desc_item.setForeground(QColor("#888"))
        table.setItem(row, 2, desc_item)
        table.editItem(table.item(row, 1))

    def _props_remove_row(self, table):
        """删除选中的行"""
        selected = table.selectedItems()
        if not selected:
            QMessageBox.warning(table, "警告", "请先选中要删除的行")
            return
        rows = set()
        for item in selected:
            rows.add(item.row())
        for row in sorted(rows, reverse=True):
            table.removeRow(row)

    def _props_reset_default(self, table, desc_dict):
        """将选中的参数重置为默认值"""
        selected = table.selectedItems()
        if not selected:
            QMessageBox.warning(table, "警告", "请先选中要重置的参数行")
            return
        rows = set()
        for item in selected:
            rows.add(item.row())
        for row in rows:
            key_item = table.item(row, 0)
            if key_item:
                key = key_item.text().strip()
                if key in desc_dict:
                    default_val = desc_dict[key].get('default', '')
                    table.item(row, 1).setText(default_val)
        self.update_status("已重置选中参数为默认值", "info")

    def _props_save(self, table, properties_path, header_comments, dialog):
        """从表格数据写回 server.properties"""
        try:
            lines = []
            lines.extend(header_comments)

            for row in range(table.rowCount()):
                key_item = table.item(row, 0)
                val_item = table.item(row, 1)
                key = key_item.text().strip() if key_item else ""
                val = val_item.text().strip() if val_item else ""
                if not key:
                    continue
                lines.append(key + "=" + val + "\n")

            with open(properties_path, 'w', encoding='utf-8') as f:
                f.writelines(lines)

            self.update_status("server.properties 已保存.", "success")
            QMessageBox.information(self, "成功", "server.properties 已保存.\n某些更改可能需要重启服务器才能生效.")
            dialog.accept()
        except Exception as e:
            QMessageBox.critical(self, "错误", "保存 server.properties 失败: " + str(e))
    def open_server_folder(self, folder_name):
        if not self.server_root_path:
            QMessageBox.warning(self, "警告", "请先加载服务器根目录.")
            return
        
        path_to_open = os.path.join(self.server_root_path, folder_name)
        
        if not os.path.exists(path_to_open):
            if folder_name in ["behavior_packs", "resource_packs", "worlds", "world_backups"]:
                 reply = QMessageBox.question(self, "文件夹不存在",
                                           f"文件夹 '{folder_name}' 不存在.\n是否要创建它?",
                                           QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                 if reply == QMessageBox.StandardButton.Yes:
                     try:
                         os.makedirs(path_to_open, exist_ok=True)
                         self.update_status(f"文件夹 '{folder_name}' 已创建.", "info")
                     except Exception as e:
                         QMessageBox.critical(self, "错误", f"创建文件夹 '{folder_name}' 失败: {e}")
                         return 
                 else:
                    return 
            else: 
                QMessageBox.information(self, "提示", f"文件夹 '{folder_name}' 不存在于: {path_to_open}")
                return

        if QDesktopServices.openUrl(QUrl.fromLocalFile(path_to_open)):
            self.update_status(f"已打开文件夹: {folder_name}", "info")
        else:
            QMessageBox.warning(self, "错误", f"无法打开文件夹: {path_to_open}")

    def closeEvent(self, event):
        # 保存窗口状态
        if self.server_root_path:
            self.settings.setValue("lastServerPath", self.server_root_path)
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("windowState", self.saveState())
        self.settings.setValue("workspaceTab", self.workspace_tabs.currentIndex())
        
        if self.server_process and self.server_process.state() != QProcess.ProcessState.NotRunning:
            reply = QMessageBox.question(self, "服务器运行中",
                                       "服务器仍在运行中.是否要停止服务器并退出?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel,
                                       QMessageBox.StandardButton.Cancel)
            if reply == QMessageBox.StandardButton.Yes:
                self.stop_server()
                event.accept()
            elif reply == QMessageBox.StandardButton.No: 
                event.accept()
            else: 
                event.ignore()
        else:
            event.accept()


class NbtEditorDialog(QDialog):
    """NBT 编辑对话框 — 点击参数显示完整信息"""
    def __init__(self, parent, file_path, world_path):
        super().__init__(parent)
        self.file_path = file_path
        self.world_path = world_path
        self.nbt_file = None
        self.is_modified = False

        self.setWindowTitle("NBT 编辑器 - " + os.path.basename(file_path))
        self.setMinimumSize(1200, 750)

        self.nbt_translations = self._load_nbt_translations()

        layout = QVBoxLayout(self)

        # === 顶部：文件信息栏 ===
        info_bar = QHBoxLayout()
        self.file_info_label = QLabel("载入中...")
        self.file_info_label.setStyleSheet("font-size: 12px; color: #aaa;")
        info_bar.addWidget(self.file_info_label)
        info_bar.addStretch()

        self.save_btn = QPushButton("💾 保存")
        self.save_btn.setStyleSheet("background: #2d7d46; color: white; padding: 4px 12px; font-weight: bold;")
        self.save_btn.clicked.connect(self.save_file)
        self.save_btn.setEnabled(False)
        info_bar.addWidget(self.save_btn)

        self.reload_btn = QPushButton("🔄 重载")
        self.reload_btn.clicked.connect(self.reload_file)
        info_bar.addWidget(self.reload_btn)

        layout.addLayout(info_bar)

        # === 主分割器 ===
        main_splitter = QSplitter(Qt.Orientation.Horizontal)

        # ========== 左侧：搜索 + 树 + 操作 ==========
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 5, 0)

        # 搜索
        search_row = QHBoxLayout()
        search_row.addWidget(QLabel("🔍"))
        self.search_entry = QLineEdit()
        self.search_entry.setPlaceholderText("输入参数名搜索...")
        self.search_entry.textChanged.connect(self._filter_tree)
        search_row.addWidget(self.search_entry)
        left_layout.addLayout(search_row)

        # NBT 树（5列：键 / 类型 / 值 / 说明 / 路径）
        self.nbt_tree = QTreeWidget()
        self.nbt_tree.setHeaderLabels(["键", "类型", "值", "说明"])
        self.nbt_tree.setColumnWidth(0, 160)
        self.nbt_tree.setColumnWidth(1, 60)
        self.nbt_tree.setColumnWidth(2, 100)
        self.nbt_tree.setColumnWidth(3, 250)
        self.nbt_tree.setAlternatingRowColors(True)
        self.nbt_tree.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.nbt_tree.itemClicked.connect(self._on_tree_clicked)
        self.nbt_tree.itemDoubleClicked.connect(self._on_tree_dblclicked)
        self.nbt_tree.setStyleSheet("QTreeWidget::item { padding: 2px; }")
        left_layout.addWidget(self.nbt_tree)

        # 操作面板
        ops_box = QGroupBox("编辑操作")
        ops_vbox = QVBoxLayout(ops_box)

        r1 = QHBoxLayout()
        r1.addWidget(QLabel("路径:"))
        self.path_entry = QLineEdit()
        self.path_entry.setPlaceholderText("点击树节点自动填充")
        r1.addWidget(self.path_entry)
        ops_vbox.addLayout(r1)

        r2 = QHBoxLayout()
        r2.addWidget(QLabel("值:"))
        self.value_entry = QLineEdit()
        self.value_entry.setPlaceholderText("输入新值")
        r2.addWidget(self.value_entry)
        r3 = QHBoxLayout()
        r3.addWidget(QLabel("类型:"))
        self.type_combo = QComboBox()
        self.type_combo.addItems(["auto", "byte", "short", "int", "long", "float", "double", "string"])
        r3.addWidget(self.type_combo)
        r3.addStretch()
        ops_vbox.addLayout(r2)
        ops_vbox.addLayout(r3)

        btns = QHBoxLayout()
        for text, slot, color in [
            ("📖 读取", self.get_value, ""),
            ("✏️ 设定", self.set_value, "#2d7d46"),
            ("➕ 新增", self.add_value, ""),
            ("🗑️ 删除", self.remove_value, "#c0392b"),
        ]:
            btn = QPushButton(text)
            btn.clicked.connect(slot)
            if color:
                btn.setStyleSheet("background: " + color + "; color: white;")
            btns.addWidget(btn)
        ops_vbox.addLayout(btns)
        left_layout.addWidget(ops_box)

        main_splitter.addWidget(left_panel)

        # ========== 右侧：详细信息面板 ==========
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(5, 0, 0, 0)

        # 参数名标题
        self.detail_title = QLabel("点击左侧参数查看详细信息")
        self.detail_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #5dade2; padding: 4px;")
        right_layout.addWidget(self.detail_title)

        # 信息卡片：路径、类型、值、含义
        info_frame = QFrame()
        info_frame.setFrameShape(QFrame.Shape.StyledPanel)
        info_frame.setStyleSheet("QFrame { background: #2c2c2c; border-radius: 4px; padding: 8px; } QLabel { padding: 2px 0; }")
        info_grid = QVBoxLayout(info_frame)

        self.detail_path = QLabel("")
        self.detail_path.setStyleSheet("color: #5dade2; font-family: Consolas;")
        info_grid.addWidget(self.detail_path)

        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.HLine)
        sep1.setStyleSheet("color: #444;")
        info_grid.addWidget(sep1)

        # Type + Value row
        tv_row = QHBoxLayout()
        self.detail_type = QLabel("")
        self.detail_type.setStyleSheet("color: #f39c12; font-weight: bold;")
        tv_row.addWidget(self.detail_type)
        tv_row.addStretch()
        self.detail_raw_value = QLabel("")
        self.detail_raw_value.setStyleSheet("color: #2ecc71; font-family: Consolas; font-weight: bold;")
        tv_row.addWidget(self.detail_raw_value)
        info_grid.addLayout(tv_row)

        # 含义
        self.detail_meaning = QLabel("")
        self.detail_meaning.setStyleSheet("color: #e74c3c; font-weight: bold; font-size: 13px;")
        info_grid.addWidget(self.detail_meaning)

        # 父路径
        self.detail_parent = QLabel("")
        self.detail_parent.setStyleSheet("color: #888; font-size: 11px;")
        info_grid.addWidget(self.detail_parent)

        right_layout.addWidget(info_frame)

        # 详细说明
        right_layout.addWidget(QLabel("完整说明:"))
        self.detail_desc = QTextEdit()
        self.detail_desc.setReadOnly(True)
        self.detail_desc.setMaximumHeight(100)
        self.detail_desc.setStyleSheet("background: #2c2c2c; border: 1px solid #444; border-radius: 4px; padding: 6px; color: #ddd; font-size: 12px;")
        right_layout.addWidget(self.detail_desc)

        # 值映射
        right_layout.addWidget(QLabel("值映射 (双击自动填入):"))
        self.value_map_tree = QTreeWidget()
        self.value_map_tree.setHeaderLabels(["值", "含义"])
        self.value_map_tree.setColumnWidth(0, 80)
        self.value_map_tree.setColumnWidth(1, 300)
        self.value_map_tree.setMaximumHeight(180)
        self.value_map_tree.setAlternatingRowColors(True)
        self.value_map_tree.itemDoubleClicked.connect(self._on_vm_click)
        right_layout.addWidget(self.value_map_tree)

        # 修改历史提示
        right_layout.addStretch()

        main_splitter.addWidget(right_panel)
        main_splitter.setSizes([550, 450])
        layout.addWidget(main_splitter)

        # 底部状态栏
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("padding: 2px; color: #888;")
        layout.addWidget(self.status_label)

        # 加载
        self.load_nbt_file()

    # ─── 文件加载 ─────────────────────────────────
    def load_nbt_file(self):
        try:
            fmt = detect_file_format(self.file_path)
            self.nbt_file = read_nbt_file(self.file_path)
            if not self.nbt_file or not self.nbt_file.root:
                raise ValueError("NBT文件解析结果为空")

            size = os.path.getsize(self.file_path)
            info = (
                "文件: " + os.path.basename(self.file_path)
                + "  |  大小: " + "{:,}".format(size) + " bytes"
                + "  |  压缩: " + fmt["compression"]
                + "  |  字节序: " + ("小端(Little)" if fmt.get("little_endian") else "大端(Big)")
            )
            if fmt.get("bedrock_header"):
                info += "  |  [Bedrock头]"
            self.file_info_label.setText(info)
            self.update_tree()
            self.save_btn.setEnabled(True)
            self.set_status("文件载入成功", "success")
        except Exception as e:
            self.file_info_label.setText("载入失败: " + str(e))
            self.set_status("错误: " + str(e), "error")
            QMessageBox.critical(self, "错误", "无法载入 NBT 文件:\n" + str(e))

    # ─── 树构建 ─────────────────────────────────
    def update_tree(self):
        self.nbt_tree.clear()
        if self.nbt_file and self.nbt_file.root:
            self._build_tree("", self.nbt_file.root, None)

    def _build_tree(self, path, tag, parent_item):
        if isinstance(tag, NbtCompound):
            for key, value in tag.items():
                cur = key if not path else path + "." + key
                desc = ""
                tp = ""
                if key in self.nbt_translations:
                    t = self.nbt_translations[key]
                    desc = t.get("short_desc", "")
                    tp = t.get("type", "")
                type_label = tp if tp else type(value).__name__
                item = QTreeWidgetItem([key, type_label, "", desc])
                item.setData(0, Qt.ItemDataRole.UserRole, cur)

                if isinstance(value, (NbtCompound, NbtList)):
                    cnt = len(value)
                    item.setText(2, "[" + str(cnt) + " 子项]")
                    self._build_tree(cur, value, item)
                else:
                    item.setText(2, str(value))

                if parent_item:
                    parent_item.addChild(item)
                else:
                    self.nbt_tree.addTopLevelItem(item)

        elif isinstance(tag, NbtList):
            for i, val in enumerate(tag._value):
                cur = path + "[" + str(i) + "]"
                item = QTreeWidgetItem(["[" + str(i) + "]", type(val).__name__, "", ""])
                item.setData(0, Qt.ItemDataRole.UserRole, cur)
                if isinstance(val, (NbtCompound, NbtList)):
                    item.setText(2, "[" + str(len(val)) + " 子项]")
                    self._build_tree(cur, val, item)
                else:
                    item.setText(2, str(val))
                if parent_item:
                    parent_item.addChild(item)
                else:
                    self.nbt_tree.addTopLevelItem(item)

    def _filter_tree(self, text):
        t = text.strip().lower()
        if not t:
            self.update_tree()
            return
        def _apply(item):
            key = (item.text(0) or "").lower()
            desc = (item.text(3) or "").lower()
            match = t in key or t in desc
            cm = False
            for i in range(item.childCount()):
                if _apply(item.child(i)):
                    cm = True
            vis = match or cm
            item.setHidden(not vis)
            return vis
        for i in range(self.nbt_tree.topLevelItemCount()):
            _apply(self.nbt_tree.topLevelItem(i))

    # ─── 点击/双击 ───────────────────────────────
    def _on_tree_clicked(self, item, column):
        path = item.data(0, Qt.ItemDataRole.UserRole)
        if path:
            self.path_entry.setText(path)
            self._show_detail(path)

    def _on_tree_dblclicked(self, item, column):
        path = item.data(0, Qt.ItemDataRole.UserRole)
        if path:
            self.path_entry.setText(path)
            self._show_detail(path)
            if self.value_entry.text():
                self.value_entry.selectAll()
                self.value_entry.setFocus()

    def _show_detail(self, path):
        """显示参数完整信息"""
        try:
            tag = get_node(self.nbt_file.root, NbtPath(path))
            try:
                raw_val = tag.value if hasattr(tag, "value") else int(tag)
            except Exception:
                raw_val = str(tag)

            key = path.split(".")[-1] if "." in path else path
            info = self.nbt_translations.get(key, {})
            desc = info.get("description", "")
            short = info.get("short_desc", "")
            vm = info.get("values", {})
            nbt_type = info.get("type", "")

            # 含义
            meaning = ""
            if isinstance(raw_val, int) and raw_val in vm:
                meaning = vm[raw_val]
            elif isinstance(raw_val, int):
                meaning = vm.get(raw_val, "")

            # 父路径
            parent_path = path.rsplit(".", 1)[0] if "." in path else "(root)"

            # 更新UI
            self.detail_title.setText("📌 " + key)
            self.detail_path.setText("完整路径: " + path)
            self.detail_type.setText("NBT类型: " + type(tag).__name__ + (" (" + nbt_type + ")" if nbt_type else ""))
            self.detail_raw_value.setText("当前值: " + str(raw_val))

            if meaning:
                self.detail_meaning.setText("含义: " + meaning + "  ←  " + str(raw_val))
                self.detail_meaning.setStyleSheet("color: #f39c12; font-weight: bold; font-size: 13px;")
            else:
                self.detail_meaning.setText("含义: 无值映射")
                self.detail_meaning.setStyleSheet("color: #888; font-size: 12px;")

            self.detail_parent.setText("父路径: " + parent_path)

            # 完整说明
            self.detail_desc.setPlainText(desc if desc else "（无说明）")

            # 值映射
            self.value_map_tree.clear()
            if vm:
                for v, m in sorted(vm.items()):
                    self.value_map_tree.addTopLevelItem(QTreeWidgetItem([str(v), m]))
                self.value_map_tree.setVisible(True)
            else:
                self.value_map_tree.setVisible(False)

            # 自动填充值输入框 + 类型选择
            if isinstance(tag, NbtByte):
                self.value_entry.setText(str(raw_val))
                self.type_combo.setCurrentText("byte")
            elif isinstance(tag, NbtShort):
                self.value_entry.setText(str(raw_val))
                self.type_combo.setCurrentText("short")
            elif isinstance(tag, NbtInt):
                self.value_entry.setText(str(raw_val))
                self.type_combo.setCurrentText("int")
            elif isinstance(tag, NbtLong):
                self.value_entry.setText(str(raw_val))
                self.type_combo.setCurrentText("long")
            elif isinstance(tag, NbtFloat):
                self.value_entry.setText(str(raw_val))
                self.type_combo.setCurrentText("float")
            elif isinstance(tag, NbtDouble):
                self.value_entry.setText(str(raw_val))
                self.type_combo.setCurrentText("double")
            elif isinstance(tag, NbtString):
                self.value_entry.setText(str(raw_val))
                self.type_combo.setCurrentText("string")

        except ValueError as e:
            self.detail_title.setText("⚠️ 路径不存在")
            self.detail_path.setText("路径: " + path)
            self.detail_type.setText("")
            self.detail_raw_value.setText("")
            self.detail_meaning.setText("错误: " + str(e))
            self.detail_meaning.setStyleSheet("color: #e74c3c;")
            self.detail_parent.setText("")
            self.detail_desc.setPlainText("")
            self.value_map_tree.clear()

    def _on_vm_click(self, item, column):
        """双击值映射自动填入"""
        if item:
            self.value_entry.setText(item.text(0))

    # ─── 翻译加载 ───────────────────────────────
    def _load_nbt_translations(self):
        translations = {}
        dict_path = os.path.join(os.path.dirname(__file__), "nbt_dict.py")
        # Also try the Chinese-named file
        if not os.path.exists(dict_path):
            dict_path = os.path.join(os.path.dirname(__file__), "nbt字典.py")
        if not os.path.exists(dict_path):
            return translations
        try:
            with open(dict_path, "r", encoding="utf-8") as f:
                raw = f.read()
            import json as _json
            dict_list = _json.loads(raw)
            for item in dict_list:
                name = item.get("参数", "")
                if not name:
                    continue
                desc = item.get("翻译", "")
                tp = item.get("类型", "")
                vmap = item.get("值映射", {})

                short = desc.split("。")[0] if "。" in desc else desc
                if len(short) > 80:
                    short = short[:77] + "..."

                translations[name] = {
                    "description": desc,
                    "short_desc": short,
                    "values": vmap,
                    "type": tp,
                }
        except Exception as e:
            print("加载 NBT 字典失败:", e)
        return translations

    # ─── 操作 ───────────────────────────────────
    def get_value(self):
        p = self.path_entry.text().strip()
        if not p:
            QMessageBox.warning(self, "警告", "请输入路径")
            return
        try:
            tag = get_node(self.nbt_file.root, NbtPath(p))
            self.value_entry.setText(str(tag))
            self._show_detail(p)
            self.set_status("读取成功: " + p, "success")
        except ValueError as e:
            QMessageBox.warning(self, "错误", "路径不存在:\n" + str(e))

    def set_value(self):
        p = self.path_entry.text().strip()
        v = self.value_entry.text().strip()
        nt = self.type_combo.currentText()
        if not p or not v:
            QMessageBox.warning(self, "警告", "路径和值都不能为空")
            return
        try:
            nbt_v = convert_value_with_type(v, nt)
            apply_edit_tag(self.nbt_file.root, NbtSetEdit(NbtPath(p), nbt_v))
            self.is_modified = True
            self.update_tree()
            self._show_detail(p)
            self.set_status("设定成功: " + p + " = " + v, "success")
        except Exception as e:
            QMessageBox.critical(self, "错误", "设定失败:\n" + str(e))

    def add_value(self):
        p = self.path_entry.text().strip()
        v = self.value_entry.text().strip()
        nt = self.type_combo.currentText()
        if not p or not v:
            QMessageBox.warning(self, "警告", "路径和值都不能为空")
            return
        try:
            nbt_v = convert_value_with_type(v, nt)
            apply_edit_tag(self.nbt_file.root, NbtAddEdit(NbtPath(p), nbt_v))
            self.is_modified = True
            self.update_tree()
            self.set_status("新增成功: " + p, "success")
        except Exception as e:
            QMessageBox.critical(self, "错误", "新增失败:\n" + str(e))

    def remove_value(self):
        p = self.path_entry.text().strip()
        if not p:
            QMessageBox.warning(self, "警告", "请输入路径")
            return
        r = QMessageBox.question(self, "确认", "确定删除?\n" + p,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if r == QMessageBox.StandardButton.No:
            return
        try:
            apply_edit_tag(self.nbt_file.root, NbtRemoveEdit(NbtPath(p)))
            self.is_modified = True
            self.path_entry.clear()
            self.value_entry.clear()
            self.update_tree()
            self.set_status("删除成功: " + p, "success")
        except Exception as e:
            QMessageBox.critical(self, "错误", "删除失败:\n" + str(e))

    def save_file(self):
        if not self.nbt_file:
            return
        bk = self.file_path + ".bak"
        made = False
        try:
            if os.path.exists(self.file_path):
                shutil.copy2(self.file_path, bk)
                made = True
            
            # 1. 写入 level.dat
            write_nbt_file(self.file_path, self.nbt_file)
            
            # 2. 【新增逻辑】同步写入 level.dat_old 以绕过 BDS 启动时的旧文件回滚机制
            old_file_path = self.file_path + "_old"  # 即 level.dat_old
            try:
                write_nbt_file(old_file_path, self.nbt_file)
            except Exception as e_old:
                print("同步写入 level.dat_old 失败，但主文件已写入:", e_old)

            self.is_modified = False
            self.set_status("已保存: " + self.file_path, "success")
            QMessageBox.information(self, "成功", "文件保存成功！已自动同步更新 level.dat_old 备份。")

        except Exception as e:
            msg = ""
            if made and os.path.exists(bk):
                try:
                    shutil.copy2(bk, self.file_path)
                    msg = "\n已自动从备份恢复。"
                except:
                    msg = "\n备份位于: " + bk
            QMessageBox.critical(self, "错误", "保存失败: " + str(e) + msg)

    def reload_file(self):
        if self.is_modified:
            r = QMessageBox.question(self, "确认", "有未保存的更改，确定重载？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if r == QMessageBox.StandardButton.No:
                return
        self.load_nbt_file()
        self.is_modified = False

    def set_status(self, msg, level="info"):
        colors = {"info": "#888", "success": "#2d7d46", "warning": "#e67e22", "error": "#e74c3c"}
        self.status_label.setText(msg)
        self.status_label.setStyleSheet("padding: 2px; color: " + colors.get(level, "#888") + ";")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PackManagerApp()
    window.show()
    sys.exit(app.exec())
