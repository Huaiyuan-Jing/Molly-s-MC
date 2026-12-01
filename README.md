# Molly's MC · Spore Industrial Survival

Minecraft **1.21.1** / NeoForge **21.1.267** / Java **21** 的整合包。这里提供 Prism 客户端下载、可复现的打包流程，以及用于新建服务端的 Docker Compose / TrueNAS 模板。

## 玩家：安装整合包

1. 到 [最新 Release](https://github.com/Huaiyuan-Jing/Molly-s-MC/releases/latest) 下载 `spore-industrial-survival-2.1.3-bridging-prism.mrpack`。
2. 在 **Prism Launcher → 添加实例 → 导入** 中选择 `.mrpack`，将实例的 Java 运行时设为 **Java 21**。清单含 CurseForge、FTB 等站点，Prism 可能要求确认第三方下载；请核实文件来自上面的 Release 后再确认。
3. 从游戏主菜单进入「多人游戏」，使用服主提供的地址。推荐客户端 `2.1.3-bridging` 对应 `2.1.2` 服务端，无需给服务端额外安装 Bridging。

所有 `.mrpack` 只包含模组下载清单，不捆绑 JAR。下载有问题时先确认能访问 Modrinth、CurseForge 和 FTB，而不是换成版本相近的模组。[历史版本和 v1 手动依赖](docs/releases.md) · [全部 GitHub Releases](https://github.com/Huaiyuan-Jing/Molly-s-MC/releases)

如需校验，从同一 Release 下载 `SHA256SUMS`，与 `.mrpack` 放在同一目录。在 Linux 上运行 `sha256sum -c --ignore-missing SHA256SUMS`；在 Windows PowerShell 上用 `Get-FileHash <文件名> -Algorithm SHA256` 与清单比对。

## 服主：部署自己的服务器

看 [Docker Compose / TrueNAS 部署步骤](docs/server.md)。模板默认仅监听本机，启用正版认证和白名单。它会新建世界，不包含原服配置或存档。

## 维护者：打包与命名

只需 Python 3.11+，无需下载 JAR 或依赖上一个 `.mrpack`。从仓库根目录运行：

```sh
python3 tools/pack.py 2.1.3-bridging
python3 tools/pack.py 1.0.0 --variant manual
python3 -m unittest discover -s tests -v
```

- `packs/<版本>.lock.json` 固定上游 URL、安装侧、大小和哈希。客户端打包排除服务端专用模组；服务端安装排除客户端专用模组。
- 发行文件命名为 `spore-industrial-survival-<版本>-<变体>.mrpack`。默认变体是 `prism`；只有历史 `1.0.0` 支持 `manual`，需要额外装两项依赖。构建默认输出到 `dist/`，可通过 `--output-dir` 修改。
- 同样的锁和工具链重复构建会得到相同 ZIP；历史制品则保留原文件字节，重建清单相同但 ZIP 哈希可以不同。不要用新构建覆盖已发布的历史制品。
- GitHub Release 用 `v<版本>` 标签，并上传 `.mrpack` 和 `SHA256SUMS`；生成的包不提交到 Git。
