-- The office can set an agent's own group fare margin while approving, before the agent's first login.
alter table public.agent_applications add column fare_pct numeric check (fare_pct between 0 and 25), add column fare_flat numeric check (fare_flat between 0 and 5000);
grant update (fare_pct, fare_flat) on public.agent_applications to authenticated;
create policy "admin sets fare margin" on public.agent_applications for update to authenticated using (public.is_admin()) with check (public.is_admin());
-- agent_claim now also copies fare_pct and fare_flat to agent_fare_margins at the first login.
