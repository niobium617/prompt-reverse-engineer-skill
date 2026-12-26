# UPDream 平台规则

> 核验日期：2026-11-28 ｜ 状态：`verified` ｜ 本 Skill 能力等级：L2（配置适配）
> UPDream 是哔哩哔哩自研的 AI 视频创作产品，面向 B 站 UP 主。官方来源与未核验边界见 [sources.md](sources.md)。

## 1. 平台定位（官方已确认）

UPDream 以**项目 + 无限画布**组织创作：

- **项目**：生成的归属单位；所有生成任务都必须属于某个项目；
- **画布**：承载节点与连线，节点类型为 `image` / `video` / `text` / `audio` / `group`；
- **节点**：保存 Prompt、模型、生成参数与结果；`group` 节点带 `child_node_ids`；
- **连线**：表达节点间关系；默认把上游素材注入下游，也可只保留关系而不注入（`--reference false`）。

官方能力覆盖五类生成：

| 类型 | 官方生成命令 | 已核验参数 |
|---|---|---|
| 图片 | `generate image` | `ratio`、`image_resolution`、`image_quality`、`num_images`、`reference_images` |
| 视频 | `generate video` | `duration`、`resolution`、`aspect_ratio`、`generate_type`、`image`（首帧）、`last_image`、`ref_images` |
| 文本 | `generate text` | 写入文本节点或只返回任务结果 |
| 语音（TTS） | `generate audio` | `voice_id`、`speed`；`--prompt` 即合成文本 |
| 音乐 | `generate music` | `lyrics`、`is_instrumental`；结果写回音频节点 |

另有任务查询/等待（`task get` / `task wait`）、素材上传/下载/分片、模型查询（`model list` / `model get`）。任务查询只读轮询，**不取消任务**。

## 2. 官方 CLI 与账号边界

官方 CLI（`updream-cli` 0.2.0，TypeScript 版）是 UPDream 后端 REST API 的命令行封装：

- 输出稳定 JSON，成功与失败都写 stdout，schema 为 `updream.cli/v1`；
- 官方文档明确面向 Codex、Claude Code 等 Agent；
- 认证只使用网页「设置 → API 密钥」创建的 `sk-` Key，灰度开放，每账号最多 10 个；
- 生成消耗积分；部分接口（API Key 管理、团队写操作、桌面客户端等）不允许用 API Key 调用。

**本 Skill 的边界**：

- 不安装 CLI、不执行 `updream` 命令、不调用 UPDream REST API；
- 不读取、不保存、不回显 API Key，不完成账号授权；
- 不查询积分、不发起生成、不创建/修改项目与画布；
- 官方 CLI 的自动化是**平台原生 L4 能力**，不计入本 Skill 能力。

> 官方 CLI 命令只作为**人工参考**写进本目录；本 Skill 的任何脚本都不拼接、不执行这些命令。

## 3. 能力边界（重要）

官方 CLI 文档公开了**请求字段**，但没有公开：

- 网页生成界面的字段名、DOM 结构与选项标签；
- 项目/画布文件的导入导出格式；
- 独立 REST API 文档（CLI 之外的第三方接入契约）；
- 网页端 Agent、3D 预演、智能剪辑的正式功能说明；
- 全量模型目录与逐模型可选值（`model list` / `model get` 需账号鉴权）。

因此本目录：

- `workflow_formats` 为空；
- `import_export` 标 `unknown`；
- `api.cloud` 标 `cli`，只表示「官方以 CLI 封装云 API」，不表示本 Skill 可调用；
- 节点级映射只登记到「画布节点 + 生成参数」层级，网页字段一律标「需人工确认」；
- **不生成**任何可导入的项目、画布或工作流文件。

UPDream 技能广场已有「图片提示词反推」「分镜提示词逆向」「剧本转分镜故事板」等平台原生技能。本项目的差异是模型无关的逆向/诊断/评分、IR 1.0、ComfyUI 兼容报告与离线基准；不声称替代或集成平台技能。若用户已在 UPDream 内，原生技能可能更直接。

## 4. 推荐创作流程映射

统一需求进入 UPDream 时，按「项目 → 画布 → 节点 → 生成」组织：

```
项目
  → 文本节点：剧本 / 角色锚点 / 分镜表
  → 图片节点：关键帧、角色参考、场景参考
  → 视频节点：首帧 / 尾帧 / 参考图 + 视频 Prompt
  → 音频节点：配音（TTS）或音乐
  → 连线：把参考素材接到下游（或只保留关系）
  → 任务查询：轮询结果，人工检查后决定是否重生成
```

分镜字段、网页输入框与角色锁定方式官方未公开；本 Skill 只给**分层内容与逐镜 Prompt**，具体填入位置标「需人工确认」。

## 5. 本 Skill 的使用规则

### 5.1 Prompt 落点

- **项目层**：题材、时长、画幅、目标受众、成片用途；
- **文本节点层**：一句话梗概、角色设定、分镜表、旁白/台词；
- **图片节点层**：主体、动作、场景、光影、色彩、构图、风格；参考图角色（人物/风格/构图）；
- **视频节点层**：在图片 Prompt 上补运动、运镜、时长意图，并写明首帧/尾帧/参考图接法；
- **音频节点层**：配音语气、语速、音色意图；音乐情绪、是否纯音乐、歌词；
- **连线层**：哪些素材作为参考注入、哪些只保留关系。

### 5.2 参数与选项

| 统一字段 | UPDream 落点 | 置信度 |
|---|---|---|
| 模型选择 | `--model` / 节点模型；可选值以 `model list` 为准 | 已验证（字段）／可选值需人工确认 |
| 图片画幅/分辨率/质量/张数 | `ratio` / `image_resolution` / `image_quality` / `num_images` | 已验证（字段）／枚举值需人工确认 |
| 视频时长/分辨率/画幅/生成类型 | `duration` / `resolution` / `aspect_ratio` / `generate_type` | 已验证（字段）／枚举值需人工确认 |
| 首帧/尾帧/参考图 | `image` / `last_image` / `ref_images` | 已验证（字段） |
| 图片参考图 | `reference_images` | 已验证（字段） |
| TTS 音色/语速 | `voice_id` / `speed` | 已验证（字段）／可选音色需人工确认 |
| 音乐歌词/纯音乐 | `lyrics` / `is_instrumental` | 已验证（字段） |
| 网页界面字段名 | 生成面板 | 需人工确认（官方未公开） |
| 积分价格/会员限制 | 账号内 | unknown |
| 项目/画布文件格式 | 未公开 | unknown |

不得把 `assets/templates/` 中的通用模型模板参数当成 UPDream 的界面字段；也不得把本 Skill 的 16 个模板模型等同于 UPDream 已上架模型。

### 5.3 输出要求

回答「UPDream 怎么对应」时，固定给出：

1. **项目与节点映射**：项目 → 文本节点 → 图片节点 → 视频节点 → 音频节点；
2. **逐节点 Prompt**：每个节点一段，可独立粘贴；
3. **素材接法**：首帧/尾帧/参考图分别放哪、连线是否注入；
4. **参数建议**：只写官方已列字段；枚举值说明「以 `model get` 为准」；
5. **不兼容项**：无法确认的网页字段、文件格式、API；
6. **降级方案**：CLI 不可用或字段不可见时，按网页人工流程操作；
7. **置信度标记**：已验证 / 未验证 / 需人工确认。

## 6. 不兼容与降级

| 情况 | 处理 |
|---|---|
| 用户要「用这个 Skill 自动在 UPDream 跑完整条片子」 | 明确拒绝：本 Skill 不做 L4；只给人工操作步骤与 Prompt |
| 用户要本 Skill 执行 `updream` 命令或填 API Key | 拒绝；说明 CLI 是平台原生能力，需用户自行安装与授权 |
| 用户要 UPDream 项目/画布文件 | 官方未公开格式；无法提供，改为节点与参数说明 |
| 用户要独立 REST API 接入方式 | 未核验到 CLI 之外的公开 REST 文档；不提供臆造端点 |
| 用户要精确网页字段名或选项值 | 标「需人工确认」，以账号内界面与 `model get` 为准 |
| 生成失败、积分不足、版本门禁 | 提示官方错误码（如 `UPGRADE_REQUIRED`、`INSUFFICIENT_CREDIT`、`PERMISSION_DENIED`），交由用户在网页处理 |
| 安装态读不到 `platforms/` | 只输出通用 Prompt，并说明未加载 UPDream 平台资料 |

## 7. 安全边界

- 不安装 CLI / 桌面插件，不修改本机配置或环境变量；
- 不读取、不保存、不转述 API Key、Cookie 或登录凭证；
- 不调用生成接口，不消耗用户积分；
- 不把营销表述当作确定性产能承诺；
- 不输出可导入的项目/画布/工作流文件；
- 不引导用户把 Key 发到聊天、写入代码或提交到仓库。

## 8. 官方来源摘要

本次实际读取：

- 官网首页：<https://www.updream.cn/>（哔哩哔哩自研、面向 UP 主、浏览器端产品定位）
- CLI 使用教程：<https://www.bilibili.com/aka/cli/>（安装、API Key、命令、Agent 接入、错误码）
- CLI 官方 Agent Skill（0.2.0）：<https://boss.hdslb.com/updream/cli/0.2.0/updream-cli-skill.zip>（节点、连线、生成参数、幂等、第一期不支持）
- 技能广场公开目录 API：<https://www.updream.cn/api/skills/community>（180 个技能，只读）
- 技能详情公开 API 示例：<https://www.updream.cn/api/skills/community/script-planning-optimizer-i2>

未核验项与维护约定见 [sources.md](sources.md)。
