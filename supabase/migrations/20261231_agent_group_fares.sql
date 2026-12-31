-- Group fares for approved B2B agents only. Customers never get this data: every read goes through the agent-fares function.
create table public.agent_fare_settings (
  id int primary key default 1 check (id=1),
  live boolean not null default false,
  markup_pct numeric not null default 0 check (markup_pct between 0 and 25),
  markup_flat numeric not null default 0 check (markup_flat between 0 and 5000),
  daily_limit int not null default 40 check (daily_limit between 1 and 500),
  base_url text,
  updated_at timestamptz not null default now());
insert into public.agent_fare_settings(id) values (1);
alter table public.agent_fare_settings enable row level security;
revoke all on public.agent_fare_settings from anon, authenticated;
grant select, update on public.agent_fare_settings to authenticated;
create policy "admin reads fare settings" on public.agent_fare_settings for select to authenticated using (public.is_admin());
create policy "admin updates fare settings" on public.agent_fare_settings for update to authenticated using (public.is_admin()) with check (public.is_admin());
create table public.agent_fare_cache (k text primary key, data jsonb not null, at timestamptz not null default now());
alter table public.agent_fare_cache enable row level security;
revoke all on public.agent_fare_cache from anon, authenticated;
create table public.agent_fare_searches (id bigint generated always as identity primary key, user_id uuid not null, k text not null, upstream boolean not null, at timestamptz not null default now());
create index on public.agent_fare_searches (user_id, at);
alter table public.agent_fare_searches enable row level security;
revoke all on public.agent_fare_searches from anon, authenticated;
grant all on public.agent_fare_settings, public.agent_fare_cache, public.agent_fare_searches to service_role;
-- Then: functions admin_fare_login_set, admin_fare_login_state (office) and agent_fare_login (server only) keep the supplier login in Vault (migration agent_fare_login).
