-- Agent wallet: instant top-up, commission on confirmation, cancellation with commission taken back. No credit.
alter table public.payments drop constraint payments_kind_check;
alter table public.payments add constraint payments_kind_check check (kind in ('visa','passport','car','link','agent_wallet'));
alter table public.agent_wallet_ledger drop constraint agent_wallet_ledger_kind_check;
alter table public.agent_wallet_ledger add constraint agent_wallet_ledger_kind_check check (kind in ('recharge','booking','refund','adjust','commission','commission_reversal'));
-- one Razorpay payment can be added to a wallet only once, by hand or automatically
create unique index if not exists agent_wallet_ledger_recharge_ref on public.agent_wallet_ledger (ref) where kind='recharge' and ref is not null;
alter table public.agent_bookings add column if not exists commission_amount numeric not null default 0 check (commission_amount >= 0);
alter table public.agent_bookings add column if not exists refund_amount numeric check (refund_amount >= 0);
alter table public.agent_bookings add column if not exists cancelled_at timestamptz;

create table if not exists public.agent_commission_rates (
  service text primary key check (service in ('flight','hotel','holiday','visa','cruise','transfer','other')),
  kind text not null default 'pct' check (kind in ('pct','flat')),
  value numeric not null default 0 check (value >= 0 and (kind='flat' or value <= 50)),
  updated_at timestamptz not null default now());
insert into public.agent_commission_rates(service) values ('flight'),('hotel'),('holiday'),('visa'),('cruise'),('transfer'),('other') on conflict do nothing;
alter table public.agent_commission_rates enable row level security;
revoke all on public.agent_commission_rates from anon, authenticated;
grant select, update on public.agent_commission_rates to authenticated;
create policy "admin or approved agent reads rates" on public.agent_commission_rates for select to authenticated
  using (public.is_admin() or exists (select 1 from public.agents a where a.user_id=(select auth.uid()) and a.status='approved'));
create policy "admin updates rates" on public.agent_commission_rates for update to authenticated using (public.is_admin()) with check (public.is_admin());

create or replace function public.agent_wallets(p_agent uuid default auth.uid())
returns json language sql stable security definer set search_path to 'public' as $function$
  select case when p_agent = auth.uid() or public.is_admin() then json_build_object(
    'cash', coalesce((select sum(amount) from agent_wallet_ledger where agent_id=p_agent and wallet='cash'),0),
    'commission_fy', coalesce((select sum(amount) from agent_wallet_ledger where agent_id=p_agent and kind in ('commission','commission_reversal')
       and created_at at time zone 'Asia/Kolkata' >= date_trunc('year', (now() at time zone 'Asia/Kolkata') - interval '3 months') + interval '3 months'),0))
  else null end;
$function$;

-- called only by the payments function after Razorpay has confirmed the payment; safe to call again
create or replace function public.agent_wallet_topup(p_payment uuid)
returns boolean language plpgsql security definer set search_path to 'public' as $function$
declare p record; n int;
begin
  select * into p from payments where id=p_payment and kind='agent_wallet' and status='paid' and rzp_payment_id is not null;
  if p is null then raise exception 'no paid wallet top-up found'; end if;
  insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by)
    values (p.user_id,'cash',p.amount,'recharge',left(p.rzp_payment_id,60),'Paid online',  'razorpay')
    on conflict (ref) where kind='recharge' and ref is not null do nothing;
  get diagnostics n = row_count;
  return n = 1;
end $function$;
revoke all on function public.agent_wallet_topup(uuid) from public, anon, authenticated;
grant execute on function public.agent_wallet_topup(uuid) to service_role;

drop function if exists public.admin_agent_confirm(uuid,numeric,text,text);
create function public.admin_agent_confirm(p_booking uuid, p_net numeric, p_from text, p_notes text, p_commission numeric default 0)
returns json language plpgsql security definer set search_path to 'public' as $function$
declare b record; r text; com numeric := round(coalesce(p_commission,0),2); me text := (select email from auth.users where id=auth.uid());
begin
  if not public.is_admin() then raise exception 'admins only'; end if;
  if p_net is null or p_net <= 0 then raise exception 'enter the net amount'; end if;
  if p_from is distinct from 'cash' then raise exception 'agents have no credit: only the prepaid wallet can be used'; end if;
  if com < 0 or com > p_net * 0.5 then raise exception 'check the commission: it cannot be more than half of the net amount'; end if;
  select * into b from agent_bookings where id=p_booking for update;
  if b is null then raise exception 'booking not found'; end if;
  if b.status not in ('new','quoted') then raise exception 'this booking is already %', b.status; end if;
  perform pg_advisory_xact_lock(hashtext('aw'||b.agent_id::text));
  if coalesce((select sum(amount) from agent_wallet_ledger where agent_id=b.agent_id and wallet='cash'),0) < p_net then raise exception 'not enough balance in the agent wallet'; end if;
  r := 'AB-'||upper(substr(b.id::text,1,6));
  insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by) values (b.agent_id,'cash',-p_net,'booking',r,initcap(b.service)||' booking',me);
  if com > 0 then
    insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by) values (b.agent_id,'cash',com,'commission',r,'Commission on '||b.service||' booking',me);
  end if;
  update agent_bookings set status='confirmed', net_amount=p_net, commission_amount=com, paid_from='cash', admin_notes=left(coalesce(p_notes,admin_notes),1000), updated_at=now() where id=p_booking;
  return public.agent_wallets(b.agent_id);
end $function$;
revoke all on function public.admin_agent_confirm(uuid,numeric,text,text,numeric) from public, anon;
grant execute on function public.admin_agent_confirm(uuid,numeric,text,text,numeric) to authenticated, service_role;

create or replace function public.admin_agent_cancel(p_booking uuid, p_refund numeric, p_take_back numeric default null)
returns json language plpgsql security definer set search_path to 'public' as $function$
declare b record; r text; ref_ numeric := round(coalesce(p_refund,0),2); tb numeric; bal numeric; me text := (select email from auth.users where id=auth.uid());
begin
  if not public.is_admin() then raise exception 'admins only'; end if;
  select * into b from agent_bookings where id=p_booking for update;
  if b is null then raise exception 'booking not found'; end if;
  if b.status <> 'confirmed' then raise exception 'only a confirmed booking can be cancelled with a refund'; end if;
  tb := round(coalesce(p_take_back,b.commission_amount),2);
  if ref_ < 0 or ref_ > b.net_amount then raise exception 'the refund must be between 0 and %', b.net_amount; end if;
  if tb < 0 or tb > b.commission_amount then raise exception 'the commission taken back must be between 0 and %', b.commission_amount; end if;
  perform pg_advisory_xact_lock(hashtext('aw'||b.agent_id::text));
  select coalesce(sum(amount),0) into bal from agent_wallet_ledger where agent_id=b.agent_id and wallet='cash';
  if bal + ref_ - tb < 0 then raise exception 'the wallet is short by ₹% to take the commission back: ask the agent to add money first, or take back less', tb - ref_ - bal; end if;
  r := 'AB-'||upper(substr(b.id::text,1,6));
  if ref_ > 0 then insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by) values (b.agent_id,'cash',ref_,'refund',r,'Refund on cancelled '||b.service||' booking',me); end if;
  if tb > 0 then insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by) values (b.agent_id,'cash',-tb,'commission_reversal',r,'Commission taken back on cancellation',me); end if;
  update agent_bookings set status='cancelled', refund_amount=ref_, commission_amount=b.commission_amount-tb, cancelled_at=now(), updated_at=now() where id=p_booking;
  return public.agent_wallets(b.agent_id);
end $function$;
revoke all on function public.admin_agent_cancel(uuid,numeric,numeric) from public, anon;
grant execute on function public.admin_agent_cancel(uuid,numeric,numeric) to authenticated, service_role;
