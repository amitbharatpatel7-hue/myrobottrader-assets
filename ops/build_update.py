"""Build one My Robot Trader update email (HTML + plain text) from ops/updates/<slug>.json.

    python3 ops/build_update.py ops/updates/<slug>.json out_dir

Writes <slug>.html and <slug>.txt. Both carry {{UNSUB_URL}} once, which trader-update-send replaces per subscriber.

Layout v2 (Amit, 4 Dec 2026), modelled on the My Robot I.S.A. member emails: a big headline figure first, a
"Can I buy it?" card second, then bars and tiles rather than sentences, the main button twice. Black theme in the
site's colours (docs/site.css). Every block except "hero" is optional and drawn in the order listed in "blocks".
Same dark-mode guards as lms_email.py: `light only` in both metas and :root, and a bgcolor attribute beside every
inline background. A quote is in Amit's voice, so its words are his or approved by him.

JSON keys: slug, subject, title (plain-text heading), hero, blocks, buttons. Block types:
  card     {heading, tag?, tag_kind?, text: [..], accent?}
  bars     {heading, tag?, bars: [{label, pct, kind: "claim"|"ours", note}], text?: [..]}
  ideas    {heading, items: [{name, verdict, why}]}
  road     {heading, tag?, stops: [{when, what, state: "done"|"next"|"later"}], text?: [..]}
  score    {heading, parts: [{label, n, kind: "retired"|"study"|"test"}]}
  quote    {text, by}
  button   {}  (the first of "buttons", drawn mid-email)
"""
import html, json, pathlib, sys

PAGE, CARD, INSET, RULE, GREEN, PINK, INK, MUTED = "#0B0B0D", "#17171B", "#101013", "#2E2E36", "#00E87A", "#EA00AB", "#FFFFFF", "#B4B4BF"
GREEN_BG, CHIP_BG, GREY = "#12301F", "#2A2A32", "#5A5A66"
FONT = "Poppins,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
HEAD = "Impact,'Anton','Arial Narrow Bold',sans-serif"
LOGO = "https://myrobottrader.com/avatar.png"
FOOT = ("Not financial advice. This is education about building and testing software. My Robot Trader is in testing on "
        "practice money and isn't for sale. Day trading is high risk and you can lose money quickly. What a system did in a "
        "test, ours included, says nothing about what it will do next.")
COMPANY = "My Robot Trader is a trading name of Night Shift Labs Ltd, registered in England and Wales, company number 17591971."
WHY = "You're getting this because you signed up for updates at myrobottrader.com."
KIND = {"retired": PINK, "study": GREY, "test": GREEN, "claim": GREY, "ours": PINK}
e = html.escape


def bg(c):
    return f'bgcolor="{c}" style="background:{c};background-color:{c};'


def pill(label, kind="muted"):
    fg, back = {"green": (GREEN, GREEN_BG), "pink": (INK, PINK), "muted": (INK, CHIP_BG)}[kind]
    return (f'<span style="display:inline-block;padding:4px 11px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.06em;'
            f'text-transform:uppercase;color:{fg};background:{back};background-color:{back};font-family:{FONT};white-space:nowrap;">{e(label)}</span>')


def para(text, color=INK, size=15, top=0):
    return f'<p style="margin:{top}px 0 0;font-size:{size}px;line-height:1.6;color:{color};font-family:{FONT};">{e(text)}</p>'


def card(heading, inner, tag=None, tag_kind="muted", accent=False):
    t = (f'<td align="right" width="1%" style="width:1%;vertical-align:top;padding-left:12px;white-space:nowrap;">{pill(tag, tag_kind)}</td>'
         if tag else "")
    edge = f"border-left:4px solid {GREEN};" if accent else ""
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {bg(CARD)}border:1px solid {RULE};{edge}border-radius:18px;margin:0 0 14px;">'
            f'<tr><td style="padding:20px 24px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
            f'<td style="font-family:{HEAD};font-size:20px;letter-spacing:.02em;text-transform:uppercase;color:{INK};line-height:1.2;">{e(heading)}</td>{t}'
            f'</tr></table><div style="margin-top:12px;">{inner}</div></td></tr></table>')


def inset(label, value, color=INK):
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {bg(INSET)}border-radius:14px;border:2px solid {RULE};">'
            f'<tr><td style="padding:12px 14px;"><div style="font-size:12px;color:{MUTED};font-family:{FONT};white-space:nowrap;">{e(label)}</div>'
            f'<div style="font-size:22px;font-weight:800;color:{color};font-family:{FONT};margin-top:2px;white-space:nowrap;">{e(str(value))}</div></td></tr></table>')


def hero(h):
    boxes = "".join(f'<td width="50%" style="padding-{"right" if i == 0 else "left"}:5px;">'
                    f'{inset(b["label"], b["value"], GREEN if b.get("green") else INK)}</td>' for i, b in enumerate(h["insets"][:2]))
    color = {"pink": PINK, "green": GREEN, "white": INK}[h.get("figure_color", "pink")]
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {bg(CARD)}border:1px solid {RULE};border-radius:18px;margin:0 0 14px;"><tr><td style="padding:22px 24px 24px;">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td valign="top">'
            f'<div style="color:{PINK};font-size:13px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;margin:0 0 8px;font-family:{FONT};">{e(h["eyebrow"])}</div>'
            f'<div style="font-size:14px;color:{MUTED};font-family:{FONT};">{e(h["kicker"])}</div></td>'
            f'<td width="64" align="right" valign="top"><img src="{LOGO}" width="64" height="64" alt="" style="display:block;width:64px;height:64px;border-radius:16px;"></td></tr></table>'
            f'<div style="font-family:{HEAD};font-size:54px;line-height:1;color:{color};margin:6px 0 10px;">{e(h["figure"])}</div>'
            f'<div style="font-size:17px;color:{INK};font-family:{FONT};">{e(h["line"])}</div>'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:18px 0 0;"><tr>{boxes}</tr></table>'
            f'</td></tr></table>')


def bars(b):
    out = ""
    for x in b["bars"]:
        pct, col = int(x["pct"]), KIND[x["kind"]]
        out += (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 4px;"><tr>'
                f'<td style="font-size:13px;color:{MUTED};font-family:{FONT};">{e(x["label"])}</td>'
                f'<td align="right" style="font-family:{HEAD};font-size:26px;color:{col if x["kind"] == "ours" else MUTED};">{pct}%</td></tr></table>'
                f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="table-layout:fixed;border-radius:6px;overflow:hidden;"><tr>'
                f'<td width="{pct}%" height="14" {bg(col)}width:{pct}%;height:14px;line-height:14px;font-size:1px;">&nbsp;</td>'
                f'<td width="{100 - pct}%" height="14" {bg(INSET)}width:{100 - pct}%;height:14px;line-height:14px;font-size:1px;">&nbsp;</td></tr></table>'
                f'<div style="font-size:12px;color:{MUTED};font-family:{FONT};margin:6px 0 16px;">{e(x["note"])}</div>')
    out += "".join(para(t, MUTED, 13) for t in b.get("text", []))
    return card(b["heading"], out, b.get("tag"), b.get("tag_kind", "muted"))


def ideas(b):
    rows = ""
    for i, x in enumerate(b["items"]):
        line = "" if i == 0 else f"border-top:1px solid {RULE};"
        rows += (f'<tr><td valign="top" width="28" style="width:28px;padding:12px 6px 12px 0;{line}font-family:{HEAD};font-size:22px;color:{MUTED};">{i + 1}</td>'
                 f'<td valign="top" style="padding:12px 0;{line}font-family:{FONT};"><div style="font-size:15px;font-weight:700;line-height:1.35;color:{INK};">{e(x["name"])}</div>'
                 f'<div style="margin-top:3px;font-size:13.5px;line-height:1.5;color:{MUTED};">{e(x["why"])}</div></td>'
                 f'<td valign="top" align="right" width="1%" style="width:1%;padding:12px 0 12px 12px;{line}white-space:nowrap;">{pill(x["verdict"])}</td></tr>')
    return card(b["heading"], f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>')


def road(b):
    cells = ""
    for s in b["stops"]:
        st = s["state"]
        border = PINK if st == "next" else (GREEN_BG if st == "done" else RULE)
        fill = GREEN_BG if st == "done" else INSET
        col = GREEN if st == "done" else (INK if st == "next" else MUTED)
        mark = "&#10003; " if st == "done" else ""
        cells += (f'<td align="center" valign="top" style="padding:0 3px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
                  f'<td align="center" {bg(fill)}border-radius:12px;border:2px solid {border};padding:8px 2px;color:{col};font-family:{FONT};">'
                  f'<div style="font-size:11px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;white-space:nowrap;">{mark}{e(s["when"])}</div>'
                  f'<div style="margin-top:3px;font-size:11px;line-height:1.3;">{e(s["what"])}</div></td></tr></table></td>')
    inner = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="table-layout:fixed;"><tr>{cells}</tr></table>'
             + "".join(para(t, MUTED, 13, 12) for t in b.get("text", [])))
    return card(b["heading"], inner, b.get("tag"), b.get("tag_kind", "green"), accent=True)


def score(b):
    total = sum(p["n"] for p in b["parts"])
    segs = "".join(f'<td width="{p["n"] * 100 / total:.1f}%" height="12" {bg(KIND[p["kind"]])}width:{p["n"] * 100 / total:.1f}%;height:12px;line-height:12px;font-size:1px;">&nbsp;</td>'
                   for p in b["parts"])
    keys = "".join(f'<td style="padding-top:10px;font-size:13px;color:{MUTED};font-family:{FONT};white-space:nowrap;">'
                   f'<span style="display:inline-block;width:9px;height:9px;border-radius:5px;background:{KIND[p["kind"]]};background-color:{KIND[p["kind"]]};margin-right:6px;"></span>'
                   f'<b style="color:{INK};font-size:16px;">{p["n"]}</b> {e(p["label"])}</td>' for p in b["parts"])
    return card(b["heading"], f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="table-layout:fixed;border-radius:6px;overflow:hidden;"><tr>{segs}</tr></table>'
                f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{keys}</tr></table>')


def button(b, primary=True):
    st = (f"background:{GREEN};background-color:{GREEN};color:{PAGE};border:2px solid {GREEN};" if primary
          else f"background:transparent;color:{INK};border:2px solid {INK};")
    return (f'<a href="{e(b["url"])}" style="display:inline-block;{st}font-weight:800;font-size:14px;text-decoration:none;padding:11px 20px;'
            f'border-radius:999px;margin:6px 8px 6px 0;font-family:{FONT};">{e(b["label"])}</a>')


def block(b, buttons):
    t = b["type"]
    if t == "card":
        return card(b["heading"], "".join(para(x, top=0 if i == 0 else 10) for i, x in enumerate(b["text"])), b.get("tag"), b.get("tag_kind", "muted"), b.get("accent", False))
    if t == "quote":
        return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:6px 0 10px;"><tr><td style="padding:4px 6px 0 16px;border-left:3px solid {PINK};">'
                f'<div style="font-size:16px;line-height:1.55;color:{INK};font-family:{FONT};font-style:italic;">\u201c{e(b["text"])}\u201d</div>'
                f'<div style="margin-top:6px;font-size:13px;color:{MUTED};font-family:{FONT};">{e(b["by"])}</div></td></tr></table>')
    if t == "button":
        return f'<div style="margin:0 0 14px;">{button(buttons[0])}</div>'
    return {"bars": bars, "ideas": ideas, "road": road, "score": score}[t](b)


def build(d):
    btns = d["buttons"]
    brand = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 16px;"><tr>'
             f'<td style="vertical-align:middle;"><img src="{LOGO}" width="40" height="40" alt="My Robot Trader" style="display:block;width:40px;height:40px;border-radius:11px;border:2px solid {GREEN};"></td>'
             f'<td align="center" style="vertical-align:middle;"><span style="display:inline-block;padding:5px 12px;border-radius:999px;border:1.5px solid {RULE};color:{INK};font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;font-family:{FONT};">Practice money</span></td>'
             f'<td align="right" style="vertical-align:middle;">{pill("Test update", "green")}</td></tr></table>')
    foot = (f'<div style="padding:16px 6px 0;font-size:12px;line-height:1.6;color:{MUTED};font-family:{FONT};">'
            f'<p style="margin:0 0 8px;">{e(FOOT)}</p>'
            f'<p style="margin:0 0 8px;">{e(WHY)} <a href="{{{{UNSUB_URL}}}}" style="color:{GREEN};font-weight:700;">Unsubscribe</a></p>'
            f'<p style="margin:0;">{e(COMPANY)} <a href="mailto:hello@myrobottrader.com" style="color:{GREEN};">hello@myrobottrader.com</a></p></div>')
    body = (brand + hero(d["hero"]) + "".join(block(b, btns) for b in d["blocks"])
            + f'<div style="margin:4px 0 6px;">{button(btns[0])}{"".join(button(b, False) for b in btns[1:])}</div>' + foot)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light only">
<meta name="supported-color-schemes" content="light only">
<style>:root{{color-scheme:light only;supported-color-schemes:light only}}@media (prefers-color-scheme: dark){{body,.mrt-page{{background:{PAGE} !important;background-color:{PAGE} !important}}}}@media only screen and (max-width:480px){{.mrt-pad{{padding:16px 10px !important}}}}</style>
<title>{e(d["title"])}</title>
</head>
<body {bg(PAGE)}margin:0;padding:0;font-family:{FONT};">
<table role="presentation" class="mrt-page" width="100%" cellpadding="0" cellspacing="0" {bg(PAGE)}"><tr><td align="center" class="mrt-pad" style="padding:28px 16px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;"><tr><td>
{body}
</td></tr></table>
</td></tr></table>
</body>
</html>
"""
    return page, text(d)


def text(d):
    h = d["hero"]
    out = [d["title"].upper(), "", f'{h["eyebrow"]} · {h["kicker"]}', h["figure"], h["line"]]
    out += [f'{b["label"]}: {b["value"]}' for b in h["insets"]] + [""]
    for b in d["blocks"]:
        t = b["type"]
        if t == "button":
            continue
        if t == "quote":
            out += [f'"{b["text"]}"', f'{b["by"]}', ""]
            continue
        out.append(b["heading"].upper() + (f' [{b["tag"]}]' if b.get("tag") else ""))
        if t == "card":
            out += b["text"]
        elif t == "bars":
            out += [f'{x["label"]}: {x["pct"]}%. {x["note"]}' for x in b["bars"]] + b.get("text", [])
        elif t == "ideas":
            out += [f'{i + 1}. {x["name"]} [{x["verdict"]}]: {x["why"]}' for i, x in enumerate(b["items"])]
        elif t == "road":
            out += [f'{"Done" if s["state"] == "done" else "Next" if s["state"] == "next" else "Later"}, {s["when"]}: {s["what"]}' for s in b["stops"]] + b.get("text", [])
        elif t == "score":
            out.append(", ".join(f'{p["n"]} {p["label"]}' for p in b["parts"]))
        out.append("")
    out += [f'{b["label"]}: {b["url"]}' for b in d["buttons"]]
    out += ["", FOOT, "", WHY, "Unsubscribe: {{UNSUB_URL}}", "", COMPANY + " hello@myrobottrader.com"]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    src, outdir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    d = json.loads(src.read_text(encoding="utf-8"))
    page, txt = build(d)
    assert page.count("{{UNSUB_URL}}") == 1 and txt.count("{{UNSUB_URL}}") == 1
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / f'{d["slug"]}.html').write_text(page, encoding="utf-8")
    (outdir / f'{d["slug"]}.txt').write_text(txt, encoding="utf-8")
    print(d["slug"], len(page), len(txt))
