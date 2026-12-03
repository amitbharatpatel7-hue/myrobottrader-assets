-- My Robot Trader update emails (3 Dec 2026). Additive only: nothing is dropped or rewritten.
-- Applied to the "Sites & ops" Supabase project. Both new tables are service-role only (RLS on, no policies, no grants).

-- A random token per sign-up, so an unsubscribe link can't be guessed and never carries the email address.
alter table public.trader_updates add column if not exists unsub_token uuid not null default gen_random_uuid();
create unique index if not exists trader_updates_unsub_token_key on public.trader_updates (unsub_token);

-- One row per update email. Nothing is sent until approved_at is set, and that is set only on Amit's "send".
create table if not exists public.trader_issues (
  slug        text primary key check (slug ~ '^[a-z0-9-]{3,60}$'),
  subject     text not null,
  html        text not null,      -- carries {{UNSUB_URL}} where the unsubscribe link goes
  body_text   text not null,      -- plain-text alternative, same placeholder
  approved_at timestamptz,
  created_at  timestamptz not null default now()
);

-- One row per (update, subscriber): the claim that stops anyone being sent the same update twice.
create table if not exists public.trader_sends (
  issue_slug    text   not null references public.trader_issues (slug),
  subscriber_id bigint not null references public.trader_updates (id) on delete cascade,
  sent_at       timestamptz not null default now(),
  resend_id     text,
  primary key (issue_slug, subscriber_id)
);

alter table public.trader_issues enable row level security;
alter table public.trader_sends  enable row level security;
revoke all on public.trader_issues, public.trader_sends from anon, authenticated;
