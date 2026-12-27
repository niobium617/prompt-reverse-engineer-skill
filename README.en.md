# Prompt Reverse Engineer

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

Try changing the second shot’s `subject_action` in a copy of the JSON and run the command with that file. Keep `duration_s` at 5. Shortening it to 4.8 would move the third shot 0.2 seconds early even if its own card stayed identical. Use `diff` to inspect changes and `accept` to record actual compiler exits and protected shot intervals. These checks cover prompt structure and timing, not rendered video quality.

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

[Image to prompt](prompt-reverse-engineer-skill/assets/examples/image_example/output.md) · [Script to storyboard](prompt-reverse-engineer-skill/assets/examples/story_example/output.md) · [Prompt review](prompt-reverse-engineer-skill/assets/examples/optimize_example/output.md) · [Lip-sync preflight](prompt-reverse-engineer-skill/assets/examples/lipsync_example/output.md) · [Installation guide in Chinese](README.md#二快速开始)
