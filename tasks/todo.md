# 任务清单

> 依据：[`docs/2026-11-14-项目改进方案.md`](../docs/2026-11-14-项目改进方案.md)。完成后勾选，并在 `docs/DEVLOG.md` 记录验证输出。

## 阶段 0：P0 资源治理

- [x] `analyze_video.py`：抽样帧不再全量缓存，只保留首帧灰度/中点帧
- [x] 删除每镜头重开 `VideoCapture`，改为两遍顺序解码
- [x] 新增 `--workdir`（默认项目 `.tmp/`，安装态回退系统临时目录），副本分析后清理
- [x] 本地/stdin/URL 统一 `--max-bytes`（默认 512 MiB），超限退出 3
- [x] `verify.py` 增加 workdir / 副本清理 / 体积超限断言
- [x] 现有 24 项 + 新增资源治理断言全部通过（25 项）

## 阶段 1：GPT Image 契约与模板

- [x] `prompt_framework.md` §2.3 增加 12 个扁平字段（2.3.1 五用途 / 2.3.2 扩展字段）
- [x] `gpt_image.json` 增加 `recreate` / `reference_guided` / `compose`，改造 `edit`
- [x] `prompt_compiler.py`：`KNOWN_FIELDS` 扩充，`kind_requires` 改用 `allowed_fields`
- [x] `compile --kind` 与 `task_type` 映射、冲突退出 4
- [x] `format_field` 拒绝 `dict` 值（退出 4）
- [x] 参考图编号、task_type 枚举、必填字段校验
- [x] `fixtures` 与四模态示例同步更新（新增 `semantic_gpt_image.json`）
- [x] 旧 10 个模板输出逐字节不变（基线对比：text/video 全一致，image 仅 `gpt_image/edit` 按设计不再渲染）

## 阶段 2：一致性与 CI

- [x] README 删除 `requests`，依赖表与临时目录描述修正
- [x] `install.py` 动态扫描脚本清单，删除"4 个"硬编码
- [x] `install.py` 在 Python 3.10 降级 `tomllib` 校验并继续
- [x] 新增根目录 `VERSION`，`plugin.json` 与之对齐
- [x] 新增 `tools/gen_examples.py`，verify 断言示例可复现
- [x] `verify.py` 新增 12–14 条断言
- [x] CI 改为全分支 push + PR，新增 Windows 安装冒烟
- [x] 断言数量同步到 README

## 阶段 3：参考图、置信度、评分清单

- [x] `reference_images` 角色枚举与编号规则写入文档
- [x] `uncertainty` 规则：`unknown` 不进正文
- [x] GPT Image 审查清单出现在输出末尾（不参与总分）
- [x] `image_rules.md` 补空间/材质/编辑约束术语

## 阶段 3.5：Muse Image 1.0 独立适配

- [x] 独立模板 `assets/templates/muse_image.json`（八用途，不与 GPT Image 共用）
- [x] 独立规则 `references/muse_image_rules.md` + 官方资料边界 `muse_image_sources.md`
- [x] 八维分析、十类空间关系、参考图迁移边界（用途/保留/禁止迁移/优先级）
- [x] Anchor 系列（`anchor_set`）、多轮修改（`iteration_context`）、文字版式（`text_layout`）
- [x] 编译器字段与三个扩展 `task_type`、`kind_requires`、Muse 六项审查清单（不参与总分）
- [x] `semantic_muse_image.json` + `muse_image_example` 金标输出
- [x] `verify.py` 新增 4 项（独立模板/八模式/字段契约/审查清单），共 49 项
- [x] README / VERSION / plugin.json / 豆包指令同步（2.2.0）

## 阶段 3.6：Seedance 2.5 独立适配

- [x] 独立模板 `assets/templates/seedance.json`（六任务模式，不与 Sora / Runway / Veo 共用）
- [x] 独立规则 `references/seedance_rules.md` + 官方资料边界 `seedance_sources.md`
- [x] 六任务模式：文生视频 / 首帧 / 首尾帧 / 全模态参考 / 编辑 / 延长，首帧·首尾帧·全模态参考互斥
- [x] 素材角色契约（`素材N：reference_image|reference_video|reference_audio；用途；保留；禁止迁移`）
- [x] 视频扩展字段（`first_frame`/`last_frame`/`source_video`/`extension_plan`/`video_references` 等）与 `params` 边界
- [x] 编译器 `TASK_KINDS`/`TASK_REQUIRED`/互斥校验、Seedance 六项审查清单（不参与总分）
- [x] `semantic_seedance.json` + `seedance_example` 金标输出
- [x] `verify.py` 新增 4 项（独立模板/六任务模式/字段契约/审查清单），共 53 项
- [x] README / VERSION / plugin.json / 豆包指令同步（2.3.0）

## 阶段 3.7：实拍图片/视频逐镜反推

- [x] `analyze_image.py` 输出 `shot_hints`（EXIF 焦段/光圈/快门/ISO、景深、黑边、人脸），每项带置信度
- [x] `analyze_video.py` 逐镜输出首/中/末关键帧、运镜轴、逐镜主色、黑边、景别/机位提示
- [x] 新规则 `references/shot_reverse_rules.md`：三条硬原则、镜头卡 12 维、证据标签、跨镜一致性、逐模型写法、自检清单
- [x] 编译器 `shots` 子命令：`--models` / `--dims` / `--auto` / `--format md`，逐镜渲染 + 逐镜评分 + 镜头审查清单
- [x] 镜头卡契约校验（编号/枚举/时长/运镜轴/锚点/证据/焦段），错误退出 4 并报镜头号
- [x] `semantic_shot_reverse.json` + `shot_reverse_example` 金标输出
- [x] `verify.py` 新增 4 项（图片镜头信号/视频镜头信号/逐镜渲染+评分/字段与安全），共 57 项
- [x] README / SKILL.md / video_rules.md / image_rules.md 同步；VERSION 与 plugin.json 升至 2.4.0

## 阶段 3.8：镜头反推覆盖六个图片模型

- [x] 六个图片模板补 `shot_style`：MJ `/imagine` + `--ar`、SD `Positive/Negative` + 采样参数、FLUX.2 无负向、GPT Image/Nano Banana 规格书、Muse 完整句
- [x] 编译器按 `modality` 选默认模型（视频四款 / 图片六款），图片模板允许 `shot_style`
- [x] `semantic_shot_reverse_image.json` 单图金标（EXIF 85mm / f/1.8 / 3s）
- [x] `verify.py` 新增 1 项（图片六模型渲染），共 58 项；无 `shot_style` 用例改用 `deepseek`
- [x] `prompt_framework.md` 2.6 / `shot_reverse_rules.md` 第七节 / `SKILL.md` / README 1.2、3.4、3.6、验证表同步
- [x] VERSION 与 plugin.json 升至 2.4.1；豆包产物重新生成

## 阶段 4：迭代与差异分析（可选）

- [ ] `SKILL.md` 增加生成结果回传与迭代工作流
- [ ] 评估 `diff` 子命令（复用 `local_features`）

## 阶段 5：发布

- [x] `VERSION` 递增，tag 与 release notes
- [x] 重新生成豆包 zip 与 Codex 清单
- [x] 更新仓库描述、README 模型数与断言数

## 跨平台工作流升级（已确认，自甲阶段开始）

> 方案：[`docs/2026-11-15-跨平台工作流升级方案.md`](../docs/2026-11-15-跨平台工作流升级方案.md)（2026-11-15 冻结）。实施时按文档 §0.1 开工检查单执行。

- [x] 甲：IR 契约、三注册表、置信度推广（v2.5.0）
  - [x] `references/ir_spec.md`：11 模块字段契约、校验规则、退出码 4、变更控制
  - [x] `prompt_compiler.py ir validate`：可选 IR 层，旧 JSON 无 IR 字段直接通过；版本/资产 sha256/绝对路径/nodes/置信度/深度 5 六类错误退出 4
  - [x] `tools/gen_registry.py`：三份注册表确定性生成，`--check` 逐字节比对；L2 由 `default_params` 是否非空推导（12 模型：1 个 L1、11 个 L2）
  - [x] `config/model_registry.json`、`platform_registry.json`、`capability_registry.json` 生成并入库
  - [x] `verify.py` 新增 4 项（IR 契约、注册表可复现、能力声明、IR 文档），共 62 项
  - [x] `SKILL.md` / README 1.5、4.3、4.4、验证表同步；VERSION 与 plugin.json 升至 2.5.0；豆包产物重新生成
- [x] 乙：`creative-platforms/` 首批三平台（ComfyUI / Runway / LibTV）（v2.6.0）
  - [x] 根目录 `creative-platforms/README.md`：与 `platform-adapters/` 的命名区分、状态表、L1-L4 边界、消费路径、来源闸门与更新流程
  - [x] ComfyUI 五件套（L2）：Workflow JSON 1.0/0.4 + API 格式官方规范已读；节点类名标「需人工确认」；不解析工作流（留到丙）
  - [x] Runway 五件套（L1）：Workflows 官方页已读；节点类别/单端点/Recipes 已验证，参数与文件格式标 unknown
  - [x] LibTV 五件套（L1）：官网/落地页/插件页已读；节点图、项目文件、公开 REST API 明确 unknown；Plugin 自动化不计入本 Skill
  - [x] 来源闸门：`verified` 需至少 1 条 `official: true` 且 `verified: true`（已实际读取）的来源；`draft` 不进注册表；`gen_registry.py` 校验 schema 与置信度枚举
  - [x] 安装物化：junction 模式建 `platforms -> creative-platforms` 子链接；copy 模式与豆包包复制到 `platforms/`；缺失/失败只告警并降级为通用 Prompt
  - [x] 修复 `junction_target`：改用 `os.readlink`（原 `dir <junction>` 会跟随目标，取不到标记）
  - [x] `verify.py` 新增 3 项（五件套/注册表闸门/安装物化），共 65 项
  - [x] SKILL.md / README / VERSION / plugin.json / 豆包产物同步（2.6.0）
- [x] 丙：ComfyUI 工作流只读解析与兼容性校验（v3.0.0）
  - [x] `scripts/analyze_workflow.py`：ComfyUI API/UI JSON 只读解析；悬空连线/成环/结构非法退出 4；未知节点只警告；输出 IR 1.0 信封（仅文件名、无绝对路径）
  - [x] `prompt_compiler.py workflow`：按目标平台输出 `compatible/degraded/incompatible`、文件迁移结论与手工重建步骤；未知目标退出 1；资料缺失/draft 保守降级
  - [x] `ir validate` 扩展 workflow 结构校验（节点/连线端点/成环/参数），旧 JSON 仍直接通过
  - [x] 三平台 `workflow_mapping.json` 增加 `category_aliases`；ComfyUI 能力声明将工作流解析标为 verified
  - [x] `verify.py` 新增 4 项（工作流解析/结构错误/兼容报告/文档与能力），共 69 项
  - [x] SKILL.md / README / ir_spec.md / RELEASE / VERSION / plugin.json / 豆包产物同步（3.0.0）
- [x] 丁：可灵等模型模板 + `benchmarks/`（v3.1.0）
  - [x] 新增四个图像/视频模板（零代码路径）：`kling.json`（P0）、`hailuo.json`、`vidu.json`、`jimeng.json`（P1），均含 `last_verified: 2026-11-18`
  - [x] 四份官方资料索引：`kling_sources.md` / `hailuo_sources.md` / `vidu_sources.md` / `jimeng_sources.md`，标出「待人工确认」
  - [x] Kling 四种视频任务（文生 / 首帧 / 首尾帧 / 多图参考）与 `params` 块；Hailuo `integrated_multimodal_description` + `[Shot N]`；Vidu「主体 + 动作 + 场景」段落；即梦六种图像任务与画面文字要求
  - [x] `benchmarks/`：图像 3 / 视频 3 / 工作流 2 / 平台 2，共 10 例；每例含输入、结构层断言、语义层金标与 5 维 rubric
  - [x] `tools/benchmarks.py`：`--suite image --check`、`--check`、`--schema-only`、`--list`；结构层自动断言，语义层只打印 `[MANUAL]` 不自动评分
  - [x] `verify.py` 新增 4 项（新视频模板 / 即梦模板 / 基准用例契约 / 基准结构层），共 73 项；十六模型全量渲染
  - [x] README / SKILL.md / model_mappings.md / RELEASE / VERSION / plugin.json / 豆包产物同步（3.1.0）
- [x] 己：Prompt 优化分支（v3.2.0）
  - [x] `prompt_compiler.py optimize`：`--prompt/--file/--stdin`、模态与模型语法检测、三模态字段体检、模糊/重复/冲突/参数语法检查、问题清单与启发式评分
  - [x] `--analysis` 重编复用 `semantic_analysis` 契约，输出字段覆盖与前后六维评分对比；`--baseline-dims` / `--dims` 支持人工评分
  - [x] 安全：原稿或生成稿命中黑名单退出 5，`--sanitize` 仅诊断展示；输出幂等
  - [x] `references/prompt_optimize_rules.md` + `prompt_framework.md` 2.7 契约 + SKILL.md 优化分支与输出格式
  - [x] 新增 `prompt_optimize_baseline.txt` 与 `optimize_example`（input.md/output.md），`gen_examples.py` 支持 optimize 作业
  - [x] `verify.py` 新增 1 项（诊断/模态判定/重编对比/安全/幂等），共 74 项
  - [x] README / DEVLOG / VERSION / plugin.json / 豆包产物同步（3.2.0）
- [x] 庚：UPDream 平台适配（v3.5.0）
  - [x] 深度调研：官网、CLI 教程、官方 CLI Agent Skill（0.2.0）、技能广场公开目录/详情 API；未核验项单列
  - [x] 方案：`docs/2026-11-28-updream平台适配方案.md`；定级 L2，CLI 只作人工参考、不调用
  - [x] `creative-platforms/updream/` 五件套：项目/画布/节点、五类生成参数、连线参考语义、来源与降级
  - [x] `verify.py` 纳入第 4 平台；新增 `platform-comfy-to-updream` 基准；14 例 / 平台 3；断言仍 83
  - [x] README / SKILL / creative-platforms README / benchmarks README / RELEASE / VERSION / plugin.json / 豆包产物同步
- [ ] 戊（可选）：WAV 音频信号、专业软件 L1 说明

## 镜头逆向复用升级（待评审）

> 方案：[`docs/2026-11-19-镜头逆向复用升级方案.md`](../docs/2026-11-19-镜头逆向复用升级方案.md)（2026-11-19）。评审通过后按阶段 A → B 实施，阶段 C 跟进，阶段 D 并入上方阶段 4。

- [x] 阶段 A（P0）：复用计划字段与模式校验、`reuse_plan` 输出、审查清单 6→9、2 例基准（v3.3.0）
  - [x] 顶层 `reuse_mode` / `baseline_prompt` / `prompt_delta` / `dependent_updates` / `uncontrollable` / `continuation_from` / `variant_of` / `variant_axis`；镜头卡扩展 8 字段（`action_timeline` 等）
  - [x] 按模式必填校验（退出码 4）；四栏 `manifest`；`reuse_contract` / `reuse_conflict` / `continuity_state` 三项审查；冲突只警告不退出
  - [x] `semantic_shot_reuse.json` + `shot_reuse_example`；基准 `shot-local-edit` / `shot-continuation`
  - [x] `verify.py` +4（字段契约/负向模式/冲突提示/旧输出 SHA-256 不变）
- [x] 阶段 B（P0）：`analyze_video.py` 变化曲线、变化帧加密、边界保护、`--max-keyframes`（v3.3.0）
  - [x] `change_curve: [{t, score}]`、`shot_NN_change_M.jpg`、逐镜 `change_frames`；变化候选距镜头边界至少一个采样间隔
  - [x] 关键帧预算默认 24：中点必留，首/末帧与变化峰按分数竞争；`--max-keyframes < 1` 退出 2
  - [x] `verify.py` +3（变化曲线/变化帧边界/关键帧上限）；规则文档补「变化帧证据引用」
- [x] 阶段 C（P1）：资料卡可选字段、`variant_of` / `variant_axis`、延续对齐规则（v3.4.0）
  - [x] `character_profile` / `scene_profile` / `style_profile` 只进 `profile_notes` 与审查参考段，不进 Prompt 正文；未提供时输出不变
  - [x] 变体说明「同一基准镜头的变体之一」；延续七项对齐规则；基准 `shot-variant`
  - [x] `verify.py` +2（资料边界/变体字段）；`benchmarks --check` 13 例；断言 74 → 83
- [ ] 阶段 D（P2）：修复闭环并入阶段 4（`diff` 子命令 + 结果回传）
- [x] 评审待决项确认：版本拆分（A+B→3.3.0、C→3.4.0）、`reuse_mode` 英文枚举、变体轴复用现有枚举、资料卡不进正文


## 2026-12-13 雨夜咖啡

Codex 市场清单与技能复制修复，安装检查 4/4，缓存 LibTV 双标志通过。离线排练完成，待原片与三卡，外部生成暂停。见[验证记录](../docs/2026-12-13-雨夜咖啡.md)。

## 2026-12-14 v3.6.0 本地候选

- [x] 复用三卡、整片输出、字段计数及[双模型排练](../docs/rain-coffee/timeline-v3.6.md)。
- [x] 返修第一步，按镜号对比卡片并检查 failed_shots 范围。
- [ ] 阶段 D 后续，实片结果与 local_features 对比，人工复核返修效果。待原片、原卡及外部生成授权，当前积分上限为 0。

## 2026-12-20 雨夜咖啡单镜返修

- [x] 检查未授权镜头时间偏移和总长，覆盖提前、延后、隔镜补时与末镜。
- [x] 隔离安装与离线试做，分开准备新人材料和[主持人核对方法](../docs/rain-coffee/返修验收.md)。
- [ ] 等首次使用者独立试做，记录实际用时、求助轮次、误改及双稿核对结果。

## 2026-12-20 本机 DSH

- [x] 验证本机安装、桌面菜单、合成卡返修及双稿与编译器一致性。
- [ ] 排查默认 Windows 工作区模式的 grantWrite 错误，复测一次会话内直接编译。改善桌面首答中卡片与时间变化的区分。真人验证仍待安排。

## 2026-12-24 口型同步预检

- [x] 集成 preflight，完成未知值、时长差、多风险、严格模式与分发包离线验证。见[样例](../prompt-reverse-engineer-skill/assets/examples/lipsync_example/output.md)。
- [ ] 后续若取得真实配音时长，可复核人工标注与实际效果。本次未生成成片。

## 2026-12-26 [v3.7.0 发布准备](../docs/2026-12-26-v3.7.0-发布说明.md)

- [x] 为固定提交打包、完整性核验与隔离 Codex 安装提供可执行步骤。
- [ ] 另找首次使用者做独立上手测试，维护者验收不计入真人试用。
- [ ] 下一轮按接入平台和模型版本评估迁移规则，保留旧模板。

## 2026-12-26 返修核对体验

- [x] 新增短答和 Windows 双击核对，独立 DSH 只读会话复测。见[核对记录](../docs/rain-coffee/返修验收.md)。
- [x] 授权测试目录中的 Win32 5 已修复，后台复测见下节。

## 2026-12-26 默认权限的后台单镜返修

- [x] 仅修复授权测试目录，桌面版自带后台入口验证 workspace-write 和本地 MCP 一次返修。
- [x] 独立核对原稿、前后镜、切点、双稿及拒绝非法参数。
- [ ] 不干扰用户工作的前提下，另行验证桌面聊天框首发及真人独立试用。

## 2026-12-27  模型迁移预检

- [x] 按入口、版本和任务检查迁移字段，保留旧模板。覆盖冲突、未知入口、时长边界和正常生成参数。
- [x] 从独立安装包复测《雨夜咖啡》模拟卡，见 [开发记录](../docs/DEVLOG.md)。

## 2026-12-27 返修执行证据

- [x] 可选 accept 命令，记录实际执行、输入来源与推断结论。
- [x] 独立安装包复现正常返修、编译失败与成功声明冲突、保护镜头时间平移。见[验收用法](../README.md#返修执行证据可选离线)。

## 2026-12-27 [v3.8.0 分支候选版](../docs/2026-12-27-v3.8.0-发布说明.md)

- [x] 同步版本源、Codex 清单、README 和发布说明。

- [x] 更新正式安装指引及版本链接。

## 2026-12-27 仓库首页与英文示例

- [x] 增加 [English quickstart](../README.en.md) 和中文首页的双模型样例。

## 2026-12-28 雨夜咖啡操作演示

- [x] 更新[中文首页](../README.md)与[英文入门](../README.en.md)的封面、返修动图、静态图和复现步骤。

## 2027-01-01 参考镜头检索

- [x] 整理[十轮实验](../benchmarks/shot_retrieval/README.md)，区分新素材盲测、补标复核与旧片回放。
- [x] 把独立校准、整库与纯视频复核接入离线验证，保留原有 14 个结构基准。
- [ ] 补充真实多人和玻璃倒影、弱小物体以及单向人船关系的独立场景，分别统计缺框和方向错误。
