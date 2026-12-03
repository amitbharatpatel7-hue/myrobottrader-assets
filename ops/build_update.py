"""Build one My Robot Trader update email (HTML + plain text) from ops/updates/<slug>.json.

    python3 ops/build_update.py ops/updates/<slug>.json out_dir

Writes <slug>.html and <slug>.txt. Both carry {{UNSUB_URL}}, which trader-update-send replaces per subscriber.
Black theme, the same colours as myrobottrader.com (docs/site.css). The shared lms_email.py has no black
member theme (its black was retired to "Petrol" for internal mail on 21 Nov 2026), so this is a small builder
of its own, with the same dark-mode guards: `light only` in both metas and :root, and a bgcolor attribute
beside every inline background.
"""
import html, json, pathlib, sys

PAGE, CARD, RULE, GREEN, PINK, INK, MUTED = "#0B0B0D", "#17171B", "#2E2E36", "#00E87A", "#EA00AB", "#FFFFFF", "#B4B4BF"
FONT = "Poppins,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
HEAD = "Impact,'Anton','Arial Narrow Bold',sans-serif"
FOOT = ("Not financial advice. This is education about building and testing software. My Robot Trader is in testing on "
        "practice money and isn't for sale. Day trading is high risk and you can lose money quickly. What a system did in a "
        "test, ours included, says nothing about what it will do next.")
COMPANY = "My Robot Trader is a trading name of Night Shift Labs Ltd, registered in England and Wales, company number 17591971."
WHY = "You're getting this because you signed up for updates at myrobottrader.com."
e = html.escape


def bg(c): return f'bgcolor="{c}" style="background:{c};background-color:{c};'


def tag(label, kind):
    fg, back = (PAGE, GREEN) if kind == "green" else (INK, "#3A3A44")
    return (f'<span style="display:inline-block;padding:4px 11px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.06em;'
            f'text-transform:uppercase;color:{fg};background:{back};background-color:{back};font-family:{FONT};white-space:nowrap;">{e(label)}</span>')


def card(c):
    t = f'<td align="right" width="1%" style="width:1%;vertical-align:top;padding-left:12px;white-space:nowrap;">{tag(c["tag"], c.get("tag_kind", "muted"))}</td>' if c.get("tag") else ""
    body = "".join(f'<p style="margin:10px 0 0;font-size:15px;line-height:1.6;color:{INK};font-family:{FONT};">{e(p)}</p>' for p in c["body"])
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {bg(CARD)}border:1px solid {RULE};border-radius:18px;margin:0 0 14px;">'
            f'<tr><td style="padding:20px 24px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
            f'<td style="font-family:{HEAD};font-size:20px;font-weight:400;letter-spacing:.02em;text-transform:uppercase;color:{INK};line-height:1.2;">{e(c["heading"])}</td>{t}'
            f'</tr></table>{body}</td></tr></table>')


def build(d):
    intro = "".join(f'<p style="margin:10px 0 0;font-size:15px;line-height:1.6;color:{MUTED};font-family:{FONT};">{e(p)}</p>' for p in d["intro"])
    b = d["button"]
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
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;">
<tr><td>
<table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 16px;"><tr>
<td width="40" style="width:40px;"><img src="https://myrobottrader.com/avatar.png" width="40" height="40" alt="" style="display:block;width:40px;height:40px;border-radius:11px;border:2px solid {GREEN};"></td>
<td style="padding-left:10px;font-family:{HEAD};font-size:22px;letter-spacing:.02em;text-transform:uppercase;color:{INK};">My Robot <span style="color:{PINK};">Trader</span></td>
</tr></table>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" {bg(CARD)}border:1px solid {RULE};border-radius:18px;margin:0 0 14px;"><tr><td style="padding:24px 26px;">
<div style="color:{PINK};font-size:13px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;margin:0 0 8px;font-family:{FONT};">{e(d["eyebrow"])}</div>
<div style="font-family:{HEAD};font-size:32px;font-weight:400;letter-spacing:.01em;text-transform:uppercase;line-height:1.08;color:{INK};">{e(d["title"])}</div>
{intro}
</td></tr></table>
{"".join(card(c) for c in d["cards"])}
<div style="margin:4px 0 6px;"><a href="{e(b["url"])}" style="display:inline-block;background:{GREEN};background-color:{GREEN};color:{PAGE};border:2px solid {GREEN};font-weight:800;font-size:14px;text-decoration:none;padding:11px 20px;border-radius:999px;font-family:{FONT};">{e(b["label"])}</a></div>
<p style="margin:16px 6px 0;font-size:15px;line-height:1.6;color:{INK};font-family:{FONT};">{e(d["signoff"])}</p>
<div style="padding:18px 6px 0;font-size:12px;line-height:1.6;color:{MUTED};font-family:{FONT};">
<p style="margin:0 0 8px;">{e(FOOT)}</p>
<p style="margin:0 0 8px;">{e(WHY)} <a href="{{{{UNSUB_URL}}}}" style="color:{GREEN};font-weight:700;">Unsubscribe</a></p>
<p style="margin:0;">{e(COMPANY)} <a href="mailto:hello@myrobottrader.com" style="color:{GREEN};">hello@myrobottrader.com</a></p>
</div>
</td></tr>
</table>
</td></tr></table>
</body>
</html>
"""
    lines = [d["title"].upper(), ""] + d["intro"] + [""]
    for c in d["cards"]:
        lines += [c["heading"] + (f' [{c["tag"]}]' if c.get("tag") else "")] + c["body"] + [""]
    lines += [f'{b["label"]}: {b["url"]}', "", d["signoff"], "", FOOT, "", WHY, "Unsubscribe: {{UNSUB_URL}}", "", COMPANY + " hello@myrobottrader.com"]
    return page, "\n".join(lines) + "\n"


if __name__ == "__main__":
    src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    d = json.loads(src.read_text(encoding="utf-8"))
    page, text = build(d)
    assert page.count("{{UNSUB_URL}}") == 1 and text.count("{{UNSUB_URL}}") == 1
    out.mkdir(parents=True, exist_ok=True)
    (out / f'{d["slug"]}.html').write_text(page, encoding="utf-8")
    (out / f'{d["slug"]}.txt').write_text(text, encoding="utf-8")
    print(d["slug"], len(page), len(text))
