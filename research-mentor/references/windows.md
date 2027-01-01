# 原生 Windows 调用

在当前课题目录执行。WSL 中运行的 Codex 用 Linux 命令。所有示例均由导师按用户意图选择执行，安装、演示、修改开关和保存记录各自独立。

## 选择解释器并定位 Skill

用 `py -3 --version` 检查 Python 3.11+。若启动器不可用或版本过低，检查 `python --version`，确认可用后把下文的 `py -3` 换成 `python`。也可用 `& $PythonExe` 调用已核实的解释器绝对路径。缺合适解释器时说明记忆功能尚不可用。不要自行安装软件。

在每个独立 PowerShell 进程里设置路径和管道编码。下例为默认安装位置，实际用宿主发现的 SKILL.md 所在目录。脚本路径含空格时也按一个参数传递。编码设置限本次进程，不修改用户配置。复用交互终端时记得还原原编码。

```powershell
$S = Join-Path $HOME '.agents\skills\research-mentor'
$Mentor = Join-Path $S 'scripts\mentor.py'
$OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
py -3 -X utf8 -B "$Mentor" status
```

正文里的 `M` 替换成 `py -3 -X utf8 -B "$Mentor"`，保留其余参数。只运行本轮需要的命令。首次选用用 `M start`，新窗口只读恢复用 `M resume`，需要检查切换路径才用 `M trails`。查状态、明确临时咨询、已关闭项目按入口规则处理。读取 JSON 结果可接 `| ConvertFrom-Json`，并检查 `$LASTEXITCODE`。中文、空格和括号路径保持引号。研究文件用项目相对路径，JSON 中建议用 `材料/数据.csv`，避免反斜杠转义。

## 传递 JSON

将 Bash 的 `<<'JSON'` 改成 PowerShell 单引号 here-string 管道。不要把材料拼成可执行命令。已有文件可用 `Get-Content -LiteralPath $JsonPath -Raw -Encoding UTF8` 读取。下例只查已开启课题中的精读卡。

```powershell
@'
{"limit":3,"queries":[{"route":"direct","domain":"图像","terms":[["augmentation","增强"]]}]}
'@ | py -3 -X utf8 -B "$Mentor" scout
```

`card`、`panel` 和 `proposal` 也从管道读取一个完整对象。对 `save`，把示例中的 `--files`、`--depends`、`--related`、`--decision`、`--intent` 放入单个 JSON 对象，通过 `--json-stdin` 传入，避免旧版 PowerShell 丢失引号。普通文本参数照常传。仅在允许保存、E1 确实处于版本 1 且新记录 intro 不存在时才适用下例。

```powershell
@'
{"depends":{"E1":1}}
'@ | py -3 -X utf8 -B "$Mentor" save intro --rev 0 --question '引言如何写' --finding '先限定本批结果' --next '核对表一' --json-stdin
```

## 获准后运行离线教学例

在未占用的新目录演示。运行失败就停下检查，不能把旧文件当成本轮产物。挑战版将 `toy` 换成 `challenge --challenge`。

```powershell
py -3 -X utf8 -B "$S\scripts\pilot.py" toy
if ($LASTEXITCODE -ne 0) { throw 'Pilot failed' }
py -3 -X utf8 -B "$Mentor" compare toy/baseline.csv toy/rerank.csv --id qid --metric hit --direction higher --scale fraction --match split depth candidates truth
```

分组示例里的 `mkdir ... && cp ...` 可替换为以下命令，再按原参数执行 `M compare`。

```powershell
New-Item -ItemType Directory -Path 'mentor-demo' -ErrorAction Stop | Out-Null
Copy-Item -LiteralPath "$S\assets\slices\original.csv", "$S\assets\slices\revised.csv" -Destination 'mentor-demo' -ErrorAction Stop
```
