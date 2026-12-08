# PySide6 Windows Desktop Infra

[English](README.md) | 简体中文

[![Windows CI](https://github.com/PerrinYong/pyside6-windows-desktop-infra/actions/workflows/ci.yml/badge.svg)](https://github.com/PerrinYong/pyside6-windows-desktop-infra/actions/workflows/ci.yml)
[![Windows Release](https://github.com/PerrinYong/pyside6-windows-desktop-infra/actions/workflows/windows-release.yml/badge.svg)](https://github.com/PerrinYong/pyside6-windows-desktop-infra/releases)
[![Python 3.12–3.14](https://img.shields.io/badge/python-3.12--3.14-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![PySide6 6.11](https://img.shields.io/badge/PySide6-6.11-41CD52?logo=qt&logoColor=white)](https://pypi.org/project/PySide6/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

一个 Windows 优先的 **PySide6 桌面工程基线与 GitHub 模板仓库（Template Repository）**，把桌面工程工具从 **Qt Designer `.ui` 可视化编辑**、**模块化功能装配与独立线程后台/子进程管理**，一路打通到 **经过冻结态冒烟测试与来源证明的 Windows 可交付压缩包**。

> **立即复用或核验交付物**：点击仓库右上角 **`Use this template`** 即可一键基于本基线初始化新项目；或前往 **[Releases](https://github.com/PerrinYong/pyside6-windows-desktop-infra/releases)** 直接检视由 GitHub Actions 自动构建并通过冻结态冒烟测试的真实 Windows 发布包（`ZIP` + `SHA-256` + 构建清单 + GitHub Artifact Attestation）。

本项目专门面向**管理外部任务与硬件/服务的工程类桌面工具**（而非内容消费型外壳）：启动器、设备调试台、本地服务控制台、数据处理工具、自动化测试工作台，以及需要编排长耗时任务或外部子进程的桌面软件。

当前技术基线为 [PySide6 6.11.1](https://pypi.org/project/PySide6/)、Python 3.12–3.14、Qt Widgets/Designer、`pytest-qt`、`pyside6-deploy` 和 Windows GitHub Actions。

![PySide6 Windows Desktop Infra 参考应用外壳运行截图：展示模块化 Qt Designer 功能页挂载、受约束生命周期状态机与隔离活动日志](assets/windows-reference-shell.png)

*上图：可运行参考外壳（`python -m desktop_infra`）实机界面——加载编译后的 `.ui` / `.qrc` 资源，通过 `FeatureRegistry` 显式挂载功能模块，并与独立于 GUI 主线程的 `AsyncioService` 协作。*

## 60 秒快速试跑（Quick Start）

支持 Windows 下的 Python 3.12–3.14 与 PowerShell：

```powershell
git clone https://github.com/PerrinYong/pyside6-windows-desktop-infra.git
cd pyside6-windows-desktop-infra
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m desktop_infra
```

## 解决什么问题

PySide6 已经提供了优秀的 UI 绑定和部署工具，但生产级桌面团队仍需自行定义这些环节如何协作：

- 设计人员和开发人员需要稳定的 `.ui` 编辑与代码生成约定；
- 新功能需要接入统一外壳，同时避免入口演变成全局 Manager；
- 资源在源码运行和冻结后的 `.exe` 可执行文件中必须保持一致；
- 后台任务和子进程不能阻塞 GUI，也不能在 GUI 退出后残留失控；
- 启动、失败补偿、关闭和本地配置必须具有明确的所有权；
- CI 必须验证最终参与打包的真实生成输入；
- Windows 发布需要冻结程序冒烟测试、可选签名、校验和、来源证明和稳定的压缩包结构。

本项目用一个紧凑、可运行的参考工程，为以上问题提供一套相互咬合的工程契约。

## 核心差异：连续的桌面开发与交付工作流

```mermaid
flowchart LR
    Designer["Qt Designer<br/>.ui 表单"] --> Generate["pyside6-uic / pyside6-rcc"]
    Assets["QSS、图标、resources.qrc"] --> Generate
    Generate --> Modules["生成的 Python 模块"]
    Modules --> Compose["应用外壳 + 功能注册表<br/>组合根"]
    Compose --> Runtime["生命周期、异步任务、<br/>子进程所有权"]
    Runtime --> Verify["Lint、类型、单元与 UI 测试"]
    Verify --> Deploy["pyside6-deploy"]
    Deploy --> Smoke["冻结程序冒烟测试"]
    Smoke --> Release["签名、清单、SHA-256、<br/>ZIP、证明与发布"]
```

项目的价值不在某一个方框，而在这些环节之间经过代码落实的约定：

- `.ui`、`.qrc`、QSS 和图片是可编辑的源资产；
- 生成的 Python 是确定性的构建输入，严禁手工修改；
- 每个功能拥有一个 Designer 视图和轻量适配层，并声明稳定身份；
- 组合根显式创建服务并装配功能；
- CI 在静态分析和 UI 测试前重新生成 Qt 代码，及时拦截过期或漂移资源；
- 发布构建重复执行验证、部署同一入口、运行冻结后的程序执行 `--smoke-test`，再生成完整发布证据。

扩展约定参见 [UI 到发布的工作流](docs/ui-to-release-workflow.zh-CN.md)。

## 与同类项目相比有什么不同

多数方案擅长某一个层面。本仓库有意优化 UI 生产、运行期所有权和 Windows 交付之间的衔接。

| 相关项目或方案 | 主要优势 | 本仓库的差异与价值 |
| --- | --- | --- |
| [Qt for Python 示例](https://doc.qt.io/qtforpython-6/examples/index.html)、[`pyside6-project`](https://doc.qt.io/qtforpython-6/tools/pyside-project.html) 和 [`pyside6-deploy`](https://doc.qt.io/qtforpython-6/deployment/deployment-pyside6-deploy.html) | 权威的 Qt API、UI/资源工具、项目工具和部署能力。 | 把官方工具组成一条明确的工作流，再增加功能装配、运行期所有权、打包前验证、冻结程序冒烟测试和发布证据。 |
| [`SHIINASAMA/pyside-template`](https://github.com/SHIINASAMA/pyside-template) | 产品外壳能力广：Designer 资源、qasync、主题、国际化、更新、打包及多套 CI。 | 有意保持收敛的产品面，重点保障可审查的 Qt Widgets 功能边界、隔离的后台编排、可补偿生命周期以及可追溯 Windows 交付产物。 |
| [`trin94/PySide6-project-template`](https://github.com/trin94/PySide6-project-template) | Qt Quick/QML 原型、资源、国际化、测试和 CI。 | 面向 Qt Widgets 和 Designer 优先的工程工具功能工作流，并显式处理外部进程所有权，而非 QML 应用基线。 |
| [`Cheukfung/pyqt-fluent-widgets-template`](https://github.com/Cheukfung/pyqt-fluent-widgets-template) | Fluent UI、MVVM、页面懒加载、依赖注入、UI 测试和安装器。 | 不绑定任何第三方视觉系统；功能装配和运行服务不依赖特定主题、导航库或产品外壳。 |
| [PyInstaller](https://pyinstaller.org/en/stable/) 或直接使用 [Nuitka](https://nuitka.net/doc/user-manual.pdf) | 成熟的可执行文件打包能力和底层构建控制。 | 不重复实现打包器，而是定义打包前后必须发生什么；Qt 官方部署封装只是默认构建机制。 |
| [qasync](https://pypi.org/project/qasync/) | 在 Qt 主事件循环中自然使用 `async`/`await`。 | 使用独立后台线程 asyncio 工作循环与显式 Qt 信号，使重型外部任务与 GUI 主循环彻底隔离，边界清晰且易于测试。 |
| Designer 生成类直接接入单体窗口 | 小型脚本接入成本最低。 | 分离生成视图、功能适配、应用装配、基础设施和打包；多人协作或应用承载易失败的外部任务时，该边界长期收益显著。 |

本项目不声称发明了新的 UI 工具包、编译器、依赖注入框架或视觉系统。它的优势是提供一条紧凑的端到端约定，并允许每个阶段按需独立替换。

## 已实现的工程策略

- **Designer 优先的 UI 源码：** 可编辑 `.ui` 与生成的 Python 明确分离。
- **显式功能装配：** 拒绝重复功能身份，按顺序挂载，按相反顺序执行幂等关闭。
- **编译资源边界：** QSS 和图标由 Qt 资源系统嵌入（`:/infra/...`），消除开发机路径假设。
- **面向失败设计的生命周期：** 状态迁移受约束；后续步骤失败时，事务型钩子自动补偿已完成的启动动作。
- **可见的 GUI 线程边界：** 独立 asyncio 线程承载非 GUI 工作，不可变事件通过 Qt 信号回传。
- **子进程所有权：** 参数安全启动、并发上限、超时、结构化输出采集，以及 `terminate -> kill` 取消升级。
- **本地状态原子更新：** 用户目录配置经过校验并采用原子替换落盘。
- **理解 UI 的 CI：** Windows CI 在 Python 3.12–3.14 矩阵上重新生成 Qt 模块，并执行 `ruff`、`mypy --strict`、核心测试与无界面 `pytest-qt` 交互测试。
- **可追溯交付：** 发布使用 `pyside6-deploy` 构建、对可执行程序做冒烟测试、支持可选 Authenticode 签名，并输出清单、SHA-256、ZIP 与 GitHub 来源证明。

## 代价与非目标

- 生成模块被提交到仓库，便于代码审查和源码分发；CI 通过重新生成拦截漂移。偏好仅构建期生成的团队可自行调整。
- 新增可视化功能需要 `.ui`、生成模块和轻量适配器，比纯代码手写控件多一层结构约定。
- 独立 asyncio 工作线程适合进程密集型工程工具；若协程应自然共享 Qt 主循环，请选择 `qasync`。
- 本工程以 Windows 为首要平台，不包含自动更新、崩溃上报、统计分析、国际化、安装器向导、macOS 公证或 Linux 打包。
- PFX 签名仅作可选流水线示例；正式商业分发建议按需接入硬件令牌或云端托管签名。

## 目录结构

```text
ui/                         Designer 管理的外壳和功能 .ui 表单
assets/                     QSS 样式、应用图标与实机截图
resources/                  Qt .qrc 资源清单
python/
  desktop_infra/
    generated/              pyside6-uic / pyside6-rcc 确定性生成产物
    feature_modules/        实现功能契约的轻量 UI 适配层
    app.py                  组合根和应用外壳
    features.py             有序功能挂载与逆序幂等关闭
    ...                     生命周期状态机、配置、事件、异步工作线程
  process_orchestration/    可取消子进程与目标编排
  main.py                   部署打包入口
tests/                      核心、子进程编排与无界面 pytest-qt 测试
scripts/                    Designer 启动、Qt 代码生成、构建、签名、打包脚本
.github/workflows/          Windows 多版本 CI 与自动化 Release 流水线
docs/                       架构与交付设计文档
```

## 本地开发与扩展新功能

```powershell
# 用 Qt Designer 打开主外壳（也可传入 ui\features\lifecycle.ui 编辑功能表单）
.\scripts\open-designer.ps1

# 修改 .ui 或 .qrc 后重新生成 Python 绑定与编译资源
.\scripts\generate-qt.ps1

# 运行与 CI 一致的本地完整验证
.\.venv\Scripts\python -m ruff check .
.\.venv\Scripts\python -m mypy python
.\.venv\Scripts\python -m pytest
```

新增功能时，在 `ui/features` 创建表单，加入 `scripts/generate-qt.ps1`，实现 `FeatureModule`，并在 `build_features` 中显式注册。详细约定与审查检查点参见 [UI 到发布的工作流](docs/ui-to-release-workflow.zh-CN.md)。

## 构建与发布

```powershell
.\scripts\build-windows.ps1 -Version 0.1.0
./artifacts/PySide6WindowsDesktopInfra.exe --smoke-test
.\scripts\write-checksums.ps1 -ArtifactDirectory artifacts
.\scripts\package-windows.ps1 -Version 0.1.0
```

推送 `v*` 版本标签会自动触发 [`.github/workflows/windows-release.yml`](.github/workflows/windows-release.yml) 完成打包、冒烟测试、校验和、来源证明与 GitHub Release 发布。参见 [Windows 交付](docs/windows-delivery.md)。

## 延伸阅读

- [应用架构](docs/architecture.md)
- [UI 到发布的工作流](docs/ui-to-release-workflow.zh-CN.md)
- [后台任务与子进程所有权](docs/background-tasks.md)
- [Windows 交付流水线](docs/windows-delivery.md)
- 作者关于跨平台软件工程与可靠系统构建的更多文章：[石心 · Perrin Yong (pystone.net)](https://www.pystone.net/profile/)

## 许可证

[MIT](LICENSE)
