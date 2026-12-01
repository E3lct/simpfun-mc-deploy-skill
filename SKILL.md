---
name: simpfun-mc-deploy
description: 引导并自动完成 Minecraft 整合包在简幻欢（Simpfun / SFE）服务器上的选型、建服、瘦身打包、SFTP 上传、start.sh 配置与启动排错全流程。当用户想在简幻欢开 Minecraft 整合包服务器、挑选实例规格或上传部署服务端时使用。
---

# 简幻欢（Simpfun）Minecraft 整合包一键开服与部署指南

本技能指导 AI Agent 一步步带领用户完成：**整合包分析 → 简幻欢实例选型与创建 → 获取 SFTP 信息 → 本地瘦身打包并 SFTP 上传 → 自动编写 `start.sh` → 开服与排错**。

> **安全与免责提醒**：
> - **凭据安全**：在向用户索取 SFTP 账号密码前，必须明确告知风险，提供「本地打包 + 手动 WinSCP 上传」作为备选方案，并在部署完成后提醒用户立即在面板重置 SFTP 密码。
> - **数据备份**：若目标实例已有旧存档或现有文件，执行覆盖解压或修改 `start.sh` / `server.properties` 前必须先提醒用户备份。
> - **合规原则**：仅引导用户使用其自行获取的合法整合包服务端，不协助绕过平台计费、访问控制或版权限制。

---

## 简幻欢文档与 AI 联网读取入口（遇到平台问题必读）

遇到任何简幻欢（SFE）平台相关问题（实例命名、CPU 分级、计费/保活、超额硬盘、线路切换、镜像变量、SFTP、备份还原等），**不要凭记忆猜测**，优先按以下入口联网读取文档：

| 入口地址 | 说明 | 使用方式 |
|---|---|---|
| `https://legacy.simpdoc.top/llms.txt` | 简幻欢社区维基全站文档索引 | **首选**：先读索引定位相关页面 |
| `https://legacy.simpdoc.top/llms.mdx/docs/**.md` | 单页 Markdown 文档 | 根据索引按需抓取具体页面 |
| `https://legacy.simpdoc.top/llms.mdx/docs/***/llms-full.txt` | 特定目录内容合集 | 查阅某一主题目录全部文档 |
| `https://legacy.simpdoc.top/llms-full.txt` | 全站内容合集 | 体积较大，仅在需要全量检索时使用 |
| `https://www.yuque.com/simpfun/sfe/main` | 简幻欢官方文档总目录（语雀） | 核对官方规则、公告与平台说明 |
| `https://www.yuque.com/simpfun/sfe/startup` | 官方启动变量与 `start.sh` 说明 | 核对镜像内置变量与启动脚本规范 |
| `https://tpmd.simpdoc.top/` | 第三方镜像文档 | 使用第三方镜像时查阅 |

> 引用或转述简幻欢社区维基内容时，须注明来源「简幻欢社区维基」（CC BY-NC-SA 4.0），重要操作以简幻欢官方控制台实际界面为准。

---

## 阶段一：需求摸底与整合包分析

**不要直接猜测规格**，先向用户确认以下信息（如果用户已经给出部分信息，只追问缺失项）：

1. **想玩什么整合包？**
   - 如果用户给了 B 站 / YouTube / 百科 / 整合包发布页链接，主动联网分析：
     - Minecraft 版本（如 1.20.1 / 1.21.1）与加载器（Fabric / Forge / NeoForge）
     - 所需 **Java 版本**（1.16.5→Java 8/11，1.18–1.20.4→Java 17，1.20.5+→Java 21）
     - 模组体量（轻量 / 中型 / 大型如 Cobblemon 全图鉴、ATM、机械动力大型包等）
2. **联机人数与预算倾向？**
   - 平时几个人同时在线？预算偏省积分还是优先流畅？
3. **服务端包下载好了吗？本地路径在哪里？**
   - 如果已经下载好：读取本地服务端目录，检查：
     - `README*` / `服务端信息*` / `启动服务器.sh` / `start.sh` / `variables.txt`：确认**真实版本号、所需 Java 版本、核心启动文件**（例如是否必须启动 `server.jar` 而非 `minecraft-server.jar`，或是 Forge/NeoForge 的 `@libraries/.../unix_args.txt`）。
     - **版本一致性核对**：如果用户口头说的整合包版本与本地服务端目录内说明不一致（例如想玩 6.0 但下成 5.9 Beta），**必须立刻指出**，提醒所有玩家客户端与服务端版本必须完全一致。
     - 检查各子目录体积，识别可剔除的 Windows 冗余文件（如自带的 Windows Java `运行环境` / `jre` / `jdk` 目录和 `.bat` 文件）。
   - 如果还没下载好：先指导用户去整合包作者发布页下载**与客户端版本号完全一致的服务端包**并解压到本地目录。

---

## 阶段二：引导在简幻欢新建实例并挑选规格

引导用户在简幻欢控制台（v4）按以下路径操作（可结合 `assets/` 中的截图说明）：

1. **控制台 → 新建实例 → 选择镜像类型**：选 **`基础镜像`**（见 `assets/01-image-type.png`）
2. **选择实例类别**：选 **`自定义-需有开服经验`**（见 `assets/02-instance-category.png`）
3. **选择实例服务端**：选 **`Java`**（Java镜像）（见 `assets/03-server-runtime.png`）
4. **选择实例版本**：选 **`Java多版本镜像`**（内置 `8|11|17|19|21|25` 多版本，见 `assets/04-java-version.png`）
5. **选择分区**：下拉框选 **`所有分区`**（见 `assets/05-select-region.png`），然后让用户**把当前有货的规格页面截图发给你**（类似 `assets/06-select-spec.jpg`）。

### 规格选型原则（必须结合用户截图里的实时余量判断）

简幻欢实例命名格式：`[CPU级别.CPU厂商.配置.系统]`（如 `A.I.L.L`、`S.I.L.L`），CPU 级别从高到低大致为 `S+ > S > A > B++ > B+ > C+`，`I`=Intel，`A`=AMD，`L`=Linux（来源：简幻欢社区维基）。

- **第一优先级：CPU 单核级别**（Minecraft 服务端极度吃单核，大型整合包 4 人跑图选低级多核容易 `Can't keep up` 掉 TPS）。
- **第二优先级：内存**（按整合包体量与人数评估；大型 1.21.1 整合包 3–5 人建议 16G 档，中型 8G–12G，轻量 4G–8G）。
- **第三优先级：硬盘与流量**：
  - 大型整合包本体 + 存档容易突破 16G，优先选 **≥20GB 硬盘**（简幻欢超额硬盘按 1 积分/GB/天 计费，来源：简幻欢社区维基）。
  - 若流量紧张，提醒用户建服后可在管理页将默认**精品线路**更换为**普通线路（流量×3）**。
- **避坑提醒**：
  - 跳过标注「已满」的规格；
  - 劝退「高核大内存但 CPU 仅 `B+`/`C+`」的档位（小人数 MC 吃不到多核与 24G+ 内存，白花积分）。
- 给出 **2 个明确推荐**（性价比首选 + 性能拉满备选），让用户点「确认信息并创建」。

---

## 阶段三：获取 SFTP 连接信息

实例创建完成后，引导用户到简幻欢面板：
> **管理 → SFTP 文件管理服务器**

让用户复制发送 4 项信息（并**主动提示安全风险**：密码留在聊天记录里有风险，部署完成后务必到面板重置 SFTP 密码）：
- `服务器IP`（如 `sfe4-connect.simpfun.cn`）
- `服务器端口`（如 `2097`）
- `用户名`
- `密码`

> 如果用户不愿在聊天中发送密码，改为 **本地打包方案**：在本地生成瘦身后的 `.zip` 和 `start.sh`，让用户用 WinSCP / FileZilla 自行拖入服务器根目录。

---

## 阶段四：瘦身打包、SFTP 上传与自动写入 `start.sh`

拿到 SFTP 信息后，先连接远端检查根目录现有的 `start.sh`（确认内置的 `openjdk8/11/17/19/21/25` 路径变量与 `maxmem` 变量）。

优先使用本仓库自带的通用部署脚本 `scripts/deploy_sftp.py`（依赖 Python 3 与 `paramiko`，若未安装先执行 `pip install paramiko`）：

```bash
python scripts/deploy_sftp.py \
  --local-dir "<本地服务端目录>" \
  --host "<SFTP主机>" \
  --port <SFTP端口> \
  --user "<SFTP用户名>" \
  --password "<SFTP密码>" \
  --java 21
```

> 可省略 `--jar` / `--unix-args`：脚本会自动识别 **Forge / NeoForge 1.18+（`@libraries/.../unix_args.txt`）** 以及 **Fabric / Quilt / Paper / Purpur（`server.jar`、`fabric-server-launch.jar` 等）**；需要指定时再传入 `--jar` 或 `--unix-args`。

脚本会自动完成以下工作：
1. **自动识别启动方式**：检测 Forge/NeoForge 1.18+ `unix_args.txt` 或常见服务端启动 `.jar`（自动避开 `minecraft-server.jar`）。
2. **瘦身打包**：自动排除 Windows 运行环境（`运行环境`、`jre`、`jdk`）与 `.bat` 文件，打包成临时 `.zip`（不修改用户原目录，不嵌套多余外层文件夹）。
3. **SFTP 上传并校验体积**：大窗口高吞吐上传至服务器根目录，并比对远端字节数确保完整。
4. **自动生成 LF 换行的 `start.sh`（权限 `755`）**：
   - 保留简幻欢原版 `openjdk*` 与 `maxmem=$((SERVER_MEMORY - 1000))` 变量；
   - 首次启动自动检测 `.zip` → 优先用 `unzip`（无 `unzip` 则自动回退 JDK 自带 `jar xf`）解压 → 解压成功后立即 `rm -f` 删除压缩包省硬盘；
   - 自动将容器环境变量 `SERVER_PORT` 同步写入 `server.properties` 的 `server-port=`；
   - 使用指定 Java 版本、`-Xmx${maxmem}M` 与 G1GC 参数启动服务端。

> **特殊情况处理**：
> - 若整合包由 ServerPackCreator（SPC）打包并自带 `variables.txt` 且包含特殊启动逻辑，请结合 `variables.txt` 核对 JVM 参数。
> - 务必确保 `eula.txt` 中为 `eula=true`。

---

## 阶段五：开机验证、排错与收尾提醒

> **顺序原则**：**先完成开机验证、排错并确认玩家能正常进服，最后一步再让用户重置 SFTP 密码**。这样可以避免开服期需要远程拉日志/改脚本时密码已失效；密码重置后（日常运行期）若再报错，优先走免密排错（用户贴控制台日志）。

### 1. 开机与验证
1. 引导用户回到简幻欢控制台点击 **启动**。
2. 等待自动解压 + 首次世界生成（大型整合包可能需要 1–5 分钟，控制台出现 `Done` 或模组加载完毕即可尝试进服）。

### 2. 双轨排错方式
- **方式 A（部署期、尚未重置 SFTP 密码）**：直接运行 `scripts/fetch_logs.py` 自动拉取远端 `start.sh`、`server.properties`、`eula.txt`、`logs/latest.log` 末尾及最新 `crash-reports/`，无需用户手动翻日志：
  ```bash
  python scripts/fetch_logs.py \
    --host "<SFTP主机>" --port <SFTP端口> \
    --user "<SFTP用户名>" --password "<SFTP密码>" --tail 120
  ```
- **方式 B（已重置密码 / 用户未提供 SFTP）**：让用户直接复制控制台最后 50–100 行报错，或在面板文件管理中打开 `logs/latest.log` / `crash-reports/` 粘贴关键报错。

### 3. 常见报错对照与修复

| 报错特征 / 现象 | 常见原因 | 修复动作 |
|---|---|---|
| `\r: command not found` / `bad interpreter` | `start.sh` 使用了 Windows CRLF 换行 | 转为 Unix LF 换行重新上传并 `chmod 755` |
| `UnsupportedClassVersionError` / `class file version 65.0` | Java 版本不匹配（如 MC 1.21.1 误用 Java 17） | `start.sh` 改用对应 `${openjdk21}`（或 17/8） |
| `no main manifest attribute` / 找不到模组启动 | 启动了 `minecraft-server.jar` 而非加载器 jar | 改为 `server.jar` / `fabric-server-launch.jar`，或 Forge/NeoForge 改用 `@libraries/.../unix_args.txt` |
| `You need to agree to the EULA` | `eula.txt` 为 `false` 或缺失 | 写入 `eula=true` |
| `Failed to bind to port` / 进服提示连接超时 | `server.properties` 端口与面板分配端口不一致 | 核对控制台分配端口，手动写入 `server-port=` |
| 进服提示 `Incompatible` / `Mod mismatch` | 客户端与服务端版本或分支不一致 | 核对双方整合包版本号与变体分支，统一版本 |
| `OutOfMemoryError` / 容器被 OOM Kill | `-Xmx` 设置过大超实例上限，或实例内存不足 | 确保 `-Xmx` ≤ `实例内存 - 1G`，仍不足则升级实例内存 |
| 首次开机出现 1 次 `Can't keep up!` | 首次建世界 / 注册大量实体配置的正常现象 | 观察 1 分钟；仅在**持续刷屏**掉 TPS 时考虑升 CPU 级别或调低 `simulation-distance` |

### 4. 确认可正常进服后的收尾提醒（3 条）
1. **安全（此时再改密码）**：确认服务器启动且玩家成功进服后，立即前往简幻欢面板 **重置 SFTP 密码**。
2. **关服规范**：每次关服务必在控制台输入 `stop`，切勿直接强杀进程，避免坏档。
3. **计费保活**：简幻欢按天扣费，当日不开服不扣积分；连续 7 天未启动自动销毁（保留 60 天备份）。
