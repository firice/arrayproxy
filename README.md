# arrayproxy

[![build](https://github.com/firice/arrayproxy/actions/workflows/ci.yml/badge.svg)](https://github.com/firice/arrayproxy/actions/workflows/ci.yml)
[![stars](https://img.shields.io/github/stars/firice/arrayproxy?style=flat-square&color=4f8cff&label=stars&v=1)](https://github.com/firice/arrayproxy/stargazers)
[![forks](https://img.shields.io/github/forks/firice/arrayproxy?style=flat-square&color=8b5cf6&label=forks&v=1)](https://github.com/firice/arrayproxy/forks)
[![issues](https://img.shields.io/github/issues/firice/arrayproxy?style=flat-square&label=issues&v=1)](https://github.com/firice/arrayproxy/issues)
[![last commit](https://img.shields.io/github/last-commit/firice/arrayproxy?style=flat-square&label=last%20commit&v=1)](https://github.com/firice/arrayproxy/commits)
[![license](https://img.shields.io/github/license/firice/arrayproxy?style=flat-square&color=34d399)](LICENSE)
[![image](https://img.shields.io/badge/ghcr.io-image-4f8cff?style=flat-square&logo=docker&logoColor=white)](https://github.com/firice/arrayproxy/pkgs/container/arrayproxy)
[![platform](https://img.shields.io/badge/platform-amd64%20%7C%20arm64-lightgrey?style=flat-square)](https://github.com/firice/arrayproxy/pkgs/container/arrayproxy)
[![python](https://img.shields.io/badge/python-3.11%2B-3776ab?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![deps](https://img.shields.io/badge/dependencies-none-34d399?style=flat-square)](pyproject.toml)
[![telemetry](https://img.shields.io/badge/telemetry-none-34d399?style=flat-square)](https://github.com/firice/arrayproxy#注意)
[![linux.do](https://img.shields.io/badge/community-linux.do-0f172a?style=flat-square)](https://linux.do)

把 SSL VPN 隧道变成普通的 HTTP / SOCKS5 代理端口。浏览器、终端、CI 直接就能用。

纯 Python 标准库实现，**不含任何遥测**：不采集设备信息，不回连，不上报。

![控制台](docs/dashboard-light.png)

## 用起来

```bash
cp .env.example .env      # 填 GW_HOST / GW_USER / GW_PASS
docker compose up -d
```

```bash
curl -x socks5h://127.0.0.1:1080 https://ifconfig.me    # SOCKS5
curl -x http://127.0.0.1:8080 https://ifconfig.me       # HTTP
```

控制台：<http://127.0.0.1:9090>

也可以直接拉打包好的镜像：

```bash
docker pull ghcr.io/firice/arrayproxy:latest
```

不用 Docker 也可以（Python 3.11+）：

```bash
GW_HOST=vpn.example.com GW_USER=me GW_PASS=secret python3 -m arrayproxy
```

## 跑起来是这样

对着本地起的模拟网关跑的完整流程：登录、建隧道、两个代理端口各发一次请求、再看一眼控制台接口。

![终端实测](docs/terminal.png)

## 配置

都在 `.env` 里，常用的几个：

| 变量 | 说明 |
| --- | --- |
| `GW_HOST` / `GW_PORT` | 网关地址与端口 |
| `GW_USER` / `GW_PASS` | 账号与密码 |
| `GW_PIN_SHA256` | 固定网关证书指纹，推荐开启 |
| `LISTEN_HOST` | 监听地址，默认 `127.0.0.1` |
| `SOCKS5_PORT` / `HTTP_PORT` | 代理端口，默认 `1080` / `8080` |
| `UI_PORT` / `UI_TOKEN` | 控制台端口与访问口令 |

完整列表见 `.env.example`。

## 特点

- 只用标准库，装完就能跑；
- 单连接复用多路流，断线自动重连；
- 控制台自带浅色/深色主题，不加载任何外部资源；
- 容器非 root、只读根文件系统、丢弃全部能力；
- 镜像跟着 `main` 走，`latest` 始终是最新提交，不需要等版本发布。

![深色主题](docs/dashboard-dark.png)

## 注意

- 默认只监听 `127.0.0.1`。要放到网络上用，请在前面加一层带认证的反向代理；
- 只代理 TCP，不接管系统流量、不改 DNS、不绕过网关侧的访问策略；
- 只用于访问你本人被授权访问的网络，请遵守所在组织的政策与当地法律。

本项目是独立编写的客户端，与任何设备或软件厂商均无隶属、赞助或背书关系；仓库中不包含、不调用、也不分发任何厂商的代码、二进制或商业机密。文中出现的商标归各自所有者所有。

## 开发

```bash
make lint      # ruff
make run       # 本地启动
make rename OWNER=你的GitHub用户名   # fork 后改成你自己的账号
```

## 致谢

感谢 [LINUX DO](https://linux.do) 社区 —— 项目的想法、测试和反馈都来自那里的讨论。

## Star 曲线

<a href="https://www.star-history.com/#firice/arrayproxy&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=firice/arrayproxy&type=Date&theme=dark">
    <img src="https://api.star-history.com/svg?repos=firice/arrayproxy&type=Date" alt="arrayproxy 的 Star 数量变化">
  </picture>
</a>

## 许可

MITNC-1.1（MIT + No Capture），见 `LICENSE`。这是源码可用条款，不属于 OSI 开源许可证。
