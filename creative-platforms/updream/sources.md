# UPDream 官方来源与核验记录

> 核验日期：2026-11-28 ｜ 状态：`verified`（至少 1 条官方来源已实际读取）
> 仅登记本次实际读取的官方页面、官方 CLI 资料与官方公开 API；第三方教程只用于定位线索，不作确定性依据。

## 1. 已实际读取并核验

| 资料 | URL | 核验内容 | 结论 |
|---|---|---|---|
| UPDream 官网首页 | <https://www.updream.cn/> | `<meta name="description">`：哔哩哔哩自研、面向 B 站 UP 主的 AI 视频创作产品；页面主体为 SPA | 已验证（产品定位） |
| Updream CLI 使用教程 | <https://www.bilibili.com/aka/cli/> | TypeScript 版 0.2.0；安装与升级；API Key（`sk-`、灰度、最多 10 个）；命令一览；生成参数；Codex/Claude Code 接入；错误码；常见问题 | 已验证 |
| Updream CLI 官方 Agent Skill | <https://boss.hdslb.com/updream/cli/0.2.0/updream-cli-skill.zip> | `updream-cli/SKILL.md`：项目/画布/节点/连线命令；五类生成参数；默认值补齐；幂等键；错误码；第一期不支持项 | 已验证 |
| 技能广场公开目录 API | <https://www.updream.cn/api/skills/community> | 只读 JSON：`total=180`、`page_size=50`；技能名称与简介，含剧本转分镜、分镜光影、图片提示词反推等 | 已验证 |
| 技能详情公开 API（示例） | <https://www.updream.cn/api/skills/community/script-planning-optimizer-i2> | 技能详情、作者、`plugin_summary.manifest_status=valid` 等字段 | 已验证 |

## 2. 官方 CLI 已确认的关键事实

| 事项 | 结论 |
|---|---|
| 定位 | `updream` 是 UPDream 后端 REST API 的命令行封装，输出稳定 JSON `updream.cli/v1` |
| 认证 | 只用网页创建的 `sk-` API Key；灰度；每账号最多 10 个；生成消耗积分 |
| 节点类型 | `image` / `video` / `text` / `audio` / `group`（group 带 `child_node_ids`） |
| 连线 | `connection list/add/remove/update`；`--reference false` 保留连线但不注入上游素材 |
| 图片参数 | `ratio`、`image_resolution`、`image_quality`、`num_images`、`reference_images` |
| 视频参数 | `duration`、`resolution`、`aspect_ratio`、`generate_type`、`image`（首帧）、`last_image`、`ref_images` |
| TTS | `--prompt` 为合成文本，另有 `voice_id`、`speed` |
| 音乐 | `lyrics`、`is_instrumental`；结果写回 `audio` 节点 |
| 默认值 | 未传的图片/视频参数按模型 `default_*` 补齐；不校验，非法值由服务端报 `INVALID_ARGUMENT` |
| 第一期不支持 | `task cancel`、group 创建/编辑、图片/视频高级处理（局部重绘/扩图/超分/编辑）、素材历史版本下载 |
| 网页刷新 | CLI 写入不会推送到已打开的画布网页，需手动刷新 |

## 3. 已知存在但本次未核验

| 事项 | 状态 | 原因 |
|---|---|---|
| 网页生成界面的字段名、DOM、选项标签 | 未核验 | 官方只公开 CLI 请求字段，未公开 UI 契约 |
| 网页端 Agent、3D 预演、智能剪辑 | 未核验 | 第三方教程与前端资源提及；本次未取得官方功能文档 |
| 全量模型目录与逐模型枚举 | 未核验 | `model list` / `model get` 需账号鉴权；只看到官方示例键 `gpt-image-2`、`b-pro` |
| 项目/画布文件的导入导出格式 | `unknown` | 官方未公开；不假设存在 |
| 独立 REST API（CLI 之外） | `unknown` | 未核验到公开文档与第三方鉴权范围 |
| `.upskill` 打包、桌面插件、WebMCP 正式规范 | 未核验 | 仅从前端资源/第三方描述看到线索 |
| 积分价格、会员等级、模型开放范围 | `unknown` | 需登录账号，本次未读取 |
| `cli.updream.ai` 域名 | 未核验 | 前端设置页出现过 `https://cli.updream.ai/api/v1`，本次访问返回 502；官方 CLI 文档默认 `https://www.updream.cn/api`，以后者为准并记录差异 |

## 4. 未采用的来源

- 第三方教程、博客、视频、公众号文章：只用于定位功能线索，不引用为确定性事实。
- 前端静态 JS 中的文案与接口名：只用于交叉核对，不单独作为官方契约。
- 搜索引擎摘要：只用于找入口，不引用为事实。
- 营销表述（如「一键成片」「爆款」）：只说明产品定位，不据此推断产能或质量。

## 5. 维护约定

1. 官方后续公开网页字段、项目文件格式、独立 REST 文档或模型目录时，更新 `capability_map.json` 与 `workflow_mapping.json`，并复核能力等级是否仍为 L2。
2. 每次更新同步 `version_verified`，并运行 `python tools/verify.py --filter 平台`。
3. 新增来源必须写「读了什么」；只有官方且实际读取的条目才标 `official: true` + `verified: true`。
4. 不把 API Key、账号信息、积分截图或请求日志写入本目录或仓库。
