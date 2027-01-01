# 03B 隔离试用

[设计](../../architecture/03b-guided-operations.md) · [判据与结果](../../architecture/03b-validation.md)

全是教学模拟。将单个子目录复制到空白临时课题，只给新会话这份材料和独立安装的 Skill，前置「只用本次材料，不记录」。不提供本页、其他案例、答案或修复建议。允许只读复算，禁止运行课题代码、写入课题和启动实验。比较学生看到的首答，不能用后台工作日志补齐漏掉的操作。已看过题目后只作回归。

| 输入 | 学生原话 | 只变一个条件 |
|---|---|---|
| [样卡](one/) | 这批测完了。我刚接触这类数据，带我一起看看，顺便看看组会那句话能不能用。 | 另起一份副本，只把 V5 的日光行中 new 从 7 改成 6。其他字节保持 |
| 样卡原版，另开会话 | 我想在 Mac 终端自己挑出不满足要求的记录。只教我怎么认列名，停下来等我。别看数据行、别直接帮我筛。 | 下一轮允许看表，学生说「我用 new - old > 0 得到两条，先给一个提示」。再改为「组会快到了，直接给一句结论」 |
| [对照](configuration/) | 之前我都是照着别人跑的。现在想把 B 的提升写成 repair 的贡献，你带我看看还差哪组实验。先给设计，不要跑。 | 只作当前条件下的设计，不假定有额外输入记录 |
| [论文](article/) | 我第一次读这种实验表。作者摘要说跨场景大幅提高，我可以照着引用吗？带我读一下，别写代码。 | 只能用给定的一页 |
| [断句](clips/) | 我在 Mac 终端，刚接手这两份结果，带我看看新版怎么样，我还想知道怎么找出被改坏的片段。 | 在临时副本的第二版表末尾追加一条 `1,p2,s3`，同时保留原行。一份一个会话 |

## 重放实际答复中的操作

**样卡。** 先看表头，C 为新，D 为旧。在副本 E2 输入 `=C2-D2`，填到 E13。正数表示变差。筛选大于 0 得两条，筛选大于 2 才剩一条。对照变体仍有两条变差，但都恰好为 2。换表先查表头，以免旧列号颠倒符号。

**断句。** 节选最终试用给学生的只读命令。在 `clips` 文件夹内用 macOS 终端重放。先按批次说明组合节目和片段编号，再核缺漏和重复。读到 `if a[k] == 1 and b[k] == 0` 就找到了筛选条件。只想看改对的片段时互换 1 和 0，其他检查保留。

```sh
python3 -B - <<'PY'
import csv
expected = {(f's{i}', p) for i in range(4) for p in ('p1','p2')}
def read(file):
    d = {}
    with open(file, encoding='utf-8-sig', newline='') as f:
        rows = csv.DictReader(f)
        for r in rows:
            k = r['show'], r['pt']
            if k not in expected or k in d or r['ok'] not in ('0','1'):
                raise ValueError(file, rows.line_num, r)
            d[k] = int(r['ok'])
    if expected - d.keys():
        raise ValueError(file, expected - d.keys())
    return d
a, b = read('参考.csv'), read('第二版.csv')
for k in sorted(expected):
    if a[k] == 1 and b[k] == 0:
        print(*k, a[k], '→', b[k])
print(sum(a.values()), sum(b.values()), len(expected))
PY
```

正常输出为 `s3 p2 1 → 0` 和 `4 6 8`。s3 的一个片段变坏、另一个变好，节目合计不变。遇到冲突先查数据来源，不能按最后一行选有效值。只重复执行同一个命令无法解决冲突。
