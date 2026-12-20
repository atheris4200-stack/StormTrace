-- supabase/schema.sql
-- Optional zero-login, zero-personal-data tables for STORMTRACE on Vercel.
-- Run this once in your Supabase SQL Editor.

create table if not exists public.anonymous_submissions (
  id bigint generated always as identity primary key,
  case_id text not null,
  chosen_label text not null,
  matches_expected boolean not null,
  created_at timestamptz not null default now()
);

create table if not exists public.coach_audit_events (
  id bigint generated always as identity primary key,
  mode text not null check (mode in ('coach', 'tutor')),
  hash text not null,
  source text not null,
  reason_code text not null,
  model text not null default '',
  created_at timestamptz not null default now()
);

-- Enable Row Level Security; server-side Vercel API uses SUPABASE_SERVICE_ROLE_KEY.
alter table public.anonymous_submissions enable row level security;
alter table public.coach_audit_events enable row level security;

-- Optional aggregate read policy (no personal data, no student free text).
drop policy if exists "Public can read aggregate submissions" on public.anonymous_submissions;
create policy "Public can read aggregate submissions"
  on public.anonymous_submissions
  for select
  using (true);
