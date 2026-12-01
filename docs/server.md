# 部署自己的 Minecraft 服务端

以下步骤用于**全新世界**。默认服务端从 `2.1.2` 锁安装 **33 个 JAR**，使用 Minecraft **1.21.1**、NeoForge **21.1.267**；固定的容器镜像自带 Java 21。玩家用 Prism 导入 `2.1.3-bridging`（推荐）或 `2.1.2`。Bridging 和它新增的依赖都是客户端模组，服务端不用装。模板没有原服的世界、任务书、数据包、平衡调整或玩家设置；会生成新世界并使用模组默认配置。

## Docker Compose（Linux）

1. 准备 Docker 与 Compose v2、Python 3.11+、能访问上游模组和镜像站的网络。示例给容器 9 GiB 上限、Java 最多 6 GiB；主机还需要给操作系统留内存。
2. 克隆仓库后，在项目根目录执行：

   ```sh
   cp .env.example .env
   id -u
   id -g
   ```

3. 编辑 `.env`。若接受 [Minecraft EULA](https://aka.ms/MinecraftEULA)，设置 `MC_EULA=TRUE`。填写实际的非 root `MC_UID`、`MC_GID`，以及 `MC_WHITELIST`（逗号分隔的 Minecraft Java 用户名）。默认仅绑定回环地址；要允许局域网客户端访问，把 `MC_BIND_IP` 换成宿主机的 LAN 地址，并检查防火墙。不要公开 RCON 或管理端口。
4. 默认 `MC_DATA_DIR=./data` 时，从仓库根目录运行以下命令。如果要换目录，请用**仓库之外的绝对路径**，在 `.env` 和安装命令中填同一路径，并确保对应 UID/GID 能读写。Git 只自动忽略默认的 `./data`；不要把世界、日志和玩家数据放进仓库的其他目录。

   ```sh
   python3 tools/install_server_mods.py --data-dir ./data
   docker compose config --quiet
   docker compose up -d
   docker compose logs -f minecraft
   ```

5. 等待日志出现 `Done (...)! For help, type "help"`，再从白名单账号登录。若清单下载失败，先检查上游连接，不要用名称相似的 JAR 代替。安装器逐个校验长度和 SHA-256，发现已有同名文件不匹配时停止，不会覆盖它。

## TrueNAS SCALE（支持 YAML 的 Custom App）

1. 创建专用数据集，记下空目录的绝对路径，例如 `/mnt/YOUR_POOL/molly-mc/data`；给计划使用的容器 UID/GID 读写权限。绑定宿主机目录的 ACL 也要允许目录遍历。
2. 在能访问该数据集的 Python 3.11+ 机器上（例如通过受控挂载），把锁定模组安装到对应的数据目录。也可先在另一台机器的**空目录**运行 `python3 tools/install_server_mods.py --data-dir ./data`，再将生成的 `mods/` 完整复制到数据集。不要使用现有生产数据集进行首次测试。
3. 打开 Apps → **Install via YAML**（不同 SCALE 版本入口名称可能略有差异），创建一个新的 Custom App。复制 `compose.yaml`，把所有 `${变量:-默认值}` 替换为实际值或默认值：`volumes` 的 `source` 用绝对路径，`UID` / `GID` 用数据集授权的账号，`ports` 用自己的监听地址（例如 `"<NAS_LAN_IP>:25565:25565/tcp"`，须替换占位符），按需填写白名单。接受 EULA 后才把 `EULA` 改为 `"TRUE"`。不要假设 TrueNAS 会读本机仓库的 `.env`。
4. 部署，检查应用日志，再用白名单账号测试首次登录。仓库不配置公网转发、隧道或备份任务。

## 停服与维护

Docker Compose 用 `docker compose stop minecraft`；TrueNAS 用 Apps 界面。停服后再备份整个数据目录。升级前保留停服快照并在独立副本中测试：安装器不会移除旧 JAR，不能把它当作就地升级或降级工具，勿直接用旧版本打开已升级过的世界。
