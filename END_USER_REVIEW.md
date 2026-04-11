# WikiLoop — End User Review

Date: 2026-04-11
Reviewer: First-time user simulation

## TL;DR

The core idea works — compile docs into a wiki with a quality gate. The CLI is usable and the WikiScore concept is genuinely novel. But a new user will hit friction within the first 3 minutes: the domain auto-detect names domains wrong, `cli.py ask` shows raw YAML frontmatter in answers, and `loop.py --dry-run` silently does nothing. These are fixable in a day.

## First Impressions (README + CONCEPTS)

- **Pitch clarity:** Clear in 10 seconds. "WikiScore is a gate, not a grade" lands immediately.
- **Time to understand:** ~60 seconds for the concept, ~3 minutes for the architecture.
- **Most confusing part:** The .env.example says "OpenRouter (default)" but wiki.config.json says Groq. New user doesn't know which is actually the default.
- **Best part of the docs:** The Databricks real example in README. Honest about what worked (2/3 useful) and what didn't. This builds trust.
- **Missing from docs:** No mention of the Groq daily 100K token limit. A new user on Groq free tier will hit this after 3 compiles and think it's broken.

## Setup Experience

| Step | Command | Result | New User Experience |
|------|---------|--------|---------------------|
| Requirements | `pip install -r requirements.txt` | ✅ Works | Clean install, no conflicts |
| Setup wizard | `python src/init.py` | ⚠️ Crashes without `--help` | Starts interactive wizard even with flags. No `--help`. Crashes on piped/non-interactive input. |
| Domain list | `python src/cli.py domain list` | ✅ Works | Shows 2 domains clearly. Good format. |
| Add domain | `python src/cli.py domain add --url ...` | ⚠️ Works with bug | Found 7287 Snowflake URLs. But auto-named domain "docs" instead of "snowflake". User must manually fix wiki.config.json. |
| Ask question | `python src/cli.py ask "what is WikiLoop"` | ⚠️ Works with bug | Returns a real answer but shows raw YAML frontmatter at the top. Confusing for a new user. |
| Search | `python src/cli.py search "knowledge base"` | ✅ Works | 5 results, clear format, scores shown. |
| Score | `python src/cli.py score` | ✅ Works | Clear breakdown with weights. New user can understand it. |
| Dry run | `python src/loop.py --dry-run` | ❌ Silently fails | Produces no output. Flag not parsed — reads from config file instead. No error message. |

## Web UI

- **Accessible:** Yes, port 3001
- **Dashboard loads:** Yes — WikiScore widget, recent articles, stats cards all render
- **Ask works:** Yes — returns answer via API, strips frontmatter correctly (API is cleaner than CLI)
- **Search works:** Yes — returns wiki + bookmark results
- **Most useful page:** Dashboard — the WikiScore breakdown with sub-scores is the hero
- **Biggest UI gap:** Title says "Knowl" not "WikiLoop". A new GitHub user expects "WikiLoop" and sees "Knowl" — identity confusion.

## Bugs Found

| # | Severity | What | When | Fix |
|---|----------|------|------|-----|
| 1 | 🟡 High | `domain add` auto-names domain "docs" for any URL like `docs.X.com` | Adding Snowflake or Databricks | Parse hostname more intelligently: `docs.snowflake.com` → "snowflake" not "docs" |
| 2 | 🟡 High | `cli.py ask` shows raw YAML frontmatter in answers | Every ask command | Strip `---...---` block before printing, same as the API route does |
| 3 | 🟡 High | `loop.py --dry-run` does nothing, no output | Running dry-run from CLI | Parse `--dry-run` arg in `__main__`, set `_DRY_RUN = True` |
| 4 | 🟠 Medium | `init.py` has no `--help` flag | New user trying to see options | Add argparse or simple `--help` check before starting wizard |
| 5 | 🟠 Medium | `.env.example` says "OpenRouter (default)" but config uses Groq | Reading .env.example | Update .env.example comment to match actual default |
| 6 | 🟠 Medium | No mention of Groq daily 100K token limit in docs | New user hits rate limit after 3 compiles | Add note in README and .env.example |
| 7 | 🔵 Low | Web UI title says "Knowl" not "WikiLoop" | Viewing dashboard | Update layout.tsx title or add explanation that Knowl = WikiLoop UI |
| 8 | 🔵 Low | `domain add` prints "Run: python src/crawl_sources.py docs" with wrong domain ID | After adding domain | Use corrected domain ID in the hint message |

## Vision vs Reality Check

| README Claim | Verdict | Evidence |
|-------------|---------|----------|
| "Compiles docs into structured wiki overnight" | TRUE | 184 wiki articles compiled. Nightly cron runs. |
| "WikiScore gate — commit or reset" | TRUE | loop.py implements this exactly. git branch → score → commit or reset. |
| "Works for any domain" | PARTIAL | Databricks test worked (2/3 answers useful). But domain auto-naming is broken, and Groq free tier limits compilation to ~3 docs/day. |
| "BYOAI — any provider" | TRUE | 5 providers in config. Groq tested and working. Fallback logic exists. |
| "Self-improving with outer loop" | PARTIAL | question.py exists and is wired into loop.py. But curate.py (auto-discovery) is not called in production. The outer loop is half-built. |

## Ease of Use Score

| Dimension | Score | Reasoning |
|-----------|-------|-----------|
| Documentation clarity | 8/10 | README + CONCEPTS are honest and well-written. Databricks example is convincing. |
| Setup friction | 5/10 | setup.sh works but init.py crashes on `--help`. Domain naming bug hits immediately. |
| First result time | 4/10 | `cli.py ask` works instantly but shows frontmatter. Score works. Compile needs LLM credits. |
| CLI usability | 7/10 | Commands are intuitive. `domain list`, `score`, `search` all just work. `ask` has the frontmatter bug. |
| **Overall** | **6/10** | Good concept, working core, but ~4 bugs hit in the first 5 minutes of use. |

## What A New User Would Do

1. Read README — impressed by the concept. "WikiScore as a gate" is compelling.
2. Run `bash setup.sh` — works fine.
3. Edit `.env` — confused about which key is actually needed (OpenRouter vs Groq).
4. Run `python src/init.py` — wizard starts, they pick Groq, add their docs URL.
5. Run `python src/cli.py domain list` — see their domain added as "docs" not the real name. Mildly confused.
6. Run `python src/crawl_sources.py docs --dry-run` — works, sees URL count.
7. Run `python src/loop.py --once` — **first 3 compiles succeed, then hit Groq daily limit. No clear error guidance.** This is where 50% of users give up.
8. Run `python src/cli.py ask "my question"` — sees frontmatter in output. **This is where the remaining users think it's broken.**
9. The ones who persist: `cli.py score` works, they understand WikiScore, they get it. But most won't get here.

**Give-up point: Step 7 or 8.** The rate limit error is confusing, and the frontmatter in ask output looks like a bug.

## Top 5 Things To Fix Before Sharing Widely

1. **Strip frontmatter from `cli.py ask` output** — every user sees this bug on first use. 5-minute fix.
2. **Fix domain auto-naming** — `docs.snowflake.com` should become "snowflake" not "docs". Parse hostname segments.
3. **Add `--dry-run` CLI flag to loop.py** — currently does nothing silently. Parse the arg.
4. **Document Groq free tier limits** — add to README: "Groq free tier: ~3 compiles/day (100K tokens). For more, upgrade at console.groq.com or switch to OpenRouter."
5. **Fix `init.py --help`** — add a `--help` check before starting the interactive wizard.

## What Is Genuinely Good

1. **`cli.py score` output** — clear, immediate, shows exactly what's wrong and what to improve. The `(x0.35)` weight annotations are a nice touch. A new user immediately understands where their wiki stands.

2. **The Databricks real example in README** — showing a real test with honest results (2/3 useful, 1 failed) builds more trust than any marketing copy. Nobody else does this.

3. **`cli.py domain add --url`** — despite the naming bug, the fact that you can add any documentation domain in one command and it checks the URL, counts entries, and works... that's genuinely impressive. From zero to "178 URLs found" in 2 seconds.
