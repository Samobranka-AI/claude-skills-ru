# claude-skills-ru

Russian-language skills for Claude Code and other coding agents: SEO for Yandex and Alice, Russian copy that does not read like AI output, and color-pair checks for thumbnails and sites. Russian README: [README.md](README.md).

## Install

Claude Code:

```
/plugin marketplace add Samobranka-AI/claude-skills-ru
/plugin install skills-ru-bundle@claude-skills-ru
```

Install either the bundle or individual skills, not both. Any agent (Codex, Cursor, Gemini CLI and others, needs Node.js):

```
npx skills add Samobranka-AI/claude-skills-ru
```

Manual: copy a folder from `skills/` into `~/.claude/skills/`.

## Skills

| Skill | What it does | Use it for |
|---|---|---|
| `yandex-top3-seo` | 41-point site audit checklist and a reference on ranking in Yandex, Google and AI answers. Every claim carries a confidence label and a source | Site audits, traffic drops, semantic core, Alice visibility |
| `zhivoy-tekst` | Writing rules for Russian text plus `proverka.py`, a script that flags AI-sounding passages. Includes a chat-message mode | Articles, posts, emails, site copy, client replies |
| `color-triad` | Checks and suggests a main color pair about 120 degrees apart on the RYB wheel, with text-contrast check | YouTube thumbnails, banners, landing pages, palettes |

The skills are written in Russian, because the Western sets do not cover Yandex or Russian style rules.

## License

MIT, see [LICENSE](LICENSE). `zhivoy-tekst` builds on humanizer-ru, blader/humanizer and talkstream/ru-text (all MIT); see [NOTICE.md](NOTICE.md) and [LICENSE-THIRD-PARTY](skills/zhivoy-tekst/LICENSE-THIRD-PARTY).
