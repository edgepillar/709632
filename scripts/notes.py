"""Turn docs/PUZZLE.md into public/notes.html, the same text in the site's own look. build.py calls this.

It knows the Markdown that the notes use and nothing more: headings, paragraphs, lists inside lists, tables, fenced code,
bold, code, links and bare addresses. Headings get the names GitHub gives them, so a link to a part works in both places.
"""
import html
import re
from pathlib import Path

SOURCE = "https://github.com/edgepillar/709632/blob/main/"
TOKEN = re.compile(r"(?P<ticks>`+)(?P<code>.+?)(?<!`)(?P=ticks)(?!`)"
                   r"|\*\*(?P<bold>.+?)\*\*"
                   r"|\[(?P<text>(?:[^\[\]]|\[[^\[\]]*\])+)\]\((?P<url>[^)\s]+)\)"
                   r"|(?P<bare>https?://[^\s<>|]+)")


def slug(title):
    """The name GitHub gives a heading."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def inline(text, root, linked=False):
    """One line of text. `linked` is true inside a link, where no second one may start."""
    out, at = [], 0
    for m in TOKEN.finditer(text):
        out.append(html.escape(text[at:m.start()], quote=False))
        at = m.end()
        if m["code"]:
            code = m["code"]
            if code[0] == code[-1] == " " and code.strip():
                code = code[1:-1]
            tag = f"<code translate=no>{html.escape(code, quote=False)}</code>"
            if not linked and "/" in code and (root / code).is_file():  # a file of this repository
                tag = f'<a href="{SOURCE}{code}">{tag}</a>'
            out.append(tag)
        elif m["bold"]:
            out.append(f"<b>{inline(m['bold'], root, linked)}</b>")
        elif m["url"]:
            out.append(f'<a href="{html.escape(m["url"])}">{inline(m["text"], root, True)}</a>')
        else:
            url = m["bare"].rstrip(".,;:!?")
            if url.endswith(")") and url.count("(") < url.count(")"):
                url = url[:-1]
            at = m.start() + len(url)
            out.append(f'<a href="{html.escape(url)}">{html.escape(url, quote=False)}</a>' if not linked else html.escape(url, quote=False))
            # the loop goes on behind the whole match, so what was cut off is added here
            out.append(html.escape(text[at:m.end()], quote=False))
            at = m.end()
    out.append(html.escape(text[at:], quote=False))
    return "".join(out)


def table(lines, root):
    cells = [[c.strip() for c in line.strip().strip("|").split("|")] for line in lines]
    head, body = cells[0], cells[2:]
    assert all(len(r) == len(head) for r in body), ("a row with another number of cells", head, [r[0] for r in body if len(r) != len(head)])
    rows = ["<tr role=row>" + "".join(f"<th role=columnheader>{inline(c, root)}</th>" for c in head) + "</tr>"]
    for r in body:
        rows.append("<tr role=row>" + "".join(f'<td role=cell data-h="{html.escape(h)}">{inline(c, root)}</td>' for h, c in zip(head, r)) + "</tr>")
    return f"<table role=table>\n<thead role=rowgroup>{rows[0]}</thead>\n<tbody role=rowgroup>\n" + "\n".join(rows[1:]) + "\n</tbody></table>"


def indent(line):
    return len(line) - len(line.lstrip(" "))


def blocks(lines, root, tight=False):
    """Everything that can stand in the notes or in an item of a list."""
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("```"):
            end = next(j for j in range(i + 1, len(lines)) if lines[j].startswith("```"))
            out.append("<pre tabindex=0><code translate=no>" + html.escape("\n".join(lines[i + 1:end]), quote=False) + "</code></pre>")
            i = end + 1
        elif line.startswith("#"):
            level, title = re.match(r"(#+) (.+)", line).groups()
            name = slug(title)
            out.append(f'<h{len(level)} id="{name}">{inline(title, root)}&nbsp;<a class=pin href="#{name}" aria-label="Link to this part">#</a></h{len(level)}>')
            i += 1
        elif line.startswith("|"):
            end = next((j for j in range(i, len(lines)) if not lines[j].startswith("|")), len(lines))
            out.append(table(lines[i:end], root))
            i = end
        elif line.startswith("- "):
            items, loose = [], False
            while i < len(lines) and lines[i].startswith("- "):
                end = i + 1
                while end < len(lines) and (indent(lines[end]) >= 2 or not lines[end].strip()):
                    end += 1
                item = [lines[i][2:]] + [x[2:] for x in lines[i + 1:end]]
                blank = not item[-1].strip()
                while not item[-1].strip():
                    item.pop()
                items.append(item)
                i = end
                loose |= any(not x.strip() for x in item) or blank and i < len(lines) and lines[i].startswith("- ")
            out.append("<ul>\n" + "\n".join(f"<li>{blocks(x, root, tight=not loose)}</li>" for x in items) + "\n</ul>")
        else:
            end = i + 1
            while end < len(lines) and lines[end].strip() and not re.match(r"- |```|#|\|", lines[end]):
                end += 1
            text = inline(" ".join(x.strip() for x in lines[i:end]), root)
            out.append(text if tight else f"<p>{text}</p>")
            i = end
    return "\n".join(out)


def page(source: Path, frame: Path, look: str, root: Path):
    """The whole page. `look` holds the fonts and colours of the main page, so that both stay alike."""
    text = source.read_text(encoding="utf-8")
    start, end = text.index("## Contents\n"), text.index("\n## ", text.index("## Contents\n") + 5)
    heads = [h for h in re.findall(r"(?m)^(##+) (.+)$", text) if h[1] != "Contents"]
    told = re.findall(r"(?m)^ *- \[(.+)\]\(#(.+)\)$", text[start:end])
    assert told == [(t, slug(t)) for _, t in heads], "the table of contents in the notes doesn't match its headings"
    item = lambda h, t: f'<li{("", " class=in", " class=deep")[len(h) - 2]}><a href="#{slug(t)}">{inline(t, root, True)}</a></li>'
    menu = "\n".join(item(h, t) for h, t in heads)
    body = blocks((text[:start] + text[end + 1:]).split("\n"), root)
    # a phone's menu shows the main parts only, so there a part with many pieces starts with links to them
    for n, (h, t) in enumerate(heads):
        inner = []
        for h2, t2 in heads[n + 1:]:
            if len(h2) <= len(h):
                break
            if len(h2) == len(h) + 1:
                inner.append(item("##", t2))
        if len(inner) > 2:
            end = body.index(f"</h{len(h)}>", body.index(f'<h{len(h)} id="{slug(t)}">')) + 5
            body = body[:end] + "\n<ul class=parts>" + "".join(inner) + "</ul>" + body[end:]
    names = re.findall(r'<h\d id="([^"]+)"', body)
    assert len(set(names)) == len(names), "two headings share a name"
    lost = set(re.findall(r'href="#([^"]+)"', body)) - set(names)
    assert not lost, f"links inside the notes that lead nowhere: {lost}"
    # every heading and what follows it form a section of their own, so that the heading can stay at the top while its text is read.
    # A link leads to the section: a heading that stays has no fixed place to go to
    first, *pieces = re.split(r"(?m)^(?=<h[2-9] id=)", body)
    assert len(pieces) == len(heads), "a heading that doesn't start a line"
    body = first + "\n".join("<section" + " class=part" * x.startswith("<h2") + re.sub(r"^<(h\d)( id=\S+)>", r"\2><\1>", x.rstrip()) + "</section>" for x in pieces)
    out = frame.read_text(encoding="utf-8")
    for mark, what in (("__LOOK__", look), ("__MENU__", menu), ("__BODY__", body)):
        assert out.count(mark) == 1, f"{mark} must appear exactly once in {frame}"
        out = out.replace(mark, what)
    return out
