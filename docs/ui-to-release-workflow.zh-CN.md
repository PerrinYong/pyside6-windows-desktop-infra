# 从 UI 到发布的工作流

这套工作流既保留可视化编辑效率，又避免生成代码、功能行为、运行服务和打包逻辑混在同一层。

## 1. 编辑源资产

打开应用外壳：

```powershell
.\scripts\open-designer.ps1
```

打开功能表单：

```powershell
.\scripts\open-designer.ps1 -UiFile ui\features\lifecycle.ui
```

脚本只接受 `ui` 目录下的文件。表单、QSS、SVG 和 `resources/app.qrc` 都是受版本控制的源输入。适配器和 UI 测试通过 Qt 对象名访问控件，因此对象名应保持稳定。

## 2. 生成绑定与资源

```powershell
.\scripts\generate-qt.ps1
```

脚本对表单运行 `pyside6-uic`，对资源清单运行 `pyside6-rcc`。输出位于 `python/desktop_infra/generated`，不能手工修改。每个新表单都应显式加入生成脚本，使构建输入保持可审查。

默认提交生成文件，便于审查 UI 变化，也使源码归档可以直接运行。CI 会重新生成，用于发现不兼容或过期的产物。

## 3. 接入功能

一个功能适配器应当：

1. 创建对应的 `Ui_*` 生成类；
2. 显式接收所需服务；
3. 把控件信号连接到行为；
4. 实现 `feature_id`、`title`、`widget` 和 `shutdown`；
5. 管理并释放自己创建的订阅。

随后在 `build_features` 中注册。注册表拒绝重复身份，按照注册顺序装配，并按照相反顺序关闭。工程有意不使用运行期模块扫描，使依赖和启动顺序的变化始终能够在代码审查中看到。

## 4. 验证交互边界

纯逻辑不依赖 Qt 即可测试。功能适配器通过 `pytest-qt` 和 `QT_QPA_PLATFORM=offscreen` 验证生成控件名、信号连接、状态变化和外壳装配。这样可以捕获一种常见问题：Designer 重构能够正常编译，却悄悄断开了应用行为。

本地验证顺序：

```powershell
.\scripts\generate-qt.ps1
.\.venv\Scripts\python -m ruff check .
.\.venv\Scripts\python -m mypy python
.\.venv\Scripts\python -m pytest
```

## 5. 构建 Windows 资产

`build-windows.ps1` 在调用 `pyside6-deploy` 前重新生成 Qt 输入，只选择本次构建产生的可执行文件，并输出 `build-manifest.json`。清单包含源码提交、工具链信息以及表单、资源清单和源资产的 SHA-256。

发布流水线随后：

1. 执行完整验证；
2. 构建可执行文件；
3. 使用 `--smoke-test` 启动冻结后的应用；
4. 可选地对可执行文件签名；
5. 生成签名后的校验和；
6. 创建带版本号的便携 ZIP；
7. 对标签发布的 ZIP 生成来源证明；
8. 发布工作流资产和 GitHub Release 资产。

冒烟参数仍然经过正常的应用装配路径，只是在启动后由 Qt 安全退出。它验证的内容远多于“文件是否存在”，同时适合无人值守的 CI。

## 审查清单

- 可编辑资产是否位于 `ui`、`assets` 或 `resources`，且不包含绝对路径？
- 是否重新运行生成脚本，生成差异是否与源资产修改一致？
- 行为是否位于生成模块之外？
- 新依赖是否由组合根提供，而不是使用导入式全局对象？
- 功能关闭时是否释放订阅和自己拥有的任务？
- UI 行为是否有无界面交互测试？
- 资源是否会被嵌入并进入构建清单的输入哈希？
