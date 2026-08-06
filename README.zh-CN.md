# PySide6 Windows Desktop Infra

[English](README.md) | 简体中文

一个 Windows 优先的 PySide6 工程基线，把桌面应用从**可视化 UI 编辑**、**功能装配与可靠后台任务**，一直连接到**经过验证、可交付的 Windows 应用资产**。

它主要面向需要管理外部任务的工程工具，而不是内容型桌面应用，例如启动器、设备工具、本地服务控制台、数据工具、测试工作台，以及需要编排长时间任务或外部进程的应用。

当前技术基线为 [PySide6 6.11.1](https://pypi.org/project/PySide6/)、Python 3.12–3.14、Qt Widgets/Designer、`pytest-qt`、`pyside6-deploy` 和 Windows GitHub Actions。

## 解决什么问题

PySide6 已经提供了优秀的 UI 绑定和部署工具，但生产级桌面团队仍需自行定义这些环节如何协作：

- 设计人员和开发人员需要稳定的 `.ui` 编辑与代码生成约定；
- 新功能需要接入统一外壳，同时避免入口演变成全局 Manager；
- 资源在源码运行和冻结后的可执行文件中应保持一致；
- 后台任务和子进程不能阻塞 GUI，也不能在 GUI 退出后失控；
- 启动、失败补偿、关闭和本地配置必须具有明确的所有权；
- CI 必须验证最终参与打包的输入；
- Windows 发布需要冒烟测试、可选签名、校验和、来源证明和稳定的压缩包结构。

本项目用一个小型、可运行的参考工程，为以上问题提供一套相互一致的工程约定。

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
- 生成的 Python 是确定性的构建输入，不允许手工修改；
- 每个功能拥有一个 Designer 视图和轻量适配层，并声明稳定身份；
- 组合根显式创建服务并装配功能；
- CI 在静态分析和 UI 测试前重新生成 Qt 代码，及时发现过期或无效资源；
- 发布构建重复执行验证、部署同一入口、运行冻结后的程序，再生成发布证据。

扩展约定参见 [UI 到发布的工作流](docs/ui-to-release-workflow.zh-CN.md)。

## 与同类项目相比有什么不同

多数方案擅长某一个层面。本仓库有意优化 UI 生产、运行期所有权和 Windows 交付之间的衔接。

| 相关项目或方案 | 主要优势 | 本仓库的差异与价值 |
| --- | --- | --- |
| [Qt for Python 示例](https://doc.qt.io/qtforpython-6/examples/index.html)、[`pyside6-project`](https://doc.qt.io/qtforpython-6/tools/pyside-project.html) 和 [`pyside6-deploy`](https://doc.qt.io/qtforpython-6/deployment/deployment-pyside6-deploy.html) | 权威的 Qt API、UI/资源工具、项目工具和部署能力。 | 把官方工具组成一条明确的工作流，再增加功能装配、运行期所有权、打包前验证、冻结程序冒烟测试和发布证据。 |
| [`SHIINASAMA/pyside-template`](https://github.com/SHIINASAMA/pyside-template) | 产品外壳能力广：Designer 资源、qasync、主题、国际化、更新、打包及多套 CI。 | 有意保持较窄的产品能力，重点是可审查的 Qt Widgets 功能边界、隔离的后台编排、可补偿生命周期以及可追溯 Windows 资产。 |
| [`trin94/PySide6-project-template`](https://github.com/trin94/PySide6-project-template) | Qt Quick/QML 原型、资源、国际化、测试和 CI。 | 面向 Qt Widgets 和 Designer 优先的工程工具功能工作流，并显式处理外部进程所有权，而不是提供 QML 应用基线。 |
| [`Cheukfung/pyqt-fluent-widgets-template`](https://github.com/Cheukfung/pyqt-fluent-widgets-template) | Fluent UI、MVVM、页面懒加载、依赖注入、UI 测试和安装器。 | 不绑定视觉系统；功能装配和运行服务不依赖主题、导航库或特定产品外壳。 |
| [PyInstaller](https://pyinstaller.org/en/stable/) 或直接使用 [Nuitka](https://nuitka.net/doc/user-manual.pdf) | 成熟的可执行文件打包能力和底层构建控制。 | 不重复实现打包器，而是定义打包前后应发生什么；Qt 官方部署封装只是默认构建机制。 |
| [qasync](https://pypi.org/project/qasync/) | 在 Qt 主事件循环中自然使用 `async`/`await`。 | 使用独立 asyncio 工作循环和显式 Qt 信号，使外部任务与 GUI 循环隔离，边界清晰且可测试；代价是跨线程通信更显式。 |
| Designer 生成类直接接入单体窗口 | 小型应用接入成本低。 | 分离生成视图、功能适配、应用装配、基础设施和打包。当多人持续添加功能或应用拥有易失败的外部任务时，这个边界更有价值。 |

本项目不声称发明了新的 UI 工具包、编译器、依赖注入框架或视觉系统。它的优势是提供一条紧凑的端到端约定，并允许每个阶段独立替换。

## 已实现的工程策略

- **Designer 优先的 UI 源码：** 可编辑 `.ui` 与生成的 Python 明确分离。
- **显式功能装配：** 拒绝重复功能身份，按顺序挂载，按相反顺序执行幂等关闭。
- **编译资源边界：** QSS 和图标由 Qt 资源系统嵌入，避免依赖开发机绝对路径。
- **面向失败设计的生命周期：** 状态迁移受约束；后续步骤失败时，事务型钩子补偿已经完成的启动工作。
- **可见的 GUI 线程边界：** 独立 asyncio 循环承载非 GUI 工作，不可变事件通过 Qt 信号返回。
- **子进程所有权：** 参数安全启动、并发上限、超时、结构化输出，以及 terminate 到 kill 的取消升级。
- **本地状态原子更新：** 配置经过校验并原子替换，存放在用户级目录。
- **理解 UI 的 CI：** Windows CI 在 Python 3.12–3.14 上重新生成 Qt 模块，并执行 lint、严格类型检查、核心测试和无界面 Qt 交互测试。
- **可追溯交付：** 发布使用 `pyside6-deploy` 构建、对可执行程序做冒烟测试、可选 Authenticode 签名，并生成清单、校验和、ZIP 及 GitHub 证明。

## 代价与非目标

- 生成模块被提交到仓库，便于代码审查和源码分发；CI 通过重新生成检查漂移。偏好仅在构建时生成的团队可以调整此策略。
- 新增可视化功能需要 `.ui`、生成模块和轻量适配器，比直接在代码中创建控件多一层约定。
- 独立 asyncio 工作线程适合进程密集型工具；若协程应自然共享 Qt 主循环，应选择 qasync。
- 本工程以 Windows 为首要平台，不包含自动更新、崩溃上报、统计分析、国际化、安装器 UI、macOS 公证或 Linux 打包。
- PFX 签名是可选示例，不是公共分发的通用建议；生产环境应按条件接入托管或硬件保护的签名方式。
- 这是基础设施和参考外壳，不是完整应用框架或 UI 设计系统。

## 目录结构

```text
ui/                         Designer 管理的外壳和功能表单
assets/                     QSS 与源图片
resources/                  Qt 资源清单
python/
  desktop_infra/
    generated/              pyside6-uic / pyside6-rcc 产物
    feature_modules/        实现功能约定的 UI 适配层
    app.py                   组合根和应用外壳
    features.py              有序的功能装配与关闭
    ...                      生命周期、配置、事件、异步服务
  process_orchestration/    可取消子进程和目标编排
  main.py                    部署入口
tests/                       核心、编排和无界面 UI 测试
scripts/                     Designer、生成、构建、签名、打包脚本
.github/workflows/           Windows CI 和发布流水线
docs/                        可公开的技术设计
```

## 本地开发

支持 Python 3.12–3.14 和 PowerShell。

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"

# 编辑应用外壳；也可以传入 ui\features\lifecycle.ui 编辑功能表单。
.\scripts\open-designer.ps1

# 重新生成 Python 绑定和编译后的 Qt 资源。
.\scripts\generate-qt.ps1

.\.venv\Scripts\python -m desktop_infra
.\.venv\Scripts\python -m ruff check .
.\.venv\Scripts\python -m mypy python
.\.venv\Scripts\python -m pytest
```

新增功能时，在 `ui/features` 创建表单，将其加入 `generate-qt.ps1`，实现 `FeatureModule`，并在 `build_features` 中注册。详细约定与审查点参见[工作流说明](docs/ui-to-release-workflow.zh-CN.md)。

## 构建与发布

```powershell
.\scripts\build-windows.ps1 -Version 0.1.0
./artifacts/PySide6WindowsDesktopInfra.exe --smoke-test
.\scripts\write-checksums.ps1 -ArtifactDirectory artifacts
.\scripts\package-windows.ps1 -Version 0.1.0
```

推送版本标签会运行完整 GitHub Actions 发布流程。只有受保护发布环境提供证书 secret 时才启用签名。参见 [Windows 交付](docs/windows-delivery.md)。

## 延伸阅读

- [应用架构](docs/architecture.md)
- [UI 到发布的工作流](docs/ui-to-release-workflow.zh-CN.md)
- [后台任务与子进程所有权](docs/background-tasks.md)
- [Windows 交付流水线](docs/windows-delivery.md)

## 许可证

[MIT](LICENSE)
