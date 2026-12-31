-- Our group fare margin for one agent. No row = the standard margin. Kept apart from public.agents because agents can read their own row there.
create table public.agent_fare_margins (
  agent_id uuid primary key references public.agents(user_id) on delete cascade,
  markup_pct numeric not null default 0 check (markup_pct between 0 and 25),
  markup_flat numeric not null default 0 check (markup_flat between 0 and 5000),
  updated_at timestamptz not null default now());
alter table public.agent_fare_margins enable row level security;
revoke all on public.agent_fare_margins from anon, authenticated;
grant select, insert, update, delete on public.agent_fare_margins to authenticated;
create policy "admin manages agent fare margins" on public.agent_fare_margins for all to authenticated using (public.is_admin()) with check (public.is_admin());
grant all on public.agent_fare_margins to service_role;
