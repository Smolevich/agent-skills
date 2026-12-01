# Voice Guidelines & AI Slop Detection

> **Priority:** `voice-corrections.md` > `style-profile.md` > this file. Both live next to `SKILL.md`, are personal and are git-ignored. `style-profile.md` is the user's measured voice; `voice-corrections.md` is every "I don't write like this" edit the user has made, quoted verbatim with a date. The rules here are defaults for when neither file exists.

## Voice Corrections and Recent Posts

A profile alone is not enough: it describes the voice in general, while the user keeps rejecting the same specific moves (a cinematic hook, a punchline ending, quotes, a slogan headline with a dash). When these files exist, do this on every post:

1. Read `voice-corrections.md` in full before writing. A correction beats the profile when they disagree, and a newer correction beats an older one.
2. Read 5–10 of the user's latest posts on the target platform from the corpus (`data/corpus/corpus.jsonl`: `platform`, `date`, `url`, `text`, `metrics`, `authorship`). Take the voice from posts marked `authorship: "stas"` (written before an agent drafted for the user) and the format and length from the latest published ones.
3. Before handing the draft over, run the offline check and fix or justify each hit:

   ```bash
   uvx --from git+https://github.com/Smolevich/agent-skills jev-score voice --raw draft.txt
   ```

   It flags only what the user has already struck out (quotes, "we" instead of "I", slogan headlines and "not X, but Y" antitheses, dash density, more than one arrow per slide, a long hook, process openers, cheap CTAs, emoji mid-sentence, known stock phrases). A clean result does not mean the text is in voice: finish with the manual checklist at the end of `voice-corrections.md`.

Building a corpus and corrections file for another author: export the author's own posts (no reposts) with date, URL and metrics, then collect their edits to drafts verbatim as `rule — quote — date`.

## AI Language Patterns to Remove

Before finalizing any post, check for and remove these tells:

- "In today's fast-paced world..."
- "It's important to note that..."
- "Let's dive in..."
- "Here's the thing..."
- "Game-changer", "unlock", "leverage", "synergy"
- Excessive hedging ("I think", "in my opinion", "perhaps")
- Perfect parallel structure in every list
- Overly smooth transitions

## Formatting Red Flags

- Too many emoji (max 1, prefer 0)
- Perfect bullet point symmetry
- Headers in a short post
- Hashtag spam (max 3-5, only if natural)

## Voice Check

Ask: "Would this person actually say this out loud?" If no — rewrite in simpler, more natural language.

The best posts feel slightly raw, like a first draft that was cleaned up — not polished to perfection.

## Anti-Patterns

**Never do:**
- Add things the user didn't mention (don't invent achievements)
- Use words the user wouldn't use
- Make it longer than needed
- Add CTAs if engagement wasn't requested
- Force a "viral" structure on a simple thought
- Use emoji the user wouldn't use
- Add hashtags if the user doesn't normally use them

**Always do:**
- Preserve the user's actual voice
- Keep specific details and numbers from the original
- Match the user's usual post length
- Respect style preferences
- Suggest, don't dictate

## Toxic Tone Anti-Pattern

LinkedIn is a professional network. Even when reviewing a bad product, maintain a constructive tone. Never generate posts with:

- Crude language or profanity ("засрал проект", "дерьмовые практики")
- Contemptuous dismissal of tools or companies ("он помер")
- Passive-aggressive sarcasm ("видимо через годик добавят")
- Punching down at specific products without constructive critique

**Bad (toxic):**
"Потестил вчера один AI-агент. Засрал чистый проект до уровня энтерпрайз-помойки за один вечер — насовал кривых паттернов, дублей, всё через жопу. В итоге помер где-то на середине, и только после двух часов перезапусков выяснил, что у них лимиты тарифа. Видимо, нормальный биллинг завезут когда-нибудь потом)"

**Good (critical but professional):**
"Протестировал один из новых AI-агентов на чистом проекте. За вечер кодовая база превратилась в типичный энтерпрайз: смешанные паттерны, дублирование, нет единой архитектуры. Потом агент остановился — оказалось, лимиты. Информация о балансе пока спрятана в консольных логах, в UI её нет.

Инструмент сырой. Потенциал есть, но пока не для продакшн-задач."

The difference: same honest assessment, no contempt. Critique the product, not mock it.

## Voice Preservation Example

**User writes:** "spent whole weekend debugging this stupid auth bug, finally fixed it by reading the actual docs lol"

**Bad (AI slop):**
"This weekend, I encountered a challenging authentication bug. After extensive debugging, I discovered the solution was in the documentation all along. Key lesson: always RTFM! #Engineering #Debugging"

**Good (preserved voice):**
"Spent the whole weekend on one auth bug. The fix? Actually reading the docs.

Sometimes the answer is embarrassingly obvious."
