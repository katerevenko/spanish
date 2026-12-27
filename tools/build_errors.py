#!/usr/bin/env python3
"""Страница разбора ошибок урока: errors/NN/index.html.

Данные:
  answers/NN.md          — присланные ответы (вопрос + ответ ученицы, как есть);
  errors/marks/NN.json   — пометки по пунктам (всё, чего нет в файле, считается верным).

Формат errors/marks/NN.json:
  {
    "_meta": {"correct": 52, "total": 70},        # итог из notes/NN.md (верно / всего, без «Вопросов»)
    "1.5": {"s": "y", "fix": "Yo estoy ocupada también.", "note": "fambién → también"},
    "2.1": {"s": "r", "fix": "Как поживает твоя подруга?", "note": "cómo — «как», а не «где»"},
    "2.1": {"q": "...", "a": "..."}                # необязательно: поправить разбор строки, если « — » внутри вопроса
  }
  s: "g" зелёный (по умолчанию), "y" жёлтый, "r" красный, "i" без оценки (самопроверка, вопросы).
  doubt: true — спорный пункт (в отчёт; цвет в этом случае красный).

Запуск:  python3 tools/build_errors.py 09 [10 ...]   или   python3 tools/build_errors.py --all
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

THEME_JS = r"""(function () {
  var d = document.documentElement, K = 'spanish-course:theme', mq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null, mem = null;
  function saved() { if (mem) return mem; try { return localStorage.getItem(K); } catch (e) { return null; } }
  function apply() { var t = saved(); d.classList.toggle('dark', t ? t === 'dark' : !!(mq && mq.matches)); }
  apply();
  if (mq) { if (mq.addEventListener) mq.addEventListener('change', apply); else if (mq.addListener) mq.addListener(apply); }
  window.spanishTheme = { toggle: function () { mem = d.classList.contains('dark') ? 'light' : 'dark'; try { localStorage.setItem(K, mem); } catch (e) {} apply(); } };
})();"""

CSS = r"""
  :root { --fg:#1d1d1f; --bg:#fff; --muted:#6b6b70; --line:#dedee3; --card:#fafafa; --accent:#b3261e;
          --g-bg:#e4f5e8; --g-bd:#2e9e50; --y-bg:#fff6d6; --y-bd:#d9a400; --r-bg:#fde7e5; --r-bd:#d33a2f; --i-bg:#f0f0f3; --i-bd:#9a9aa3; }
  html { color-scheme: light; }
  html.dark { color-scheme: dark; --fg:#e6e6ea; --bg:#121214; --muted:#a0a0a8; --line:#34343b; --card:#1b1b1f; --accent:#ee6b62;
          --g-bg:#16301e; --g-bd:#3fae63; --y-bg:#363012; --y-bd:#d9b11e; --r-bg:#3a1c1a; --r-bd:#e5584d; --i-bg:#222226; --i-bd:#6c6c75; }
  body { margin:0; font:17px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif; color:var(--fg); background:var(--bg); }
  #bar { position:sticky; top:0; z-index:5; display:flex; justify-content:space-between; align-items:center; padding:8px 14px; background:var(--bg); border-bottom:1px solid var(--line); font-size:15px; }
  #bar a { color:inherit; }
  #themeBtn { font:inherit; font-size:15px; line-height:1; padding:4px 9px; margin-left:10px; background:transparent; color:var(--fg); border:1px solid var(--line); border-radius:8px; cursor:pointer; }
  main { max-width:760px; margin:0 auto; padding:12px 14px 60px; }
  h1 { font-size:1.4em; margin:10px 0 4px; }
  h2 { font-size:1.12em; margin:26px 0 8px; display:flex; justify-content:space-between; gap:10px; align-items:baseline; }
  .score { font-size:.85em; font-weight:400; color:var(--muted); white-space:nowrap; }
  .muted { color:var(--muted); font-size:.92em; }
  .sum { border:1px solid var(--line); background:var(--card); border-radius:12px; padding:12px 14px; margin:12px 0; }
  .big { font-size:1.7em; font-weight:700; }
  .chips { display:flex; flex-wrap:wrap; gap:8px; margin-top:8px; }
  .chip { padding:2px 10px; border-radius:999px; border:1px solid; font-size:.9em; }
  .chip.g { background:var(--g-bg); border-color:var(--g-bd); } .chip.y { background:var(--y-bg); border-color:var(--y-bd); } .chip.r { background:var(--r-bg); border-color:var(--r-bd); }
  .filters { display:flex; flex-wrap:wrap; gap:8px; margin:12px 0 0; }
  .filters button { font:inherit; font-size:15px; padding:5px 12px; border:1px solid var(--line); border-radius:8px; background:transparent; color:var(--fg); cursor:pointer; }
  .filters button.on { background:var(--fg); color:var(--bg); }
  .row { display:flex; gap:10px; border-left:6px solid; border-radius:8px; padding:8px 10px; margin:7px 0; }
  .row.g { background:var(--g-bg); border-color:var(--g-bd); } .row.y { background:var(--y-bg); border-color:var(--y-bd); }
  .row.r { background:var(--r-bg); border-color:var(--r-bd); } .row.i { background:var(--i-bg); border-color:var(--i-bd); }
  .n { flex:none; width:2.6em; font-weight:700; color:var(--muted); font-size:.9em; padding-top:2px; }
  .body { flex:1; min-width:0; overflow-wrap:anywhere; }
  .q { color:var(--muted); font-size:.92em; }
  .a, .fix { margin-top:2px; }
  .lbl { font-size:.8em; text-transform:uppercase; letter-spacing:.03em; color:var(--muted); margin-right:4px; }
  .mark { font-weight:700; margin-right:4px; }
  .g .mark { color:var(--g-bd); } .y .mark { color:var(--y-bd); } .r .mark { color:var(--r-bd); }
  .fix b { font-weight:600; }
  .note { margin-top:3px; font-size:.9em; color:var(--muted); }
  .none { font-style:italic; color:var(--muted); }
  body.f-err .row.g, body.f-err .row.i { display:none; }
  body.f-red .row.g, body.f-red .row.y, body.f-red .row.i { display:none; }
  .foot { margin-top:30px; font-size:.85em; color:var(--muted); }
"""

MARK = {"g": "✓", "y": "≈", "r": "✗", "i": "•"}
LEGEND = {"g": "верно", "y": "почти верно (опечатка, знак, ¿ ?, заглавная)", "r": "неверно"}


def esc(s):
    return html.escape(s, quote=False)


def parse_answers(text):
    """-> (head, tasks); tasks = [{n, title, items: [{k, q, a}]}]; head = (title, date, time)."""
    lines = [l.rstrip() for l in text.strip().splitlines()]
    lines = [l for l in lines if not l.startswith("```")]
    title = lines[0].strip()
    date = next((l.split(":", 1)[1].strip() for l in lines[:5] if l.startswith("Дата:")), "")
    secs = next((l.split(":", 1)[1].strip() for l in lines[:5] if l.startswith("Время")), "")
    tasks, cur, item = [], None, None
    for l in lines[1:]:
        m = re.match(r"^Задание (\d+)\.\s*(.*)$", l)
        if m:
            cur = {"n": int(m.group(1)), "title": m.group(2).strip(), "items": []}
            tasks.append(cur)
            item = None
            continue
        m = re.match(r"^(\d+)\.(\d+)\)\s*(.*)$", l)
        if m and cur is not None:
            body = m.group(3)
            if " — " in body:
                q, a = body.split(" — ", 1)
            else:
                q, a = body, ""
            item = {"k": f"{m.group(1)}.{m.group(2)}", "q": q.strip(), "a": a.strip(), "multi": body.count(" — ") > 1}
            cur["items"].append(item)
        elif l.strip() and item is not None:
            item["a"] += " / " + l.strip()
    return (title, date, secs), tasks


def render(key, root=ROOT):
    ans = (root / "answers" / f"{key}.md").read_text(encoding="utf-8")
    (title, date, secs), tasks = parse_answers(ans)
    mp = root / "errors" / "marks" / f"{key}.json"
    marks = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {}
    meta = marks.pop("_meta", {})
    known = {it["k"] for t in tasks for it in t["items"]}
    unknown = [k for k in marks if k not in known]
    if unknown:
        raise SystemExit(f"{key}: в marks есть пункты, которых нет в ответах: {unknown}")

    counts = {"g": 0, "y": 0, "r": 0}
    doubts, multi = [], []
    out_tasks = []
    for t in tasks:
        info_task = bool(re.match(r"вопросы\b", t["title"].lower()))
        rows, tc = [], {"g": 0, "y": 0, "r": 0}
        for it in t["items"]:
            mk = marks.get(it["k"], {})
            q, a = mk.get("q", it["q"]), mk.get("a", it["a"])
            if it["multi"] and "q" not in mk:
                multi.append(it["k"])
            s = "i" if info_task else mk.get("s", "g")
            empty = a in ("", "(нет ответа)")
            if empty and s == "g":
                s = "r"
            if mk.get("doubt"):
                doubts.append(f'{it["k"]}: {mk.get("note", "")}')
            if s in tc:
                tc[s] += 1
            fix, note = mk.get("fix", ""), mk.get("note", "")
            if s in ("y", "r") and not fix:
                raise SystemExit(f'{key} {it["k"]}: для s={s} нужен fix')
            a_html = '<span class="none">нет ответа</span>' if empty else esc(a)
            r = [f'<div class="row {s}" data-s="{s}"><div class="n">{it["k"]}</div><div class="body">',
                 f'<div class="q">{esc(q)}</div>',
                 f'<div class="a"><span class="mark">{MARK[s]}</span><span class="lbl">Ответ</span>{a_html}</div>']
            if s in ("y", "r"):
                r.append(f'<div class="fix"><span class="lbl">Верно</span><b>{esc(fix)}</b></div>')
            if note:
                r.append(f'<div class="note">{esc(note)}</div>')
            r.append("</div></div>")
            rows.append("".join(r))
        for s in counts:
            counts[s] += tc[s]
        tot = tc["g"] + tc["y"] + tc["r"]
        score = "" if info_task else f'<span class="score">верно {tc["g"] + tc["y"]} из {tot}</span>'
        out_tasks.append(f'<section class="task"><h2><span>Задание {t["n"]}. {esc(t["title"])}</span>{score}</h2>' + "\n".join(rows) + "</section>")

    total = counts["g"] + counts["y"] + counts["r"]
    correct = meta.get("correct", counts["g"] + counts["y"])
    total_m = meta.get("total", total)
    pct = round(100 * correct / total_m) if total_m else 0
    if (correct, total_m) != (counts["g"] + counts["y"], total):
        print(f"! {key}: итог разбора {correct}/{total_m}, по цветам {counts['g'] + counts['y']}/{total} — проверить пометки")

    m = re.match(r"^Урок\s+(\d+)\.\s*(.*)$", title)
    page_title = f"Разбор ошибок: урок {m.group(1)}" if m else f"Разбор ошибок: {title}"
    lesson_name = m.group(2) if m else title
    lesson_link = f'<a href="../../lessons/{key}/">страница урока</a>' if m else ""
    page = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>
/* Тема: по системной настройке, кнопка ◐ запоминает выбор (общий ключ для всего сайта). */
{THEME_JS}
</script>
<title>{esc(page_title)}</title>
<style>{CSS}</style>
</head>
<body>
<div id="bar"><span><a href="../../">← все уроки</a></span><span>{lesson_link}<button id="themeBtn" type="button" onclick="spanishTheme.toggle()" aria-label="Светлая или тёмная тема">◐</button></span></div>
<main>
  <h1>{esc(page_title)}</h1>
  <div class="muted">{esc(lesson_name)}. Пройден {esc(date)}, время на странице: {esc(secs)}.</div>
  <div class="sum">
    <div class="big">Верно {correct} из {total_m} — {pct} %</div>
    <div class="chips"><span class="chip g">✓ верно: {counts["g"]}</span><span class="chip y">≈ почти верно: {counts["y"]}</span><span class="chip r">✗ неверно: {counts["r"]}</span></div>
    <div class="muted" style="margin-top:8px">Итог — по разбору урока: мелочи вне предмета задания (опечатка в слове, которое не проверялось, ¿ ?, заглавная) процент не снижают, поэтому такие пункты жёлтые и засчитаны. Красные — ошибки.</div>
    <div class="filters" role="group" aria-label="Фильтр"><button type="button" class="on" data-f="">Все пункты</button><button type="button" data-f="f-err">Только ошибки и неточности</button><button type="button" data-f="f-red">Только неверные</button></div>
  </div>
{chr(10).join(out_tasks)}
  <p class="foot">Ответы — ровно как присланы; «Верно» — правильный вариант для жёлтых и красных пунктов.</p>
</main>
<script>
  Array.prototype.forEach.call(document.querySelectorAll('.filters button'), function (b) {{
    b.addEventListener('click', function () {{
      document.body.className = b.getAttribute('data-f');
      Array.prototype.forEach.call(document.querySelectorAll('.filters button'), function (x) {{ x.classList.toggle('on', x === b); }});
    }});
  }});
</script>
</body>
</html>
"""
    outdir = root / "errors" / key
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "index.html").write_text(page, encoding="utf-8")
    print(f"{key}: {counts['g']} зел., {counts['y']} жёлт., {counts['r']} красн.; итог {correct}/{total_m} ({pct} %)")
    if multi:
        print(f"  строки с несколькими « — » (проверить разбор вопрос/ответ): {', '.join(multi)}")
    for d in doubts:
        print(f"  спорно: {d}")
    return counts


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--all"]:
        args = sorted(p.stem for p in (ROOT / "errors" / "marks").glob("*.json"))
    if not args:
        raise SystemExit(__doc__)
    for k in args:
        render(k)
