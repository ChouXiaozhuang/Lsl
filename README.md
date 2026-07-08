# 🛰️ NOVA Control Deck

科幻风格的 Streamlit 星舰控制台演示应用，使用 [uv](https://github.com/astral-sh/uv) 管理依赖。

界面采用霓虹渐变、发光面板与等宽科幻字体（Orbitron / Share Tech Mono），模拟星际飞船的指挥控制界面。

## ✨ 功能特性

- **霓虹科幻界面**：星云渐变背景、发光边框面板、自定义 CSS 主题
- **导航控制台**：扇区选择、推进器 / 护盾滑块、曲速引擎开关
- **实时指标**：船体完整度、反应堆功率、护盾频率、氧气储备
- **遥测数据流**：中微子通量、等离子密度、引力阱实时折线图
- **交互操作**：曲速跳跃（含状态动画）、升起护盾、扇区扫描

## 📦 环境要求

- Python >= 3.14
- [uv](https://docs.astral.sh/uv/)

## 🚀 快速开始

```bash
# 同步依赖（首次运行会自动创建虚拟环境）
uv sync

# 启动应用
uv run streamlit run app.py
```

启动后在浏览器打开终端提示的地址（默认 http://localhost:8501）。

## 🗂️ 项目结构

```
.
├── app.py            # Streamlit 主应用
├── main.py           # 入口占位脚本
├── pyproject.toml    # 项目与依赖配置
├── uv.lock           # 依赖锁定文件
└── README.md
```

## 🧩 依赖管理

本项目使用 uv 管理依赖：

```bash
# 添加依赖
uv add <包名>

# 移除依赖
uv remove <包名>
```

## 📄 许可证

MIT
