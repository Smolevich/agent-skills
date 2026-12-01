"""Проверка черновика по правкам автора «я так не пишу»: без сети и без модели.

Каждое правило — повторяющаяся правка из voice-corrections.md (файл личный и лежит рядом
со style-profile.md вне git). Правило ловит формулировку, которую автор уже вычёркивал;
вкус оно не оценивает, поэтому чистый результат не значит, что текст в голосе.
"""

import re
from collections.abc import Callable
from dataclasses import dataclass

EM_DASH = " — "
# В собственных постах автора около 0,7 длинного тире на 100 слов, в текстах агента — 2,8.
DASH_PER_100_WORDS = 1.5
HOOK_MAX_SENTENCES = 3
HOOK_MAX_WORDS = 50
SLOGAN_MAX_WORDS = 8
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
WORD = re.compile(r"[\wё]+", re.IGNORECASE)

SLOP = {
    "экосистем": "экосистема",
    "синерги": "синергия",
    "в эпоху": "в эпоху …",
    "в современном мире": "в современном мире",
    "game-changer": "game-changer",
    "стоит отметить": "стоит отметить",
    "важно понимать": "важно понимать",
    "давайте разбер": "давайте разберёмся",
    "но интереснее всего": "но интереснее всего",
    "и вот это как раз": "и вот это как раз",
    "куда утекают": "куда утекают …",
    "куда уходят деньги": "куда уходят деньги …",
    "лить воду": "лить воду (что именно делают — назвать)",
    "и новость": "и новость",
    "меньше — и": "лозунг «меньше — и …»",
}
PROCESS_OPENER = re.compile(
    r"^(который день|несколько дней|всю неделю)?\s*(разбираю|разбирался|ковыряю|копаюсь|изучаю)", re.IGNORECASE)
WE = re.compile(
    r"(?<![\wё])(мы|нам|нас|наш|наша|наше|наши|нашего|нашей|нашу|наших"
    r"|сделаем|добавим|разберём|разберем|покажем|выкатим|проверим|посмотрим|берём|берем|делаем|соберём)(?![\wё])",
    re.IGNORECASE)
ANTITHESIS = re.compile(r"(?<![\wё])не [^.,;:!?\n]{1,40}, а (?!также)[\wё]", re.IGNORECASE)
CHEAP_CTA = re.compile(
    r"первые \d+[^.\n]{0,40}разбер|пишите в комментари|напишите в комментари|поделитесь в комментари"
    r"|напишите под постом|пишите под постом|поставьте лайк|согласны\?|what do you think|drop a comment",
    re.IGNORECASE)
QUOTES = re.compile(r"[«»„“”]|(?<![=\w])\"(?=[^\"\n]{1,80}\")")
REPORT_OPENER = re.compile(r"^(принял|отвечаю по|коротко:|итог:|обновлённый черновик)", re.IGNORECASE)


@dataclass(frozen=True)
class Finding:
    rule: str
    message: str
    excerpt: str


def words(text: str) -> list[str]:
    return WORD.findall(text)


def paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip() and p.strip() != "⠀"]


def sentences(paragraph: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+|\n+", paragraph) if words(s)]


def excerpt(text: str, start: int, end: int) -> str:
    left, right = max(0, start - 30), min(len(text), end + 30)
    return text[left:right].replace("\n", " ").strip()


def find_all(rule: str, message: str, pattern: re.Pattern, text: str) -> list[Finding]:
    return [Finding(rule, message, excerpt(text, m.start(), m.end())) for m in pattern.finditer(text)]


def quotes(text: str) -> list[Finding]:
    return find_all("no-quotes", "кавычки: цитату или название встроить во фразу без кавычек", QUOTES, text)


def we_voice(text: str) -> list[Finding]:
    return find_all("first-person", "«мы» — если это не совместное дело с названным человеком, писать от себя: я сделал, я посмотрю", WE, text)


def slop(text: str) -> list[Finding]:
    low = text.lower()
    return [Finding("slop", f"штамп: {label}", excerpt(text, i, i + len(key)))
            for key, label in SLOP.items() if (i := low.find(key)) >= 0]


def antithesis(text: str) -> list[Finding]:
    return find_all("antithesis", "антитеза «не X, а Y» — сказать прямо, что есть", ANTITHESIS, text)


def slogans(text: str) -> list[Finding]:
    """Короткая строка-заголовок с тире: «Опыт один — ответы разные»."""
    found = []
    for line in text.splitlines():
        clean = line.strip().lstrip("#").strip()
        if EM_DASH in clean and len(words(clean)) <= SLOGAN_MAX_WORDS and not clean.startswith(("-", "•", "—")):
            found.append(Finding("slogan", "лозунг с тире — заменить простой фразой", clean))
    return found


def dash_density(text: str) -> list[Finding]:
    count, total = text.count(EM_DASH), len(words(text))
    if total and count * 100 / total > DASH_PER_100_WORDS and count >= 3:
        return [Finding("dashes", f"{count} длинных тире на {total} слов — у автора их втрое меньше,"
                        " часть заменить точкой или запятой", "")]
    return []


def arrows(text: str) -> list[Finding]:
    sections = re.split(r"\n(?=#{1,3} )|\n---\n", text)
    return [Finding("arrows", f"{s.count('→')} стрелки в одном блоке — не больше одной", s.strip()[:80])
            for s in sections if s.count("→") > 1]


def hook(text: str) -> list[Finding]:
    first = next(iter(paragraphs(text)), "")
    n_sent, n_words = len(sentences(first)), len(words(first))
    if n_sent > HOOK_MAX_SENTENCES or n_words > HOOK_MAX_WORDS:
        return [Finding("hook-length", f"первый абзац {n_sent} предл., {n_words} слов — сжать до 2–3 предложений",
                        first[:120])]
    return []


def opener(text: str) -> list[Finding]:
    first = next(iter(paragraphs(text)), "")
    if PROCESS_OPENER.match(first):
        return [Finding("process-opener", "заход про процесс изучения — начать с самого предмета", first[:80])]
    if REPORT_OPENER.match(first):
        return [Finding("report-tone", "тон отчёта агента — так автор не пишет", first[:80])]
    return []


def cheap_cta(text: str) -> list[Finding]:
    return find_all("cheap-cta", "дешёвый CTA: обещание или выпрашивание комментариев", CHEAP_CTA, text)


def emoji_mid_sentence(text: str) -> list[Finding]:
    pattern = re.compile(EMOJI.pattern + r"[,;:]?\s+[a-zа-яё]")
    return find_all("emoji-position", "смайл посреди предложения — только в конце", pattern, text)


CHECKS: list[Callable[[str], list[Finding]]] = [
    quotes, we_voice, slop, antithesis, slogans, dash_density, arrows, hook, opener, cheap_cta,
    emoji_mid_sentence,
]


def normalize(text: str) -> str:
    # Вёрстка карусели ставит неразрывный пробел перед тире и предлогами, а правила ищут обычный.
    return text.replace("\u00a0", " ").replace("\u202f", " ")


def check(text: str) -> list[Finding]:
    clean = normalize(text)
    return [finding for run in CHECKS for finding in run(clean)]


def render(findings: list[Finding]) -> str:
    if not findings:
        return "Правки автора не сработали: явных «я так не пишу» нет (вкус это не проверяет)."
    lines = [f"Сработало правил: {len({f.rule for f in findings})}, мест: {len(findings)}"]
    lines += [f"- [{f.rule}] {f.message}" + (f": …{f.excerpt}…" if f.excerpt else "") for f in findings]
    return "\n".join(lines)
