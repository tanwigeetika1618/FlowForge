<div align="center">

# FlowForge

### Team Engineering Pattern Memory

Your CI failures are repeating. Stop paying AI to re-diagnose them.

[![Python](https://img.shields.io/badge/Python-3.12-3670A0?logo=python&logoColor=ffdd54)](https://python.org)
[![Gemini](https://img.shields.io/badge/Gemini-AI-4285F4?logo=google)](https://ai.google.dev)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

</div>

---

## The Problem

Engineering teams re-solve the same problems because AI assistants have no memory across sessions or people.

When CI breaks, someone pastes the logs into Claude, spends tokens diagnosing it, fixes it, and moves on. A week later, a teammate hits the exact same failure — same investigation, same tokens, same time wasted. The fix from last week died in someone's terminal history.

**FlowForge makes sure it lives forever.**

## How It Works

```
CI fails → FlowForge checks memory → Known pattern? → Instant fix (zero tokens)
                                    → New failure?   → AI diagnoses → saves pattern for next time
```

1. **Diagnose** — When CI fails, FlowForge checks its pattern memory first. If it's a known failure, you get the fix instantly — zero AI tokens spent.
2. **Learn** — If it's genuinely new, FlowForge uses AI to diagnose it, then saves the pattern so nobody ever pays that cost again.
3. **Measure** — Track pattern match rates, tokens saved, and resolution times. Prove the value with real numbers.

## Quick Start

### Install

```bash
git clone https://github.com/tanwigeetika1618/FlowForge.git
cd FlowForge
pip install -e .
```

### Set up

```bash
cp .env.example .env
# Add your GEMINI_API_KEY (only needed for diagnosing NEW failures)
# Alternatively, set ANTHROPIC_API_KEY and FLOWFORGE_AI_PROVIDER=anthropic
```

### Use

```bash
# Search known patterns
flowforge recall "openapi drift"

# Diagnose a CI failure (checks memory first, then AI)
flowforge diagnose --file ci-failure.log --repo ansible-lint

# Pipe logs directly
cat ci-output.log | flowforge diagnose --repo vscode-ansible

# Save a pattern you just solved manually
flowforge remember \
  --title "Snapshot mismatch after UI change" \
  --log-pattern "Snapshot .* mismatched" \
  --cause "UI component changed but Jest snapshots not updated" \
  --fix "Run 'yarn test -u' to update snapshots, then review the diff" \
  --tag snapshot --tag jest --tag test

# View stats
flowforge stats

# List all patterns
flowforge list
```

## Example: Real-World Pattern

This pattern was learned from an actual CI failure:

```yaml
# patterns/openapi-drift.yaml
id: openapi-drift
title: OpenAPI spec drift — route missing from spec
trigger_type: ci_failure
log_pattern: Routes in code but MISSING from
cause: A new route was added to the backend router but the corresponding
  endpoint definition was not added to api/openapi.yaml.
fix_description: Add the missing endpoint definition to api/openapi.yaml
  and register any new tags in the global tags section.
match_count: 1
estimated_tokens_per_diagnosis: 1500
```

First occurrence: AI diagnosed it (1,500 tokens). Every subsequent occurrence: instant match (0 tokens).

## GitHub Action

Add FlowForge to any repo to automatically learn from CI failures:

```yaml
# .github/workflows/flowforge-ci-watch.yml
name: FlowForge CI Watch
on:
  workflow_run:
    workflows: ["*"]
    types: [completed]

jobs:
  analyze-failure:
    if: ${{ github.event.workflow_run.conclusion == 'failure' }}
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install flowforge
      - run: |
          gh run view ${{ github.event.workflow_run.id }} --log-failed > ci_failure.log
          flowforge diagnose --file ci_failure.log --repo ${{ github.repository }}
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
```

## Token Economics

| Scenario | Without FlowForge | With FlowForge |
|----------|-------------------|----------------|
| Known failure (80% after month 3) | ~1,500 tokens | **0 tokens** |
| New failure | ~1,500 tokens | ~1,500 tokens (saved for next time) |
| 100 failures/month at 80% match rate | 150,000 tokens | **31,500 tokens** |

**At $0.15/M tokens (Gemini Flash): fractions of a cent saved, but the real metric is coverage.**
The real savings is **engineer time** — 30+ minutes per known failure reduced to seconds.

## Pattern Format

Patterns are simple YAML files stored in the `patterns/` directory:

```yaml
id: unique-id
title: Human-readable title
trigger_type: ci_failure    # ci_failure | build_error | test_failure | lint_error | config_error
log_pattern: "text or regex that matches this failure in logs"
cause: Why this happens
fix_description: How to fix it
fix_steps:
  - Step 1
  - Step 2
auto_fixable: false
auto_fix_command: ""        # e.g., "yarn fix" for auto-fixable lint errors
tags: [relevant, tags]
contexts: [repo-name]       # which repos this applies to
created_by: your-name
match_count: 0              # auto-incremented
estimated_tokens_per_diagnosis: 1500
```

## Comparison

| | HiveShare | Engineer Brain | Ansieyes | **FlowForge** |
|---|---|---|---|---|
| **Stores** | Processed context | Engineering profiles | — | Failure patterns + fixes |
| **Capture** | Manual (`add_hive`) | Auto (git scan) | — | Auto (CI watcher) + manual |
| **Helps when** | Starting AI session | AI needs to know you | PR review / triage | Something breaks |
| **Token savings** | Avoid re-processing | Better responses | — | Known failures = 0 tokens |
| **Autonomous?** | No | Semi | Yes (bot) | Yes (GitHub Action) |

FlowForge complements these tools — it doesn't replace them.

## Roadmap

- [x] Core pattern engine (store, match, search)
- [x] AI diagnosis for new failures (Gemini / Claude)
- [x] CLI (recall, remember, diagnose, stats, list)
- [x] GitHub Action for CI watching
- [x] Metrics tracking (match rate, tokens saved)
- [ ] MCP server (Cursor + Claude Code integration)
- [ ] Auto-fix: push fix commits for known patterns
- [ ] Dashboard (visual metrics + pattern browser)
- [ ] Harness skill integration
- [ ] Fuzzy/semantic matching with embeddings
- [ ] Pattern sharing across repos

## Contributing

Contributions welcome. The most valuable contribution is **new patterns** — if you solve a CI failure, add it to `patterns/` so your teammates never have to re-solve it.

## License

MIT — see [LICENSE](LICENSE).
