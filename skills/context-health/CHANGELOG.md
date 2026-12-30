# Changelog: context-health

Every change to [SKILL.md](SKILL.md), `models.json`, `ctxhealth.py` and the companions, newest first, each with the reason. Reasons cite findings in [RESEARCH.md](RESEARCH.md) (`R-`) and lessons in [LEARNINGS.md](LEARNINGS.md) (`L-`). State in `evergreen.json`. Protocol: [MAINTENANCE.md](MAINTENANCE.md).

Entry shape: `### C-YYYYMMDD-n · date · one-line summary`, then `because:` (IDs or "user request"), `files:` (file and section), and a sentence on what changed. Cite section headings, not line numbers. Bump the plugin version when a packaged file changes.

### C-20261230-1 · 2026-12-30 · A damaged config or evergreen.json is not saved over (v1.7.2)
- because: `config set` and `checked` took a file they could not read for an empty one and saved it again, so a cut or UTF-16 (Windows PowerShell 5 writes it) cost all other settings, or the unit's whole history, with exit code 0. Found with testwright's `badfile`
- files: ctxhealth.py (load_cfg, load_config_file, write_json, cmd_config, cmd_checked, cmd_doctor, main), tests/test_ctxhealth.py, version 1.7.2 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- Both commands now name the file, write nothing and end with 1. `checked` looks at `evergreen.json` and `models.json` before it writes either. Hooks go on with the defaults, and `doctor` says that the config is ignored. The temporary file has the process number in its name, because the hooks of two sessions save the same files, and a write that fails leaves none behind.

### C-20261221-2 · 2026-12-21 · Research: when to compact, and Opus 5.5 past 200K (arXiv 2612.05657)
- because: R-20261221-2: Claude Code with Opus 5.5 ran to 356K tokens with no loss of success that could be measured, and compacting earlier cost more (https://arxiv.org/abs/2612.05657)
- Supports the balanced bands and the wording at CAUTION. No band changed.

### C-20261221-1 · 2026-12-21 · Research: rules given only in the chat get lost at compaction (arXiv 2612.09551)
- because: R-20261221-1: summaries kept such rules in 1 of 178 cases, and violations went from 32.8% to 49.4% and then 84.4% (https://arxiv.org/abs/2612.09551)
- files: RESEARCH.md
- Backs the advice to pin rules before a compaction. No change in behaviour.

### C-20261217-1 · 2026-12-17 · `pins extract --model` fails fast on a dead server (v1.7.1)
- because: an independent check found that an unroutable Ollama URL cost about 21 s (the OS connect timeout) per user turn before the regex fallback ran
- files: ctxhealth.py (ollama_generate: 3 s connect probe; model_sentences: after the first failure, regex for the rest of the run), tests/test_ctxhealth.py (one failed call then regex only; refused port fails in under 5 s), version 1.7.1 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- An unreachable server now costs one short connect timeout per run instead of one OS timeout per turn.

### C-20261216-2 · 2026-12-16 · `pins extract --model ollama:NAME` (v1.7.0)
- because: technique harvest (arXiv 2608.11242 "Lost in Context Compaction"; with 2608.22752, regex misses rules stated declaratively and a model classifier catches more; idea only, no code copied)
- files: ctxhealth.py (PIN_MODEL_PROMPT, ollama_generate, match_model_lines, model_sentences, extract_pins_model, `--model` on `pins`), tests/test_ctxhealth.py (PinsTest: fake model extractor, regex fallback on a failed call, unknown backend refused), version 1.7.0 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- Opt-in: `--model ollama:NAME` (or env CTXHEALTH_PINS_MODEL) asks a local Ollama model (CTXHEALTH_OLLAMA_URL, else OLLAMA_HOST, else 127.0.0.1:11434) per user turn which sentences limit how the work is done, then maps its lines back to the turn's own sentences so pins stay verbatim; a failed call uses regex for that turn. Regex stays the default. Measured with a 12B local model, same hand labels as C-20261216-1: tuning 12 of 14 rules with 6 false pins of 16 (regex 12 of 14, 0 false); held-out 2 of 7 with 2 false of 4, the same as regex; about 6 to 9 seconds per session. No hook wiring: the held-out bar (5 of 7, at most 1 false pin) was not met.

### C-20261216-1 · 2026-12-16 · Compaction pins: `pins extract` and `pins emit` (v1.6.0)
- because: technique harvest (arXiv 2608.22752 "What Compaction Destroys", CC BY 4.0; idea only: re-inserting regex-detected constraints after compression recovers about half of what type-blind compaction loses; the paper's code carries no licence and was not opened)
- files: ctxhealth.py (pin_user_texts, extract_pins, cmd_pins, `pins` parser, usage), tests/test_ctxhealth.py (PinsTest: synthetic 10-rule/10-chat fixture, dedupe and cap, emit only on source=compact), SKILL.md (Step 3: compaction pins and the SessionStart snippet), version 1.6.0 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- Rules typed only in chat live nowhere but the transcript, so compaction can drop them. `pins extract` keeps the user's constraint-shaped sentences (imperatives and a few plain-statement forms; pasted blocks, tool results, meta lines and compact summaries skipped), deduplicated, capped near 400 tokens. `pins emit` prints them for a SessionStart hook with `source` = `compact`, nothing otherwise; `install` does not add it. Measured on real sessions (hand labels): tuning 12 of 14 rules, 0 false pins; held-out 2 of 7, 2 false pins: most misses are declarative rules, as the paper found for regex.

### C-20261129-1 · 2026-11-29 · Directory edition for the Claude plugin directory (v1.5.1)
- because: user request (the directory refused the plugin: from non-Verified organizations it accepts only Markdown, text, JSON, YAML and raster images, so `ctxhealth.py` and the hooks were rejected)
- files: dev/build_directory.py (new), directory/ (generated), version 1.5.1 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- `python dev/build_directory.py` writes `directory/`: the skill folder minus non-allowed files, a manifest with the description pointing at the repository for the script and hooks, the icon, LICENSE and a README with a note that `ctxhealth.py` lives in the full repository. It fails above 512 files or on a file over 250 KB. Without `ctxhealth.py` the directory edition can only estimate by hand. Submit `directory/`, not the repository root.

### C-20261128-1 · 2026-11-28 · Status line quota segment and snapshot; `quota` command (v1.5.0)
- because: technique harvest (kitaekatt/plugins-kit claude-ui-kit, MIT; idea only, code written fresh)
- files: ctxhealth.py (quota_segment, save_quota, load_quota, cmd_quota, cmd_statusline), tests/test_ctxhealth.py (two quota tests), SKILL.md (quota line), version 1.5.0 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- Only the status line receives `.rate_limits`, so it now shows `5h NN% left <countdown>` and writes the fields with `captured_at` atomically to ~/.ctxhealth/rate_limits.json (per-pid temp file, os.replace). Cost about 10 ms per render (112 to 122 ms median on sample JSON). `quota [--json]` prints the snapshot and age. Threshold colours for context stay band-based.

### C-20261115-1 · 2026-11-15 · First eval suite (v1.4.8)
- because: user request (the unit had no TESTS.md or evals since C-20260917-1)
- files: evals/evals.json (new: 3 triggers, 2 decoys, 2 action cases with trace evidence, 1 held-out outcome case), TESTS.md (new, first run T-20261115-1), evergreen.json (tests block), version 1.4.8 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- The description was already under 1,024 characters (759, C-20261114-2); no description change.

### C-20261114-2 · 2026-11-14 · Description shortened to 759 chars (v1.4.7)
- because: user request (Agent Skills spec limit of 1,024 chars; it was 1,015 by one count and over by others)
- files: SKILL.md (description), version 1.4.7 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- Every trigger phrase kept; the harness list is shorter in wording only.

### C-20261114-1 · 2026-11-14 · Listing-budget check honours SLASH_COMMAND_TOOL_CHAR_BUDGET (v1.4.6)
- because: user request (catalog cleanup; warn before skills get dropped)
- files: ctxhealth.py (new listing_budget, describe_selection, selection hook, cmd_status), version 1.4.6 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- The budget was always 1% of the window, so a raised SLASH_COMMAND_TOOL_CHAR_BUDGET (env or the env block of ~/.claude/settings.json) still produced an overflow warning, and a lowered one hid a real overflow. It is now read in characters (~4 per token) and used when set.

### C-20261024-1 · 2026-10-24 · Copilot: read model and window from session.usage_record, skip subagent records (v1.4.5)
- because: L-011 (user correction, second occurrence)
- files: ctxhealth.py (parse_copilot, first_copilot, new _copilot_subagent/_copilot_window), tests/test_ctxhealth.py (test_copilot_usage_record_window_and_subagent), version 1.4.5 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- The Copilot parser now takes `usage.model` and `usage.maxPromptTokens` from the newest main-agent usage record and passes the cap as a reported window, so a 1M Opus 5.5 session no longer reads against the 200K default. Records with `initiator: sub-agent` are ignored for both size and model.

### C-20261014-1 · 2026-10-14 · Verify-at-use claims re-checked: Copilot 1M opt-in, Cursor's Opus 5.5 default
- because: verify-at-use check (one search each)
- files: evergreen.json (volatile_claims)
- Copilot has a 1M opt-in for most current models in VS Code and the CLI (--context long_context) but publishes no per-model caps; Cursor now documents Opus 5.5 at 300K default, 1M in Max Mode; GPT-6 Sol/Luna surcharge detail added. models.json unchanged (its Copilot and Cursor assumptions still match). All eight claims stamped.

### C-20261004-1 · 2026-10-04 · Drop the duplicate hooks entry from the Claude manifest (v1.4.4)
- because: the Claude directory's loader reported hooks/hooks.json twice (submission review of v1.4.3, 2026-10-04); Claude Code loads hooks/hooks.json by itself, so naming it in plugin.json registers the same hooks again
- files: ../../.claude-plugin/plugin.json (no `hooks` key), version 1.4.4 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- The hooks still load from hooks/hooks.json; `claude plugin validate` passes. No behaviour changed for other hosts (the root Agent Plugins manifest is untouched apart from the version).

### C-20261003-1 · 2026-10-03 · Prepared for the Claude plugin directory (v1.4.3)
- because: user request (submission to the Claude plugin directory)
- files: ../../README.md (Where it runs, under Install; new Privacy section), ../../.claude-plugin/plugin.json (documentationUrl, supportUrl, privacyPolicyUrl), version 1.4.3 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- The README now says plainly that the hooks and status line run only in Claude Code and Cowork, and its Privacy section states that everything runs locally: no network code, no credentials read, state kept in `~/.ctxhealth/`. No behaviour changed.

### C-20260929-1 · 2026-09-29 · Grok 4.7 joins the 500K family; Sonnet 5.5 and the provider-dependent `sonnet` alias noted (v1.4.2)
- because: R-20260929-1, R-20260929-2
- files: models.json (families grok-4.5 label, match and note; claude-1m note; checked dates; last_checked), tests/test_ctxhealth.py (test_families: grok-4.7, claude-sonnet-5-5), version 1.4.2 in plugin.json, .claude-plugin/plugin.json, ctxhealth.py, SKILL.md, models.json, evergreen.json
- `grok-4.7` resolved to the 256K catch-all and now matches the 500K family (the new test case fails without the fix); Sonnet 5.5 already matched claude-sonnet-5*, and the note now warns that the bare `sonnet` alias is a 200K model on Bedrock, Google Cloud and Foundry.

### C-20260926-3 · 2026-09-26 · Description under the spec's 1,024-character cap, with a boundary sentence (v1.4.1)
- because: user request (the description was 1,112 characters, over the Agent Skills spec limit that some hosts enforce by dropping the skill)
- files: SKILL.md (description; metadata version), ctxhealth.py (VERSION), models.json and evergreen.json (version), ../../plugin.json and ../../.claude-plugin/plugin.json (1.4.1)
- Now 1,015 characters. Every quoted trigger, the three hook lines ([context-health], [context-health baseline], [context-health selection]), install and repair, research refresh and the host list are kept; the four uses are grouped (session size, startup context, skill overlap, hooks) and a closing sentence says the skill measures and never edits skills.

### C-20260926-2 · 2026-09-26 · Skill catalog check every few sessions, research-based similarity, installed plugins scanned (v1.4.0)
- because: user request (check a fresh session for skill conflicts, lightly, every few sessions, based on the latest research); R-20260926-3
- files: ctxhealth.py (skill_globs per agent, installed_plugin_skill_globs, _skill_desc reads YAML block scalars, _dedupe with normalised-name clashes, similar_pairs TF-IDF cosine, evaluate_selection length checks, describe_selection, selection_cfg, selection_step wired into cmd_hook, `selection --agent`, config keys selection.*; VERSION), models.json (selection.similarity, desc_chars_spec, desc_chars_vague, counts `_about` anchors; version), SKILL.md (description; Selection noise), ../../tests/test_ctxhealth.py (TestSelection, four tests; Base points CTXHEALTH_SKILLS_HOME at an empty folder), RESEARCH.md (R-20260926-3; Selection noise), evergreen.json (volatile claim, counts, version), ../../plugin.json and ../../.claude-plugin/plugin.json (1.4.0), ../../README.md
- The selection check existed but ran only inside a baseline audit that also warned, missed every plugin installed under `plugins/cache` (37 of the development machine's skills seen, 44 real for Claude Code), and compared names only. It now runs from the hook in the first session and every 5 sessions, silent unless something is found and new. Similarity is TF-IDF cosine over descriptions with name words removed, siblings included; bands keep 25/40/60 with anchors from the accuracy curve. On the development machine it found one near-duplicate sibling pair, two overlapping plugins doing the same job, and five descriptions over 1,024 characters.

### C-20260926-1 · 2026-09-26 · Codex GPT-6 Sol cap 272K; MCP server instructions in the startup inventory
- because: R-20260926-1
- files: models.json (harnesses.codex.by_family gpt-6-sol-luna 272000; codex note), SKILL.md (Step 1 cap list; Startup context), tests/test_ctxhealth.py (test_codex_sol_default_cap), RESEARCH.md (R-20260926-1, R-20260926-2)
- A Codex Sol session without a rollout window was judged against 922K, so its bands were about 3.5x too loose; Claude Code now counts MCP server instructions as their own startup block.

### C-20260922-2 · 2026-09-22 · Refresh: GPT-6 Sol / Luna family, Opus 5.5 system card, Claude Code changelog correction, harness notes (v1.3.2)
- because: R-20260922-2 through R-20260922-6; L-008 (confirmed), L-009, L-010
- files: models.json (new family gpt-6-sol-luna ahead of gpt-6-astra; gpt-6-astra and gpt-5.6 notes; claude-1m note cites the system card; harnesses claude, copilot, cursor and codex notes; version), ../../tests/test_ctxhealth.py (family table expects gpt-6-sol and gpt-6-luna in gpt-6-sol-luna), RESEARCH.md (header; Current understanding: Windows, Measured long-context quality, compaction, Harness caps; Open questions; Search plan; R-20260922-2..6; R-20260917-5 correction pointer), LEARNINGS.md (L-008 confirmed; L-009, L-010), evergreen.json (volatile_claims, counts, version, schedule via `evergreen.py checked`), SKILL.md (metadata version), ctxhealth.py (VERSION), ../../plugin.json and ../../.claude-plugin/plugin.json (1.3.2)
- GPT-6 Sol and Luna, released today, matched `gpt-6*` and were reported as GPT-6 Astra with Astra's 1M retrieval score; they now have their own family whose window is the 922K input limit (the meter counts input; a 1.05M base put the relaxed critical band past what the model accepts) and a note that no long-context score exists. The Claude Code meter fix is attributed to 2.1.273, the version the raw changelog gives. The Opus 5.5 system card was read in full for long-context evidence and has none that could move a band (ProgramBench only). No band fraction moved. This unit still has no TESTS.md or evals suite; the unit tests pass.

### C-20260922-1 · 2026-09-22 · Claude Opus 5.5: family note, harness notes, thinking and effort facts (v1.3.1)
- because: user request (bring context-health up to date on Opus 5.5); R-20260922-1
- files: models.json (claude-1m `checked` and note; harnesses.claude and harnesses.copilot notes; version and last_checked), RESEARCH.md (Current understanding: Windows, Measured long-context quality, Harness caps, new Thinking and context growth paragraph; Open questions; R-20260922-1), ../../tests/test_ctxhealth.py (family table expects `claude-opus-5-5` in claude-1m), evergreen.json (history, counts, version), SKILL.md (metadata version), ctxhealth.py (VERSION), ../../plugin.json and ../../.claude-plugin/plugin.json (1.3.1)
- `claude-opus-5-5` already resolved to claude-1m through the `claude-opus-5*` pattern, so no window, band or code changed; the test now pins it. The notes record what matters for context size: 1M on every Claude Code plan, thinking that cannot be turned off and runs longer per turn than Opus 5 at the same effort, the new `medium` default effort, the API's on-demand compaction beta, and that no long-context benchmark exists for it yet. This was a targeted update; the scheduled refresh followed the same day as C-20260922-2.

### C-20260918-1 · 2026-09-18 · Public repository, privacy scrub, install no longer writes local paths (v1.3.0)
- because: user request (commit the plugin to a repository in the shape of the other public plugins, so it is reused by cloning instead of by emailed zips); a 57-agent privacy review (five lenses over every file, a refuter and a replacement author per finding) confirmed 12 distinct private strings
- files: SKILL.md (Step 1, Cowork bullet: no source path or mount name; metadata version), evergreen.json (`source` null; version), RESEARCH.md (Open questions; R-20260905-1; R-20260902-1), LEARNINGS.md (L-003, L-005, L-006, the selection entry), models.json (profiles `_about`; version), MAINTENANCE.md (Installed copies), ctxhealth.py (VERSION; `cmd_install` no longer rewrites `evergreen.json.source`; `cmd_pack` skips `.github`, `ai-docs`, `dist`), ../../tests/test_ctxhealth.py (install test expects the unit state untouched), ../../README.md (install by clone, plugin marketplace form, layout, Versioning, byline), ../../.claude-plugin/plugin.json and ../../plugin.json (1.3.0, repository), new ../../AGENTS.md, ../../CLAUDE.md, ../../.github/copilot-instructions.md, ../../.github/workflows/tests.yml and release.yml, ../../.claude-plugin/marketplace.json, ../../.gitignore, ../../ai-docs/
- The folder became the git repository https://github.com/m4bwav/context-health, published from one scrubbed commit. Generalised, with every R-, L- and C- id kept: absolute paths on the author's machine, machine nicknames, one private repository name and four project skill names, a reference to a private profile file, a first-name possessive in models.json and an AI credit in the README byline. `install` used to write the local skill path into `evergreen.json.source`, which would dirty a tracked file with a private path in every clone; it no longer does, and `doctor` prints the path. The versions had drifted (SKILL.md 1.1.0, VERSION 1.2.0, manifests 1.2.1) and are aligned at 1.3.0. CI runs the 42 tests on Windows, macOS and Linux; a `vX.Y.Z` tag packs and publishes the release zip.

### C-20260917-1 · 2026-09-17 · Refresh: GPT-6 Astra and GPT-5.6 families, Gemini per-model quality, skill-listing docs, Codex Astra caveat (v1.2.1)
- because: R-20260917-1 through R-20260917-7
- files: tests/test_ctxhealth.py (family table expects gpt-5.6 and gpt-6-astra), models.json (families gpt-6-astra and gpt-5.6 added; gemini-1m note; harnesses.codex by_family gpt-6-astra 600000 and note; harnesses.claude and harnesses.copilot notes; selection.listing_note; version 1.2.1), SKILL.md (Step 1 harness-cap sentence; Selection noise paragraph now cites code.claude.com/docs/en/skills and hedges the setting names; Per-agent notes rows Claude Code and Codex CLI), RESEARCH.md (Current understanding: Windows, Measured quality, compaction, hooks, Startup context; Open questions; Search plan restructured into the four evergreen tracks with the Codex docs URL change; findings R-20260917-1..7), MAINTENANCE.md (Finding the plugin section; refresh step now names the four tracks), ../../.claude-plugin/plugin.json and ../../plugin.json (1.2.1)
- Core claim superseded: the model table lacked GPT-6 Astra, now the Codex default with the best published 1M MRCR score, so a Codex session on it resolved to the gpt-5-400k catch-all and a 400K cap. Recommendation changed: Gemini long-context quality is per model (3.7+ Flash near 97% at 1M, Pro near 26%). No band fractions moved: Claude 5.x numbers are still unpublished. Not adopted: claude-hud (pointed as the status-line alternative). This unit still has no TESTS.md / evals suite; add one with `evergreen-test` before the next tuning pass.

### C-20260905-1 · 2026-09-05 · Startup-context baseline per platform (v1.1.0)
- because: user request (warn when the initial context is already too large for the model and platform, without checking every session by hand; keep records per platform and a running inventory of what the startup context holds; make the thresholds an evergreen research topic); R-20260905-1; L-008
- files: ctxhealth.py (constants BASELINE_BANDS/PLATFORMS, load_cfg, should_emit, new section "baseline (initial context)": platform_for, first_claude/first_codex/first_copilot, measure_first, evaluate_baseline, baseline_step, baseline messages, describe_baseline, cmd_baseline; cmd_hook, cmd_status, cmd_config, cmd_doctor, parser), models.json (new `baseline` section: fractions, band_text, typical), SKILL.md (description; new section Startup context), RESEARCH.md (Current understanding: Startup context; Open questions; Search plan; R-20260905-1), LEARNINGS.md (L-008), evergreen.json (topic, volatile_claims, counts), README.md, templates/AGENTS.md.snippet, plugin manifests (1.1.0), tests/test_ctxhealth.py (TestBaseline, 9 tests)
- The hook now measures the first assistant turn once per session (head scan, first prompt estimated and subtracted), records it in `~/.ctxhealth/baseline/<platform>.jsonl` with a per-platform meta file, and speaks only when relevant: a one-line warning at NOTABLE/HIGH/EXCESSIVE (10/20/30% of the effective window; 12/20/30% for 200K-class) or when the size grew 25%+ against the project's recent median, throttled per band per week per project; and an audit request every `baseline.audit_every` sessions (default 10) or with a HIGH+ warning, asking the model to append an 8-line inventory of its initial context to `INVENTORY-<platform>.md`. Platforms: claude-cli, claude-vscode (via `CLAUDE_CODE_ENTRYPOINT`), cowork, copilot-cli, copilot-vscode, codex, gemini, cursor. `status` prints a `startup:` line; new `baseline` command; `should_emit` now preserves other state keys. The bands are judgment estimates; RESEARCH.md carries the question.

### C-20260902-2 · 2026-09-02 · Review fixes (v1.0.1)
- because: independent review pass (Opus subagent) of v1.0.0; observed reproductions, no user report
- files: ctxhealth.py (load_config_file, write_config_file, _link_dir, _is_link, parse_copilot, should_emit, cmd_config, cmd_hook, cmd_uninstall, cmd_sniff, k), models.json (harnesses: vscode removed), hooks/hooks.json, README.md, SKILL.md §Step 1, tests/test_ctxhealth.py (TestReviewRegressions)
- install/uninstall no longer overwrite a config that is not strict JSON (Gemini allows comments) and back up every config they rewrite; stale junctions and old copies at the skill link paths are detected (os.readlink) and replaced, foreign folders left alone; `--copy` twice on POSIX no longer crashes; Copilot estimate now stops at the newest compaction even when nothing follows it; the hook throttle bypasses the cooldown only on escalation (oscillation across a threshold no longer emits every turn); `config set` validates profile, min_band, windows.<harness> and cooldown_scale; hooks fed another harness's transcript (VS Code) take the cap from the transcript kind, so the inert `windows.vscode` was removed; single-agent uninstall keeps the shared skill links and never creates files; `sniff` on a missing path and `models --model ""` behave; the report says when compaction proximity, not degradation, raised the band and notes Cowork's ~105K base.

### C-20260902-1 · 2026-09-02 · Created as a cross-agent evergreen plugin (v1.0.0)
- because: user request (replace the Cowork-only context-health skill + PowerShell hook with something installable in every agent); R-20260902-1 through R-20260902-7
- files: SKILL.md, models.json, ctxhealth.py, MAINTENANCE.md, RESEARCH.md, LEARNINGS.md, evergreen.json, ../../README.md, ../../hooks/hooks.json, ../../.claude-plugin/plugin.json, ../../plugin.json, ../../tests/test_ctxhealth.py
- Single-file Python core with parsers for Claude Code / Cowork transcripts (verified live), Codex rollouts and Copilot events (from docs; L-003), a size-estimate fallback; per-model families and three band profiles; harness caps and compaction proximity as a second signal; hook output in each agent's dialect with time-based throttling; a Claude Code status line; `install` that writes hooks for every detected agent and links the skill into `~/.agents/skills` and `~/.claude/skills`; `doctor`, `sniff`, `fresh`, `checked`, `pack`. Default profile `balanced` (200K/400K/600K/800K on 1M models) replaces the 2026-08-29 absolute bands, kept as `conservative`, because the evidence since then (R-20260902-3) places the onset nearer 400K and a fresh Cowork session already sits at 105K.

## 1.2.0 - 2026-09-06

- Added selection noise to the startup check: `CTX selection` counts the skills visible to a session
  (user root, plugin roots, project `.claude/skills`), bands them (notable 25 / high 40 / excessive 60),
  flags near-duplicate name families, descriptions over `skillListingMaxDescChars`, and a catalog over
  `skillListingBudgetFraction`. Surfaced in `status` (text and `--json`) and requested by the baseline
  audit hook so the inventory records catalog size alongside token size.
- C- `models.json` gains a `selection` block; evidence and the band rationale in RESEARCH.md
  "Selection noise".

