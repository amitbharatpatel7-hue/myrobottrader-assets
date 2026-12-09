# myrobottrader-assets

The public website for **My Robot Trader** (myrobottrader.com), the sister product to My Robot I.S.A.
Served by GitHub Pages from `docs/` on `main`, the same way `myrobotisa-assets` serves myrobotisa.com.

- `docs/index.html`: the home page (black theme of the myrobotisa.com template); the logo is inline SVG.
- `docs/how.html`, `docs/tested.html`: "How we're doing this" and "What we tested" (split out 24 Nov 2026).
- `docs/site.css`, `docs/menu.js`: shared styles and the side menu (fixed on wide screens, a drawer with a
  bottom-left button on phones, as on myrobotisa.com). A new page needs a row in each page's `<nav class="side">`.
- `docs/avatar.png`: the logo (favicon and share image). Since 24 Nov 2026 the robot has two candlesticks for
  eyes; the PNG is a 512px render of the inline SVG in `index.html`, so change both together.
- `docs/CNAME`: the custom domain.

Sign-ups go to `public.trader_updates` in the "Sites & ops" Supabase project through the
`join_trader_updates` RPC: a separate list from the My Robot I.S.A. waitlist. The form only saves on
myrobottrader.com; anywhere else it says "Preview only".

No results, prices or performance claims go on this site while the strategy is in testing.

The "How we're doing this" page (24 Nov 2026) carries three lines Amit chose, cut to fit that rule: no
trade record, no figures. Its counts (eighteen ideas, thirteen failed; `how.html` also carries "How a day works" (`day.js`, added 26 Nov 2026): an illustration of the rules drawn step by step, with made-up lines and no money figures, also on the list for the lawyer; the count also appears in the "Why not just download a trading skill?" section of `how.html`, added 25 Nov 2026, which names no other project and is on the list for the lawyer) come from `day-trade-lab/reports/ideas.json`
and must be changed here when that list changes. The "What we tested" page is the same
eighteen rows in plain words with no figures; add or move a row here whenever the lab's list changes. "No signals" was left out until a lawyer has looked at it.

## Update emails (3 Dec 2026)

People on the sign-up list get an email when an idea is retired or passes. Nothing sends by itself.

- `ops/updates/<slug>.json` is one update's words; `python3 ops/build_update.py ops/updates/<slug>.json out/` builds the
  HTML and plain text (layout v2 from 4 Dec 2026: big headline figure, "Can I buy it?", bars and tiles, modelled on the My Robot I.S.A. member emails; black theme, the site's colours). `ops/updates/sent/` keeps exactly what went out on 3 Dec (v1 layout); `ops/updates/previews/` holds previews. Both carry `{{UNSUB_URL}}`.
- The built email is stored as a row in `public.trader_issues`. **It can only be sent once `approved_at` is set, and that
  is set only on Amit's "send".**
- The `trader-update-send` function (source in `ops/supabase/functions/`) sends an approved issue to everyone who was on
  the list when it was approved, once each (`public.trader_sends`), from `hello@myrobottrader.com` through Resend.
- Every email links to `docs/unsubscribe/`, which calls `trader-unsubscribe`; mail apps' one-click unsubscribe uses the
  same function. The function refuses to send if that page is not live.
- Database changes: `ops/supabase/2026-12-03-trader-updates-send.sql` (applied 3 Dec 2026, additive).
