# Home Board

PERSONAL DASHBOARD：**Applications** 管理子应用，**AI Models** 管理模型服务（启动 / 停止 / 状态）。本机资源详情在独立应用 **Resources**（`:12007`）中查看，首页只显示图标。

更完整的说明（含 **如何添加子应用 / 模型**、`service.sh` 契约、图标与配置字段）见 [docs/README.md](docs/README.md)。

## 快速开始

```bash
cd ~/workdir/workboard/board
chmod +x run.sh service.sh
./service.sh start          # 后台启动，监听 12000
./service.sh status
./service.sh stop
```

前台调试：

```bash
./run.sh
```

浏览器访问：`http://<本机IP>:12000`（局域网 `192.168.x.x` 或 Tailscale `100.x.x.x`）。

## 配置 `config.json`

| 字段 | 说明 |
|------|------|
| `host` / `port` | Home Board 监听地址，默认 `0.0.0.0:12000` |
| `apps[]` / `order` | Applications 注册表与显示顺序 |
| `models[]` / `models_order` | AI Models 注册表与显示顺序 |
| `*.id` / `*.name` / `*.icon` | 唯一 ID、显示名、图标（`static/icons/{icon}.svg`） |
| `*.port` | HTTP 端口（「打开」时拼到当前访问主机名） |
| `*.cwd` | 工作目录（相对 board/ 或绝对路径） |
| `*.service_script` | 支持 `start\|stop\|status` 的脚本 |
| `*.health_path` | HTTP 探活路径，默认 `/` |

默认 Applications：Resources / Notes / TransHub / LocalWebui / Shell / MACC / TP2V / LiveAI / Multica / DevHub。

默认 AI Models：Qwen4-35B (`:8003`) / Qwen3.6-35B (`:8000`) / Qwen3.5-9B (`:8002`) / Qwen Image (`:7860`) / Qwen Image Edit (`:7861`) / Sulphur3 (`:8188`)。

## Resources 应用

资源监控已拆到 [`../apps/resources`](../apps/resources)，监听 **12007**。首页 Applications 中的 Resources 图标可启动 / 打开该面板：CPU、GPU/散热、内存、Windows 主机状态与进程表。Windows 目标写在 `apps/resources/config.json`。

## 状态灯

- **绿**：服务脚本报运行中，且本机 HTTP 探活成功
- **灰**：已停止
- **红**：运行中但探活失败，或启动失败等异常

## 依赖

- Python 3.10+
- 子应用 / 模型各自的 `service.sh`（LocalWebui 与 vLLM 模型需本机 Docker）
