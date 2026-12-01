"""Build llms-full.txt: the visible text of every page in one plain-text file. Called by build.py.

It is generated from the page bodies in _src/pages, so it can never say anything the pages do not.
"""
import html, os, re


def _plain(body):
    body = re.sub(r"<(script|style|svg|form)\b.*?</\1>", "", body, flags=re.S)
    body = re.sub(r"<canvas.*?</canvas>", "", body, flags=re.S)
    body = re.sub(r'<div class="(?:loader|scroll-hint|progress)".*?</div>', "", body, flags=re.S)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    body = re.sub(r"<h1[^>]*>(.*?)</h1>", r"\n\n## \1\n\n", body, flags=re.S)
    body = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n\n### \1\n\n", body, flags=re.S)
    body = re.sub(r"<h3[^>]*>(.*?)</h3>", r"\n\n#### \1\n\n", body, flags=re.S)
    body = re.sub(r"<summary>(.*?)</summary>", r"\n\nQ: \1\nA: ", body, flags=re.S)
    body = re.sub(r"<li[^>]*>", "\n- ", body)
    body = re.sub(r"</t[hd]>\s*<t[hd][^>]*>", " | ", body)
    body = re.sub(r'<img[^>]*alt="([^"]+)"[^>]*>', r"\n[Photo: \1] ", body)
    body = re.sub(r"<br\s*/?>", " ", body)
    body = re.sub(r"</b>\s*<span>|<small>", ": ", body)
    body = re.sub(r"</(p|div|tr|figure|section|article|ul|ol|table|details|a|span)>", r"\n", body)
    body = html.unescape(re.sub(r"<[^>]+>", "", body))
    out = []
    for ln in body.splitlines():
        ln = re.sub(r"[ \t]+", " ", ln).strip()
        if ln or (out and out[-1]):
            out.append(ln)
    return "\n".join(out).strip()


def write_llms_full(here, root, pages):
    """pages: list of (file name, title, url)."""
    with open(os.path.join(here, "llms.txt"), encoding="utf-8") as f:
        intro = f.read().split("## Pages")[0].strip()
    parts = [intro, "The full text of every page follows."]
    for fname, title, url in pages:
        with open(os.path.join(here, "pages", fname), encoding="utf-8") as f:
            parts.append("---\n\n# " + title + "\n\nURL: " + url + "\n\n" + _plain(f.read()))
    with open(os.path.join(root, "llms-full.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n\n".join(parts) + "\n")
