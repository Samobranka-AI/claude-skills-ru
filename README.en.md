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

## Paid tier (Russian-language)

Everything above is free under MIT. There is also a private repository, `claude-skills-ru-pro`, by subscription: 490 RUB/month via Tribute. It holds `yandex-seo-pro` (a map of 100 SEO tasks, scripts for a site snapshot, Wordstat and Yandex SERP, an audit report template) and `brand-book` (brand book templates for people and AI agents), plus updates while the subscription is active. Access is granted by GitHub username. There is also a 1,490 RUB/month tier, "Masterskaya": everything in Pro plus one review of your site (up to 10 pages) or text (up to 10,000 characters) per month and up to 3 questions about the skills. The sales terms and subscription pages are in Russian: [Pro](https://web.tribute.tg/s/1fm6), [Masterskaya](https://web.tribute.tg/s/1fml), [offer](https://telegra.ph/Publichnaya-oferta-podpiski-Samobranka-II-12-07).

## License

MIT, see [LICENSE](LICENSE). `zhivoy-tekst` builds on humanizer-ru, blader/humanizer and talkstream/ru-text (all MIT); see [NOTICE.md](NOTICE.md) and [LICENSE-THIRD-PARTY](skills/zhivoy-tekst/LICENSE-THIRD-PARTY).
