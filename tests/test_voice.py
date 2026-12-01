"""Правила «я так не пишу»: каждая формулировка, которую автор уже вычёркивал, снова ловится."""

import pytest

from jev_score import cli, voice

AUTHOR_LIKE = (
    "На выходных попробовал новый CLI для агентов и сравнил его с MCP на одной задаче\n\n"
    "По токенам вышло в три раза дешевле, но браузер он пока не умеет, поэтому для меня "
    "это скорее дополнение, то есть основной стек не меняю\n\n"
    "Поделюсь, если через пару недель будут какие-то результаты 🫠"
)


def rules(text: str) -> set[str]:
    return {f.rule for f in voice.check(text)}


def test_author_like_text_passes_clean():
    assert voice.check(AUTHOR_LIKE) == []


def test_guillemets_are_flagged():
    assert "no-quotes" in rules("На экране горело «все признаки в норме», хотя банк уже тонул")


def test_straight_double_quotes_are_flagged():
    assert "no-quotes" in rules('Сервис называется "Быстрый старт" и стоит 10 $')


def test_plural_we_is_flagged():
    assert "first-person" in rules("Мы разберём это завтра и покажем результат")


def test_slogan_headline_with_dash_is_flagged():
    assert "slogan" in rules("Опыт один — ответы разные\n\nДальше обычный текст абзаца про опыт людей")


def test_slogan_with_nbsp_before_dash_is_still_flagged():
    assert "slogan" in rules("Из\u00a0воды\u00a0— в\u00a0кейс")


def test_dash_bullet_is_not_a_slogan():
    assert "slogan" not in rules("— контекст 1M токенов\n— циклы по расписанию")


def test_not_x_but_y_antithesis_is_flagged():
    assert "antithesis" in rules("Это не про инструменты, а про привычку записывать опыт")


def test_dense_em_dashes_are_flagged():
    text = "Агент — это обвязка. Модель — это мозг. Память — это файлы. Итог — работает."
    assert "dashes" in rules(text)


def test_two_arrows_in_one_block_are_flagged():
    assert "arrows" in rules("Анкета → кейсы → страница")


def test_one_arrow_per_slide_is_fine():
    assert "arrows" not in rules("## Слайд 1\nАнкета → кейсы\n## Слайд 2\nКейсы → страница")


def test_long_hook_is_flagged():
    hook = "Первое предложение. Второе предложение. Третье предложение. Четвёртое предложение."
    assert "hook-length" in rules(hook + "\n\nТело поста")


def test_process_opener_is_flagged():
    assert "process-opener" in rules("Который день разбираю инструменты для GEO")


def test_report_tone_opener_is_flagged():
    assert "report-tone" in rules("Принял, поправлю пост к вечеру")


def test_cheap_cta_promise_is_flagged():
    assert "cheap-cta" in rules("Киньте ссылку на свою страницу, первые 10 разберу лично")


def test_plural_we_verb_without_pronoun_is_flagged():
    assert "first-person" in rules("Отправил с припиской, что добавим индикатор")


def test_ask_to_write_under_post_is_cheap_cta():
    assert "cheap-cta" in rules("Если уже пользуетесь ботом, напишите под постом, чего в нём не хватает")


def test_money_leak_headline_variant_is_flagged():
    assert "slop" in rules("Куда уходят деньги — не в ИИ, а в телефонию")


def test_emoji_before_comma_mid_sentence_is_flagged():
    assert "emoji-position" in rules("Убыток за полгода 80 млрд $ 🫠, но почти весь бумажный")


def test_known_slop_phrase_is_flagged():
    assert "slop" in rules("Вот куда утекают деньги на звонках через агента")


def test_emoji_mid_sentence_is_flagged():
    assert "emoji-position" in rules("Получилось 🫠 но не с первого раза")


def test_emoji_at_sentence_end_is_fine():
    assert "emoji-position" not in rules("Получилось не с первого раза 🫠")


def test_cli_voice_exits_nonzero_on_findings(tmp_path, capsys):
    draft = tmp_path / "draft.md"
    draft.write_text("Мы собрали «лучший» шаблон", encoding="utf-8")
    with pytest.raises(SystemExit) as stop:
        cli.main(["voice", str(draft), "--raw"])
    assert stop.value.code == 1 and "no-quotes" in capsys.readouterr().out
