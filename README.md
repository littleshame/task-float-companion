# task-float-companion

DeepSeek Harness 任务悬浮窗的桌面端：一个零依赖（只用 Python 标准库 + tkinter）的置顶小窗，由 [dsh-task-float](https://github.com/littleshame/dsh-task-float) 插件通过 stdin/stdout 的 NDJSON 协议驱动。

- 按工作区分组；已完成未查看的任务排在最前，其次是等待确认、仍在运行。
- 状态由形状承载：绿色对勾 / 琥珀色圆点 / 灰色细环，不只依赖颜色。
- 任务刚完成时卡片呼吸约 0.7 秒，然后静止；尊重系统的"减少动态效果"设置。
- 无任务时收成一条标题栏；可拖动、滚轮滚动、跟随系统深浅色。

Windows 是当前主要目标；macOS / Linux 的差异集中在 `companion_platform.py`，都有朴素适配。

## 环境

- Python 3.12+，需要 tkinter。
- 无第三方依赖。

## 单独预览

```powershell
python preview.py        # 内置演示数据，Ctrl+C 退出
python preview.py 5      # 5 秒后自动退出
```

`preview.py` 会拉起 `companion.py`，喂一份演示状态并保持 stdin 打开，所以窗口会一直显示。

## 协议

宿主 → 窗口（stdin，每行一个 JSON 对象）：

```json
{"type":"state","tasks":[{"id":"s1","title":"修复登录页的中文乱码问题","status":"running","startedAt":1735689600000,"completedAt":null,"workspace":"demo"}]}
```

- `status`：`running` | `waiting` | `done`
- `startedAt` / `completedAt`：Unix 毫秒时间戳；运行中的任务 `completedAt` 为 `null`
- `workspace`：分组名，缺省为 `未分组`

窗口 → 宿主（stdout）：

| 消息 | 时机 |
| --- | --- |
| `{"type":"ready"}` | 窗口已就绪，可以接收第一份状态 |
| `{"type":"dismiss","id":"..."}` | 用户点了已完成卡片的 `✓` |
| `{"type":"open","id":"..."}` | 用户点了卡片，请宿主打开对应 Session |
| `{"type":"close"}` | 用户关闭了窗口 |

窗口自己不做任何导航；点击卡片只是把 Session id 报给宿主。

## 结构

| 文件 | 作用 |
| --- | --- |
| `companion.py` | 渲染器：分组、卡片、呼吸动画、折叠、滚动、拖拽 |
| `companion_platform.py` | 所有平台相关逻辑：主题探测、减少动态、DPI、窗口标志、滚轮单位 |
| `preview.py` | 不依赖 DSH 的本地预览 |

## 测试

```powershell
python -m unittest discover -s test -p "test_*.py"
```

进程级测试会真实拉起窗口（约 1 秒），这是协议回归的一部分。
