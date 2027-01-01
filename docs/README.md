# Home Board 文档

本文档说明如何向 Home Board（PERSONAL DASHBOARD）注册 **Applications** 子应用与 **AI Models**，供人工与 AI Agent 快速接入。

相关路径：

| 路径 | 用途 |
|------|------|
| [`../config.json`](../config.json) | `apps` / `models` 注册表与显示顺序 |
| [`../static/icons/`](../static/icons/) | SVG 图标 |
| [`../app/services.py`](../app/services.py) | 调用 `service.sh` 与 HTTP 探活 |
| `~/workdir/workboard/apps/<app>/` | 子应用落盘目录 |
| [`../../apps/resources/`](../../apps/resources/) | Resources 资源面板（`:12007`） |
| `~/workdir/workboard/models/<name>/` | 模型目录（`service.sh` + `start.sh` 等） |
| `~/workdir/workboard/models/comm/` | 模型公共脚本（`lib.sh`、mode 切换等） |

Home Board 自身监听 **12000**，不代理子应用 / 模型流量，只负责管控与跳转。首页为 Applications、再下为 AI Models。本机与 Windows 资源详情由独立应用 Resources（`:12007`）提供，点击图标后打开。

---

## 如何添加子应用

### 总览（Agent 检查清单）

1. 子应用目录具备可执行的 `service.sh`，支持 `start|stop|status`（建议也支持 `restart`）。
2. 子应用有固定 **HTTP 端口**，本机 `127.0.0.1:<port><health_path>` 可探活。
3. 在 `board/config.json` 的 `apps` 中新增一条注册项，并把 `id` 追加到 `order`。
4. 在 `board/static/icons/` 放置 `{icon}.svg`，与配置里的 `icon` 字段一致。
5. 执行 `chmod +x` 服务脚本；用 `./service.sh status|start|stop` 自测；刷新 Home Board 页面确认状态灯。

**添加模型**：同样契约，但注册到 `models` + `models_order`，目录建议放在 `~/workdir/workboard/models/<name>/`。

**通常不必改** Python / 前端代码：注册表驱动即可。

---

### 1. 子应用依赖要求

Home Board 对子应用 / 模型的唯一硬约定是：**在指定工作目录执行服务脚本**。

#### 1.1 `service.sh` 契约（必须）

| 要求 | 说明 |
|------|------|
| 位置 | 默认 `./service.sh`（相对 `cwd`）；也可在配置里写其它路径 |
| 可执行 | `chmod +x service.sh` |
| 子命令 | 至少支持 `start`、`stop`、`status` |
| 工作目录 | 脚本内应 `cd "$(dirname "$0")"`，不依赖调用方 cwd 之外的相对路径假设 |
| `status` 退出码 | **运行中 → 0**；**已停止 → 非 0**（通常 1） |
| `start` / `stop` | 成功 → 0；失败 → 非 0；stdout/stderr 打印可读信息 |
| 后台化 | `start` 必须拉起守护进程后**退出**（勿前台挂住），否则面板请求会超时 |
| 幂等 | 已运行再 `start`、已停止再 `stop` 应安全返回成功或明确提示 |

参考实现（进程 + pidfile + 端口探测）：

- [`../../apps/notes_browser/service.sh`](../../apps/notes_browser/service.sh)
- [`../../apps/transfer_hub/service.sh`](../../apps/transfer_hub/service.sh)

Docker 类参考：

- [`../../apps/webui/service.sh`](../../apps/webui/service.sh)
- [`../../models/Qwen3.6-35B-uncensored/service.sh`](../../models/Qwen3.6-35B-uncensored/service.sh)

最小行为约定示例：

```bash
./service.sh status   # running → exit 0；stopped → exit 1
./service.sh start    # 后台启动；已在跑则直接成功
./service.sh stop     # 停止；未在跑则直接成功
```

#### 1.2 端口与探活（必须）

| 项 | 说明 |
|----|------|
| 端口 | 对外 HTTP 端口；与 `config.json` 里 `apps[]` / `models[].port` **一致** |
| 探活 | Home Board 在脚本报 running 后请求 `http://127.0.0.1:{port}{health_path}` |
| `health_path` | 默认 `/`；需返回 **2xx/3xx**（跟随重定向）；vLLM 常用 `/v1/models` |
| 「打开」 | 前端用当前页面的 `hostname` + `port` 拼 `http://{host}:{port}/`（自动适配 Tailscale `100.x` / 内网 `192.168.x`） |

端口冲突请避开现有占用：

| 服务 | 端口 |
|------|------|
| Home Board | 12000 |
| Resources | 12007 |
| Notes Browser | 12001 |
| Transfer Hub | 12002 |
| LocalWebui | 12003 |
| Shell | 12004 |
| MACC | 12005 |
| TP2V | 12006 |
| LiveAI | 12008（手机语音用 HTTPS 12443） |
| Multica | 12009 |
| DevHub | 12010 |
| Qwen3.6-35B (vLLM) | 8000 |
| Qwen3.5-9B (vLLM) | 8002 |
| Qwen4-35B-A3B-FP8 (vLLM) | 8003 |
| Qwen Image (sd-server) | 7860 |
| Qwen Image Edit (sd-server) | 7861 |
| Image gateway (WebUI 固定入口) | 7862 |
| Sulphur3 (ComfyUI) | 8188 |

#### 1.3 路径与目录布局（建议）

推荐：

```text
~/workdir/workboard/
├── board/                 # Home Board 本应用
├── apps/                  # Applications 子应用
│   ├── resources/
│   ├── notes_browser/
│   ├── transfer_hub/
│   ├── webui/
│   └── <new_app>/
│       └── service.sh
├── models/                # AI Models 封装
│   └── <model_name>/
│       └── service.sh
├── notes/
└── tools/
```

`board/config.json` 中 `cwd` 推荐写成相对 `board/` 的路径，例如 `"../apps/my_app"`；也支持绝对路径与 `~`。

#### 1.4 其它建议（非必须）

- 本地进程类：提供 `run.sh`（前台）、`service.log`、`.service.pid`，与现有子应用一致。
- Docker 类：`status` 用 `docker ps`；`start` 优先 `docker start`，容器不存在再走创建脚本。
- 鉴权：面板不代管登录；子应用自行处理。
- 不要让 `start` 占用 stdout 管道不退出（需 `nohup`/redirect + 后台 `&`）。

---

### 2. 在 `config.json` 中注册

编辑 [`../config.json`](../config.json)：

```json
{
  "host": "0.0.0.0",
  "port": 12000,
  "apps": [
    {
      "id": "my_app",
      "name": "MyApp",
      "icon": "my_app",
      "port": 12004,
      "cwd": "../apps/my_app",
      "service_script": "./service.sh",
      "health_path": "/"
    }
  ],
  "order": ["notes_browser", "transfer_hub", "webui", "my_app"],
  "models": [],
  "models_order": []
}
```

模型条目字段与 `apps[]` 相同，写入 `models` / `models_order`，出现在下半区 AI Models。

#### 字段说明

| 字段 | 必填 | 说明 |
|------|------|------|
| `id` | 是 | 唯一 ID，API 路径 `/api/apps/{id}/...` 使用；建议 snake_case |
| `name` | 是 | 面板显示名 |
| `icon` | 是 | 图标名，对应 `static/icons/{icon}.svg`（不含扩展名） |
| `port` | 是 | HTTP 端口 |
| `cwd` | 是 | 执行服务脚本前的工作目录（相对 `board/` 或绝对） |
| `service_script` | 是 | 相对 `cwd` 或绝对路径，默认 `./service.sh` |
| `health_path` | 否 | 探活路径，默认 `/` |
| `order` | 是 | Applications 显示顺序；可在 UI「设置」里改并写回 |
| `models_order` | 否 | AI Models 显示顺序 |

修改 `config.json` 后，列表接口会重新加载；若面板进程异常旧缓存，执行 `./service.sh restart`。

---

### 3. 添加图标

1. 新增 SVG 文件：`board/static/icons/{icon}.svg`
2. `icon` 字段与文件名（无 `.svg`）一致，例如 `icon: "my_app"` → `my_app.svg`
3. 建议：
   - `viewBox="0 0 64 64"`
   - 深色底 + 青绿/蓝点缀，与现有 Notes / TransHub / LocalWebui 风格接近
   - 避免依赖外链字体或过大资源

现有图标：`resources.svg`、`notes.svg`、`transhub.svg`、`webui.svg`、`shell.svg`、`macc.svg`、`tp2v.svg`、`liveai.svg`、`multica.svg`、`dev_hub.svg`、`qwen4.svg`、`qwen36.svg`、`qwen35.svg`、`qwenimage.svg`、`qwenimageedit.svg`、`sulphur3.svg`。

前端通过 `/static/icons/{icon}.svg` 加载；**通常无需改 JS**。

---

### 4. 端到端添加步骤（复制即用）

以新应用 `demo`、端口 `12004` 为例：

```bash
# 1) 准备子应用目录与 service.sh（可从 notes_browser 复制后改 NAME/PORT）
mkdir -p ~/workdir/workboard/apps/demo
# ... 实现 service.sh / 业务服务 ...
chmod +x ~/workdir/workboard/apps/demo/service.sh
~/workdir/workboard/apps/demo/service.sh status   # 期望 stopped, exit 1
~/workdir/workboard/apps/demo/service.sh start
~/workdir/workboard/apps/demo/service.sh status   # 期望 running, exit 0
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:12004/

# 2) 图标
# 写入 ~/workdir/workboard/board/static/icons/demo.svg

# 3) 注册：编辑 board/config.json，追加 apps[] 项，并把 "demo" 加入 order

# 4) 验证面板 API（Home Board 需在跑）
curl -s http://127.0.0.1:12000/api/apps | python3 -m json.tool
curl -s -X POST http://127.0.0.1:12000/api/apps/demo/start
curl -s http://127.0.0.1:12000/api/apps/demo/status
```

浏览器打开 Home Board → 应出现新图标；点击可「打开 / 启动 / 停止 / 状态」。

---

### 5. 状态灯含义（验收用）

| 灯 | 条件 |
|----|------|
| 绿 | `service.sh status` 退出 0，且本机 HTTP 探活成功 |
| 灰 | 脚本报已停止 |
| 红 | 脚本报运行中但探活失败，或最近一次 start 失败等异常 |

---

### 6. Agent 常见错误

| 错误 | 后果 | 处理 |
|------|------|------|
| `status` 运行中却返回非 0 | 永远灰灯 | 修正退出码约定 |
| `start` 前台不退出 | 面板启动按钮一直转圈/超时 | 后台化 + 日志重定向 |
| `port` 与真实监听不一致 | 绿灯变红或打开错误地址 | 对齐 config 与服务配置 |
| 缺少 `icons/{icon}.svg` | 图标裂图 | 补 SVG 或改 `icon` 名 |
| `id` 重复或未进 `order` | 覆盖/不显示 | 保证唯一并写入 `order` |
| `cwd` 指错目录 | start 失败 | 用相对 `board/` 的 `../apps/xxx` 或绝对路径 |

---

### 7. 现有注册一览

#### Applications

| name | id | port | cwd | 备注 |
|------|-----|------|-----|------|
| Resources | `resources` | 12007 | `../apps/resources` | 本机 CPU / GPU / 内存 / Windows 监控 |
| Notes | `notes_browser` | 12001 | `../apps/notes_browser` | FastAPI 本地进程 |
| TransHub | `transfer_hub` | 12002 | `../apps/transfer_hub` | FastAPI 本地进程 |
| LocalWebui | `webui` | 12003 | `../apps/webui` | Docker `open-webui` |
| Shell | `shell_window` | 12004 | `../apps/shell_window` | 本地进程 |
| MACC | `macc` | 12005 | `../apps/laboratory/macc` | 本地进程 |
| TP2V | `tp2v` | 12006 | `../apps/tp2v` | FastAPI；依赖 Sulphur3 ComfyUI |
| LiveAI | `live_ai` | 12008 | `../apps/live-ai` | 赛博小雅语音数字人；依赖已启动的聊天模型。Board 打开 HTTP 12008；手机语音需 HTTPS 12443 |
| Multica | `multica` | 12009 | `../apps/multica` | Docker Compose 自托管；前端 12009，后端本机 8080 |
| DevHub | `dev_hub` | 12010 | `../apps/dev_hub` | AI 开发任务面板：Idea / Kanban / Archive |

#### AI Models

| name | id | port | cwd | 备注 |
|------|-----|------|-----|------|
| Qwen4-35B | `qwen4-35b-a3b-fp8` | 8003 | `../models/Qwen4-35B-A3B-FP8` | Docker vLLM FP8；与 Qwen3.6 / Sulphur 互斥 |
| Qwen3.6-35B | `qwen36-35b-uncensored` | 8000 | `../models/Qwen3.6-35B-uncensored` | Docker vLLM；与 Sulphur / Qwen4 互斥 |
| Qwen3.5-9B | `qwen35-9b-uncensored` | 8002 | `../models/Qwen3.5-9B-uncensored` | Docker vLLM |
| Qwen Image | `qwen-image-uncensored` | 7860 | `../models/Qwen-Image-uncensored` | sd-server；与 Sulphur / Qwen Image Edit 互斥 |
| Qwen Image Edit | `qwen-image-edit-uncensored` | 7861 | `../models/Qwen-Image-Edit-uncensored` | sd-server Qwen-Image-Edit-2511 GGUF；与 Qwen Image / Sulphur 互斥 |
| Sulphur3 | `sulphur3-uncensored` | 8188 | `../models/Sulphur3-uncensored` | ComfyUI 进程；与 Qwen3.6 / Qwen4 / Qwen Image / Qwen Image Edit 互斥 |
