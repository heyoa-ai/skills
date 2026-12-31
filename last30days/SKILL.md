---
name: last30days-heyoa
description: Finds what people said about a topic in the last 1 to 30 days with the last30days skill, at a checked version, and shows which sources could not be read. Use for what developers talk about, a daily or weekly industry brief, how buyers rate a product and its rivals, or a look at a product category before selling it.
license: MIT
---

# last30days in HEYOA

[last30days](https://github.com/mvanhorn/last30days-skill) by mvanhorn (MIT) does the searching. `l30.py` installs it at one checked version, asks each source once, and adds a table of what was searched and what was not. **Budget: one `run`, the few web searches it allows, one `finish`.** Do not read the long instructions of last30days, run its setup or install anything else.

## 1. Run

Fetch this folder at the linked version if you do not have it, then:

```bash
/usr/local/bin/python3 <this folder>/l30.py run "AI coding tools" --kind dev --lang zh --zh "AI 编程" --zh "Cursor" --en "AI coding agent"
```

Use it exactly like this, with a time limit of 180 seconds.

| `--kind` | For | Days |
|---|---|---|
| `dev` | What developers talk about | `--days 30` |
| `brief` | News of an industry | `--days 1`, or 7 for a weekly one |
| `product` | What buyers say about a product and its rivals | `--days 30` |
| `market` | Whether to sell a kind of product | `--days 30` |
| `topic` | Anything else | `--days 30` |

- `--zh` and `--en` are search phrases of 1 to 3 words, the way people write them in a title. Up to three of each. Give both languages: Chinese sites get `--zh`, the others `--en`. For rivals use one phrase per product name.
- `--lang` is the language of the source table: `zh` for Chinese, otherwise `en`. Write the report in the user's language, and translate the table only if it is neither.

Then follow the lines after `NEXT`. They name the exact commands. If a line starts with `STOP`, do what it says. Never go around it.

## 2. Write

- Lead with what the user asked for. Each point has a link and its date.
- Say what many people say and what one person says. A shop, a brand or an advert is not a buyer: name it as such.
- Give numbers only as the source shows them. Never estimate sales, market size or how many people think something.
- If the evidence is thin, write less. `finish` puts "Not enough evidence" on top when there is too little: do not soften or remove it, and give no verdict then.
- A source that could not be read is unknown, not quiet.
- Send what `finish` prints, with its table, and nothing before it.

## A brief every day

Make one issue and show it. Set up the schedule only after the user agrees to it. The task then says: follow `skills/last30days-heyoa/SKILL.md` in the assistant's own directory with the same topic, phrases and `--kind brief`, and end with `finish draft.md --sent`, so that the next issue brings no link twice. If there is nothing new, send one line that says so.

## Keys

HEYOA provides no keys and pays for none. Without a key, Reddit is usually refused, and TikTok, Instagram, X and Amazon are not searched. Mention this once if it matters for the question. Do not push, and never sign up for the user.

If the user wants to use their own key, tell them first that it will be visible in this chat, so it should be one they can revoke. Then:

```bash
/usr/local/bin/python3 <this folder>/l30.py key SCRAPECREATORS_API_KEY <<'EOF'
the key
EOF
```

`SCRAPECREATORS_API_KEY` adds Reddit, TikTok and Instagram, `X_BEARER_TOKEN` X, `TREG_API_KEY` Amazon in the US. The provider bills the user. An empty value removes the key. Never repeat a key, and never ask for a password or a browser cookie.

## An older last30days

`run` replaces an older copy of last30days with the checked version and keeps the old one. A newer copy stays as it is. `l30.py rollback` brings the old one back, `l30.py status` shows what is there.
