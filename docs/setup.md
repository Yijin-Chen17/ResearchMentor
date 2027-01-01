# ResearchMentor 安装与维护

[返回首页](../README.md) · [安装命令](../README.md#快速开始) · [上手示例](../README.md#上手示例) · [科研场景指南](guide.md)

安装只为当前用户提供 Skill。使用哪个系统运行 Codex，就在哪个系统安装。安装后，在目标课题根目录打开新的 Codex 对话。每个课题分别开启。

## 更新已有安装

[安装脚本](../scripts/install_skill.py)会把仓库中的 `research-mentor/` 复制到 `~/.agents/skills/research-mentor`。如遇同名目录或链接，脚本会停止。更新仓库源码不会自动更新已复制的 Skill。

1. 确认当前安装的位置、来源和个人修改。如果是独立副本，先移到 Skills 目录以外备份。
2. 取得新版仓库，在仓库根目录重新运行[对应系统的安装命令](../README.md#快速开始)中的最后一行。
3. 在目标课题新开对话，输入「导师状态」查看当前设置。已有课题记录保留在课题目录里。

## 用符号链接跟随源码

在 macOS、Linux 或 WSL 上开发时，可以跳过复制安装，在仓库根目录运行以下命令。请保留仓库，移动后需更新链接。已有链接时，先确认它指向你要更新的源码目录。

```sh
mkdir -p "$HOME/.agents/skills"
target="$HOME/.agents/skills/research-mentor"
if [ -e "$target" ] || [ -L "$target" ]; then
  echo "目标已存在，未覆盖：$target"
else
  ln -s "$PWD/research-mentor" "$target"
fi
```

## 可选绘图依赖

使用内置 `plot` 需要 Matplotlib 3.6+，中文标签还需要本地中文字体。可按[配对图示例](writing-mentoring.md#复现配对图)验证。其他示例的依赖以各自的复现说明为准。

## 换窗口后没有接上

- **确认目录。** 在同一课题根目录打开新对话。请选具体的课题文件夹，用户主目录和文件系统根目录无法启用项目记录。其他工作树不会自动带上本地数据库，未保存的附件也不会自动迁移。Windows 与 WSL 请勿交替操作同一个记忆库。
- **检查开关。** 说「导师状态」查看当前项目。关闭时导师会移除原样保留的指令块并保留记录。主动关闭后，明确说「重新开启科研导师」才会恢复。
- **检查加载。** 接续依赖 Codex 读取[项目指令](https://learn.chatgpt.com/docs/agent-configuration/agents-md)并发现 [Skill](https://learn.chatgpt.com/docs/build-skills)。客户端、指令覆盖或长度限制可能影响加载。已开启的项目可以显式输入 `$research-mentor` 继续。
- **检查材料。** 导师没有后台监控进程。下次读取时才会检查已绑定的文件或版本。建议绑定小型结果表、清单和稿件。修改论文或代码前仍需重新核对原件。

在目标课题目录运行以下只读命令，分别查看开关、未决问题和切换路径。Windows 使用 [PowerShell 指南](../research-mentor/references/windows.md)中的解释器和脚本路径。

```sh
python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py status
python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py resume
python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py trails
```

详见[记忆命令](../research-mentor/references/memory.md)和[跨窗口验证](memory-and-resumption.md)。

## 运行测试

在开发仓库根目录运行。测试使用临时目录，需要 Git，无需向模型发请求。缺少 Codex CLI 时跳过指令发现测试，缺少 Matplotlib 时跳过实际绘图测试。

```sh
python3 -B -m unittest discover -s tests -v
```

Windows 请在临时 PowerShell 会话中运行以下命令。

```powershell
$env:PYTHONUTF8 = '1'
py -3 -B -m unittest discover -s tests -v
```

## 开发资料

运行时只使用 [research-mentor/](../research-mentor/)，[prototype/](../prototype/) 保留为早期设计快照。

- [架构设计](architecture/README.md) · [开发路线图](architecture/08-roadmap.md) · [验收案例](architecture/08b-cases.md) · [旧项去向](architecture/08a-coverage.md)
- [早期架构快照](architecture/01-current.md) · [科研阶段与能力对照（规划）](architecture/04c-research-stage.md)
- [研究依据与设计取舍](design-evidence.md) · [参考仓库与许可](repositories/README.md)

感谢 Ducktor、ARS-Codex、ARIS 和 PaperSpine 对课题开关、恢复检查、任务与结果区分和证据关联的启发。使用 ResearchMentor 无需安装这些项目。
