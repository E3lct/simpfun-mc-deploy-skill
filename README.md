# Simpfun (简幻欢) Minecraft 整合包开服部署 Skill

一个给 **AI Agent**（Antigravity / Claude Code / Cursor / Trae 等）使用的标准化 Skill 仓库。  
把本仓库链接发给你的 AI Agent，它就能一步步带你完成：**整合包分析 → 简幻欢选型与建服 → SFTP 自动打包上传 → 自动写 `start.sh` → 开机排错**。

---

## 快速开始（使用方法）

将下面这段话直接发送给支持联网与终端执行的 AI Agent，即可按流程引导完成开服：

```text
请先阅读这个 GitHub 仓库的 SKILL.md：https://github.com/E3lct/simpfun-mc-deploy-skill
然后严格按照里面的步骤，带我把我想玩的 Minecraft 整合包部署到简幻欢服务器上。
```

---

## 完整流程一览

1. **告诉 AI 你想玩的整合包**（发 B 站/整合包链接，或直接给已下载好的本地服务端路径）以及**联机人数、预算**。
2. **按图在简幻欢新建实例**，到「选择实例规格」时选「所有分区」并截图发给 AI，让 AI 帮你挑最合适的规格：

| 步骤 | 路径 | 截图参考 |
|---|---|---|
| 1 | 控制台 → 新建实例 → **基础镜像** | ![选择镜像类型](assets/01-image-type.png) |
| 2 | 选择实例类别 → **自定义-需有开服经验** | ![选择实例类别](assets/02-instance-category.png) |
| 3 | 选择实例服务端 → **Java** | ![选择实例服务端](assets/03-server-runtime.png) |
| 4 | 选择实例版本 → **Java多版本镜像（8\|11\|17\|19\|21\|25）** | ![选择实例版本](assets/04-java-version.png) |
| 5 | 选择分区 → **所有分区** | ![选择分区](assets/05-select-region.png) |
| 6 | 截图有货规格给 AI 选型 → 确认创建 | ![选择实例规格](assets/06-select-spec.jpg) |

3. **复制 SFTP 信息给 AI**：创建实例后进入 **管理 → SFTP 文件管理服务器**，把 IP、端口、用户名、密码发给 AI。
4. **AI 自动打包上传并配置 `start.sh`**（使用 `scripts/deploy_sftp.py`）：
   - 自动剔除 Windows `运行环境` / `.bat` 瘦身打包；
   - SFTP 上传并校验文件大小；
   - 写入 `start.sh`（首次开机自动解压并删除压缩包、自动适配 `SERVER_PORT`、自动分配内存并用对应 Java 版本启动）。
5. **点启动开玩**，并记得在面板**重置 SFTP 密码**；平时关服在控制台输入 `stop`。

---

## 仓库结构

```text
simpfun-mc-deploy-skill/
├── SKILL.md                  # 给 AI Agent 阅读的标准流程与决策规范
├── README.md                 # 人类可读说明与图文步骤
├── LICENSE                   # MIT 开源协议
├── scripts/
│   ├── deploy_sftp.py        # 通用瘦身打包 + SFTP 上传 + 自动生成 start.sh 脚本
│   └── fetch_logs.py         # SFTP 自动拉取日志、崩溃报告与配置用于开机排错
└── assets/                   # 简幻欢 v4 新建实例分步截图
```

## 简幻欢文档与 AI 读取入口

`SKILL.md` 已内置以下文档入口，遇到任何简幻欢平台规则、计费、线路、镜像变量等问题，AI 会自动按索引联网查阅：

| 地址 | 内容 |
|---|---|
| `https://legacy.simpdoc.top/llms.txt` | 简幻欢社区维基全站文档索引（AI 优先读取） |
| `https://legacy.simpdoc.top/llms.mdx/docs/**.md` | 单页 Markdown 文档（按索引精准读取） |
| `https://legacy.simpdoc.top/llms.mdx/docs/***/llms-full.txt` | 特定目录内容合集 |
| `https://legacy.simpdoc.top/llms-full.txt` | 全站内容合集 |
| `https://www.yuque.com/simpfun/sfe/main` | 简幻欢官方文档总目录（语雀） |
| `https://www.yuque.com/simpfun/sfe/startup` | 简幻欢官方 `start.sh` 启动变量说明 |
| `https://tpmd.simpdoc.top/` | 简幻欢第三方镜像文档 |

---

## 依赖与前置条件

- `scripts/deploy_sftp.py` 需要 Python 3 与 `paramiko`（`pip install paramiko`）。

---

## 免责声明与许可说明

### 1. 非官方声明
本项目为个人整理的开源部署指南与辅助脚本，与 **简幻欢（Simpfun）**、**Mojang Studios / Microsoft** 及任何 Minecraft 整合包作者均无官方关联、合作或背书关系。

### 2. 安全与隐私提醒（重要）
- 若使用自动化 SFTP 上传流程，向 AI Agent 发送 SFTP 账号与密码会导致凭据出现在聊天记录或模型服务端日志中。
- **强烈建议部署完成后立即前往简幻欢控制台重置 SFTP 密码**。如对凭据安全敏感，请让 AI 仅在本地生成压缩包和 `start.sh`，再由本人通过 WinSCP / FileZilla 手动上传。

### 3. 费用、数据与稳定性免责
- **计费与规格**：简幻欢的实例价格、余量、硬盘超额计费、线路流量及保活销毁规则均以官方控制台实时页面为准。AI 给出的规格建议仅供参考，因选型、开机或超额产生的积分消耗与费用由使用者自行承担。
- **数据与存档**：脚本在部署与首次开机时会解压覆盖同名文件、自动删除上传的压缩包并修改 `start.sh` 与 `server.properties`。在已有存档的实例上操作前请**务必提前备份**。因误操作、强制终止进程、模组冲突或第三方环境变更导致的数据丢失、坏档或服务异常，本项目作者不承担任何责任。

### 4. 内容版权与合规
- 本仓库**不包含**任何 Minecraft 本体、整合包、模组或服务端核心文件。请务必从原作者官方渠道获取整合包并遵守其用户协议与开源/分发许可。
- `assets/` 中的控制台截图仅用于教学路径演示，界面版权归简幻欢平台所有，实际界面可能随平台版本迭代而变化。

### 5. 开源协议与第三方引用
- 本仓库脚本与原创说明采用 [MIT License](LICENSE) 开源（按“现状”提供，不附带任何明示或暗示担保）。
- 涉及简幻欢平台命名、计费、镜像变量的说明参考自「[简幻欢社区维基](https://legacy.simpdoc.top/)」，其内容采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh) 许可协议，转载或衍生须保留署名且不得用于商业目的。

