# Prompt Reverse Engineer

![Prompt Reverse Engineer for video, images, text and ComfyUI. A hot cup of coffee framed against a rainy city skyline.](docs/media/rain-coffee.png)

[中文文档](README.md) · [Download v3.8.0 and SHA-256](https://github.com/niobium617/prompt-reverse-engineer-skill/releases/tag/v3.8.0) · [MIT license](LICENSE)

Turn a reference video into reusable shot cards and compile prompts for Seedance and Kling from the same timeline. You can also extract visual cues from images, break a script into scenes, or check which ComfyUI nodes need manual work on another platform. The prompts are reconstructions. The original prompt cannot be recovered with certainty.

Use the skill with Claude Code, Cursor, Codex, DeepSeek Harness or Doubao. The examples below run locally with Python 3.10+ and its standard library. They require no plugin, API key or generation credits.

## Try a 15-second video prompt

Download `prompt-reverse-engineer-v3.8.0.zip` and its `.sha256` file from the release above. Compare the ZIP’s SHA-256 with the release notes before extracting it. Open a terminal in the folder containing `VERSION`.

```bash
python prompt-reverse-engineer-skill/scripts/prompt_compiler.py shots --analysis docs/rain-coffee/draft.json --timeline --format md
```

The [sample input](docs/rain-coffee/draft.json) contains three simulated shots. The [compiled prompts](docs/rain-coffee/timeline-v3.6.md) are in Chinese. Look for the `seedance` and `kling` headings and compare the following intervals.

| Time | Camera | What stays consistent |
| --- | --- | --- |
| 0–5 s | Push in | The cup stays still while the window frame shifts relative to its rim. |
| 5–10 s | Static close-up | Steam rises above the cup as rain runs down the glass. |
| 10–15 s | Locked frame | The handle still points right. Only the steam moves. |

## Why did shot 3 move?

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/timing-en.png">
  <img src="docs/media/timeline-en.gif" width="1000" alt="Trimming shot 2 by 0.2 seconds moves shot 3 to 9.8 seconds. Restoring the duration preserves both protected shots.">
</picture>

**21-second walkthrough · Illustrated shots, real CLI results.** Only shot 2 is open for edits. Trimming it from 5 to 4.8 seconds shifts shot 3 from 10–15 to 9.8–14.8 seconds, even though its card is untouched. The scope check exits with code 4. The `accept` command skips compilation and exits with code 6.

<details>
<summary>Try it yourself: change the steam without moving the cuts</summary>

Run this from the project root. It creates a new `repair-` directory and keeps the original cards intact. The replacement action makes the steam curl right and disperse while rain slides down the glass.

```bash
python prompt-reverse-engineer-skill/scripts/prompt_compiler.py repair --analysis docs/rain-coffee/draft.json --shot 2 --action "蒸汽先向右弯，再慢慢散开，玻璃上雨滴下滑"
```

Replace both occurrences of `repair-XXXX` with the directory name the previous command printed. Pick a fresh output directory for each run.

```bash
python prompt-reverse-engineer-skill/scripts/prompt_compiler.py accept --before docs/rain-coffee/draft.json --after repair-XXXX/revised.json --feedback repair-XXXX/feedback.json --input-source simulated -o audit-coffee
```

Check `audit-coffee/evidence.json`. Expect `passed` to be `true`. Only `subject_action` in shot 2 should change. Both `card_unchanged` and `interval_unchanged` should be true for shots 1 and 3. These checks cover cards, timing and prompt compilation. No video is generated.

</details>

## Check a model upgrade

```bash
python prompt-reverse-engineer-skill/scripts/prompt_compiler.py migrate --analysis prompt-reverse-engineer-skill/assets/examples/migration_example/input.json --platform runway_dev --model seedance --version 2.6 --task text-to-video
```

Expect `passed: false`. Under `fields`, look for `draft` and `resolution` in `unsupported`, `ratio` in `convert`, and `watermark` in `unknown`. This checks the specified Runway Dev route. It does not replace the Seedance 2.5 or Kling 4.0 templates. Add `--strict` to get exit code 6 for unresolved items.

## Inspect a ComfyUI workflow

Run these commands in a writable copy of the project. The first writes a new local report. Choose a different filename in both commands if you already have one.

```bash
python prompt-reverse-engineer-skill/scripts/analyze_workflow.py tools/fixtures/workflow_api.json -o demo-workflow.json
python prompt-reverse-engineer-skill/scripts/prompt_compiler.py workflow --report demo-workflow.json --target libtv --format json
```

The sample has 11 nodes. Expect 1 compatible, 7 degraded and 3 incompatible. The output describes what to rebuild manually. It cannot be imported as a workflow.

## More examples

[Reference shot retrieval study (Chinese)](benchmarks/shot_retrieval/README.md) · Run `python tools/shot_retrieval.py` to rescore frozen candidates offline. Round 10 found a matching frame for 35 of 50 positive queries and returned false matches for 13 of 46 negative queries. This benchmark runs separately from the installed skill.

[Image to prompt](prompt-reverse-engineer-skill/assets/examples/image_example/output.md) · [Script to storyboard](prompt-reverse-engineer-skill/assets/examples/story_example/output.md) · [Prompt review](prompt-reverse-engineer-skill/assets/examples/optimize_example/output.md) · [Lip-sync preflight](prompt-reverse-engineer-skill/assets/examples/lipsync_example/output.md) · [Installation guide in Chinese](README.md#二快速开始)
