-- Agent wallet: instant top-up, commission on confirmation, cancellation with commission taken back. No credit.
-- Two balances: 'cash' (money the agent added) and 'commission' (earned). A booking can use either one or both together.
alter table public.payments drop constraint payments_kind_check;
alter table public.payments add constraint payments_kind_check check (kind in ('visa','passport','car','link','agent_wallet'));
alter table public.agent_wallet_ledger drop constraint agent_wallet_ledger_kind_check;
alter table public.agent_wallet_ledger add constraint agent_wallet_ledger_kind_check check (kind in ('recharge','booking','refund','adjust','commission','commission_reversal'));
-- one Razorpay payment can be added to a wallet only once, by hand or automatically
create unique index if not exists agent_wallet_ledger_recharge_ref on public.agent_wallet_ledger (ref) where kind='recharge' and ref is not null;
alter table public.agent_bookings add column if not exists commission_amount numeric not null default 0 check (commission_amount >= 0);
alter table public.agent_bookings add column if not exists refund_amount numeric check (refund_amount >= 0);
alter table public.agent_bookings add column if not exists cancelled_at timestamptz;
alter table public.agent_bookings add column if not exists pay_with text not null default 'both' check (pay_with in ('both','cash','commission'));
alter table public.agent_bookings add column if not exists paid_cash numeric not null default 0 check (paid_cash >= 0);
alter table public.agent_bookings add column if not exists paid_commission numeric not null default 0 check (paid_commission >= 0);
alter table public.agent_bookings drop constraint agent_bookings_paid_from_check;
alter table public.agent_bookings add constraint agent_bookings_paid_from_check check (paid_from in ('both','cash','commission'));
alter table public.agent_wallet_ledger drop constraint agent_wallet_ledger_wallet_check;
alter table public.agent_wallet_ledger add constraint agent_wallet_ledger_wallet_check check (wallet in ('cash','commission'));
-- an agent can only send a request; money fields are set by the office functions
drop policy "approved agent requests booking" on public.agent_bookings;
create policy "approved agent requests booking" on public.agent_bookings for insert to authenticated with check (
  agent_id=(select auth.uid()) and status='new' and net_amount is null and paid_from is null and admin_notes is null
  and commission_amount=0 and refund_amount is null and cancelled_at is null and paid_cash=0 and paid_commission=0
  and exists (select 1 from public.agents a where a.user_id=(select auth.uid()) and a.status='approved'));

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
    'commission', coalesce((select sum(amount) from agent_wallet_ledger where agent_id=p_agent and wallet='commission'),0),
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
declare b record; r text; cash numeric; cb numeric; uc numeric := 0; uw numeric := 0; com numeric := round(coalesce(p_commission,0),2); me text := (select email from auth.users where id=auth.uid());
begin
  if not public.is_admin() then raise exception 'admins only'; end if;
  if p_net is null or p_net <= 0 then raise exception 'enter the net amount'; end if;
  if p_from is null or p_from not in ('both','cash','commission') then raise exception 'agents have no credit: only the prepaid wallet and commission can be used'; end if;
  if com < 0 or com > p_net * 0.5 then raise exception 'check the commission: it cannot be more than half of the net amount'; end if;
  select * into b from agent_bookings where id=p_booking for update;
  if b is null then raise exception 'booking not found'; end if;
  if b.status not in ('new','quoted') then raise exception 'this booking is already %', b.status; end if;
  perform pg_advisory_xact_lock(hashtext('aw'||b.agent_id::text));
  select coalesce(sum(amount) filter (where wallet='cash'),0), coalesce(sum(amount) filter (where wallet='commission'),0) into cash, cb from agent_wallet_ledger where agent_id=b.agent_id;
  -- both together: commission first, the rest from the wallet
  if p_from in ('both','commission') then uc := greatest(least(cb,p_net),0); end if;
  if p_from in ('both','cash') then uw := p_net - uc; end if;
  if uc + uw < p_net or uw > cash then raise exception 'not enough balance: wallet ₹%, commission ₹%', cash, cb; end if;
  r := 'AB-'||upper(substr(b.id::text,1,6));
  if uw > 0 then insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by) values (b.agent_id,'cash',-uw,'booking',r,initcap(b.service)||' booking',me); end if;
  if uc > 0 then insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by) values (b.agent_id,'commission',-uc,'booking',r,initcap(b.service)||' booking',me); end if;
  if com > 0 then
    insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by) values (b.agent_id,'commission',com,'commission',r,'Commission on '||b.service||' booking',me);
  end if;
  update agent_bookings set status='confirmed', net_amount=p_net, commission_amount=com, paid_from=p_from, paid_cash=uw, paid_commission=uc, admin_notes=left(coalesce(p_notes,admin_notes),1000), updated_at=now() where id=p_booking;
  return public.agent_wallets(b.agent_id);
end $function$;
revoke all on function public.admin_agent_confirm(uuid,numeric,text,text,numeric) from public, anon;
grant execute on function public.admin_agent_confirm(uuid,numeric,text,text,numeric) to authenticated, service_role;

create or replace function public.admin_agent_cancel(p_booking uuid, p_refund numeric, p_take_back numeric default null)
returns json language plpgsql security definer set search_path to 'public' as $function$
declare b record; r text; ref_ numeric := round(coalesce(p_refund,0),2); tb numeric; cash numeric; cb numeric; rw numeric; rc numeric; tc numeric; me text := (select email from auth.users where id=auth.uid());
begin
  if not public.is_admin() then raise exception 'admins only'; end if;
  select * into b from agent_bookings where id=p_booking for update;
  if b is null then raise exception 'booking not found'; end if;
  if b.status <> 'confirmed' then raise exception 'only a confirmed booking can be cancelled with a refund'; end if;
  tb := round(coalesce(p_take_back,b.commission_amount),2);
  if ref_ < 0 or ref_ > b.net_amount then raise exception 'the refund must be between 0 and %', b.net_amount; end if;
  if tb < 0 or tb > b.commission_amount then raise exception 'the commission taken back must be between 0 and %', b.commission_amount; end if;
  perform pg_advisory_xact_lock(hashtext('aw'||b.agent_id::text));
  select coalesce(sum(amount) filter (where wallet='cash'),0), coalesce(sum(amount) filter (where wallet='commission'),0) into cash, cb from agent_wallet_ledger where agent_id=b.agent_id;
  -- the refund goes back where the money came from: wallet first, then commission
  rw := least(ref_, b.paid_cash); rc := ref_ - rw;
  -- commission is taken back from the commission balance, any shortfall from the wallet
  tc := greatest(least(tb, cb + rc),0);
  if cash + rw < tb - tc then raise exception 'the balance is short by ₹% to take the commission back: ask the agent to add money first, or take back less', tb - tc - cash - rw; end if;
  r := 'AB-'||upper(substr(b.id::text,1,6));
  if rw > 0 then insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by) values (b.agent_id,'cash',rw,'refund',r,'Refund on cancelled '||b.service||' booking',me); end if;
  if rc > 0 then insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by) values (b.agent_id,'commission',rc,'refund',r,'Refund on cancelled '||b.service||' booking',me); end if;
  if tc > 0 then insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by) values (b.agent_id,'commission',-tc,'commission_reversal',r,'Commission taken back on cancellation',me); end if;
  if tb > tc then insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by) values (b.agent_id,'cash',tc-tb,'commission_reversal',r,'Commission taken back on cancellation',me); end if;
  update agent_bookings set status='cancelled', refund_amount=ref_, commission_amount=b.commission_amount-tb, cancelled_at=now(), updated_at=now() where id=p_booking;
  return public.agent_wallets(b.agent_id);
end $function$;
revoke all on function public.admin_agent_cancel(uuid,numeric,numeric) from public, anon;
grant execute on function public.admin_agent_cancel(uuid,numeric,numeric) to authenticated, service_role;

-- manual office entry: money goes to the wallet; the commission balance can only be adjusted
create or replace function public.admin_agent_wallet(p_agent uuid, p_wallet text, p_amount numeric, p_kind text, p_ref text, p_note text)
returns json language plpgsql security definer set search_path to 'public' as $function$
declare me text := (select email from auth.users where id=auth.uid());
begin
  if not public.is_admin() then raise exception 'admins only'; end if;
  if p_wallet is null or p_wallet not in ('cash','commission') then raise exception 'agents have no credit: only the prepaid wallet and commission can be used'; end if;
  if p_wallet = 'commission' and p_kind <> 'adjust' then raise exception 'commission can only be adjusted here'; end if;
  if p_kind not in ('recharge','refund','adjust') then raise exception 'choose recharge, refund or adjustment'; end if;
  perform pg_advisory_xact_lock(hashtext('aw'||p_agent::text));
  if p_ref is not null and exists (select 1 from agent_wallet_ledger where agent_id=p_agent and ref=left(p_ref,60) and kind=p_kind and wallet=p_wallet) then
    raise exception 'an entry with this reference already exists';
  end if;
  if p_amount < 0 and coalesce((select sum(amount) from agent_wallet_ledger where agent_id=p_agent and wallet=p_wallet),0) + p_amount < 0 then
    raise exception 'the balance cannot go below zero';
  end if;
  insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by) values (p_agent,p_wallet,p_amount,p_kind,left(p_ref,60),left(p_note,200),me);
  return public.agent_wallets(p_agent);
end $function$;
