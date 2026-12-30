-- Agent wallet money comes only by UPI (own bank QR / UPI ID) or bank transfer. The office checks the bank and approves each request.
create table public.agent_pay_details (
  id int primary key default 1 check (id = 1),
  payee text not null, upi_id text, qr text check (qr is null or qr like 'data:image/%'),
  bank text, branch text, ifsc text check (ifsc is null or ifsc ~ '^[A-Z]{4}0[A-Z0-9]{6}$'), account_type text,
  account_no text check (account_no is null or account_no ~ '^[0-9]{6,20}$'),
  updated_at timestamptz not null default now());
alter table public.agent_pay_details enable row level security;
revoke all on public.agent_pay_details from anon, authenticated;
grant select, update on public.agent_pay_details to authenticated;
create policy "approved agents and office read pay details" on public.agent_pay_details for select to authenticated using (
  (select public.is_admin()) or exists (select 1 from public.agents a where a.user_id=(select auth.uid()) and a.status='approved'));
create policy "office updates pay details" on public.agent_pay_details for update to authenticated using ((select public.is_admin())) with check ((select public.is_admin()));

create table public.agent_topup_requests (
  id uuid primary key default gen_random_uuid(),
  agent_id uuid not null references public.agents(user_id) on delete cascade,
  amount numeric not null check (amount between 1000 and 500000),
  method text not null check (method in ('upi','bank')),
  utr text not null check (utr ~ '^[A-Z0-9]{10,30}$'),
  status text not null default 'pending' check (status in ('pending','approved','rejected')),
  credited numeric check (credited > 0), note text check (length(note) <= 200),
  created_at timestamptz not null default now(), decided_at timestamptz, decided_by text);
-- one bank reference can be used only once, by any agent
create unique index agent_topup_utr on public.agent_topup_requests (utr) where status <> 'rejected';
create index agent_topup_agent on public.agent_topup_requests (agent_id, created_at desc);
alter table public.agent_topup_requests enable row level security;
revoke all on public.agent_topup_requests from anon, authenticated;
grant select on public.agent_topup_requests to authenticated;
create policy "agent reads own top-ups, office reads all" on public.agent_topup_requests for select to authenticated using (agent_id=(select auth.uid()) or (select public.is_admin()));

create function public.agent_topup_request(p_amount numeric, p_method text, p_utr text)
returns uuid language plpgsql security definer set search_path to 'public' as $function$
declare me uuid := auth.uid(); u text := upper(regexp_replace(coalesce(p_utr,''),'[^A-Za-z0-9]','','g')); r uuid;
begin
  if not exists (select 1 from agents where user_id=me and status='approved') then raise exception 'only approved agents can add money'; end if;
  if p_amount is null or p_amount < 1000 or p_amount > 500000 then raise exception 'enter an amount between ₹1,000 and ₹5,00,000'; end if;
  if p_method is null or p_method not in ('upi','bank') then raise exception 'choose UPI or bank transfer'; end if;
  if u !~ '^[A-Z0-9]{10,30}$' or (p_method='upi' and u !~ '^[0-9]{12}$') then raise exception 'check the reference number: a UPI reference has 12 digits'; end if;
  perform pg_advisory_xact_lock(hashtext('at'||me::text));
  if (select count(*) from agent_topup_requests where agent_id=me and status='pending') >= 5 then raise exception 'you already have 5 payments waiting: please wait for us to check them'; end if;
  if exists (select 1 from agent_topup_requests where utr=u and status<>'rejected') or exists (select 1 from agent_wallet_ledger where kind='recharge' and ref=u) then raise exception 'this reference number has already been used'; end if;
  insert into agent_topup_requests(agent_id,amount,method,utr) values (me,round(p_amount,2),p_method,u) returning id into r;
  return r;
end $function$;
revoke all on function public.agent_topup_request(numeric,text,text) from public, anon;
grant execute on function public.agent_topup_request(numeric,text,text) to authenticated;

-- the office approves with the amount actually seen in the bank, or rejects with a reason
create function public.admin_topup_decide(p_id uuid, p_approve boolean, p_amount numeric, p_note text)
returns json language plpgsql security definer set search_path to 'public' as $function$
declare t record; me text := (select email from auth.users where id=auth.uid());
begin
  if not public.is_admin() then raise exception 'admins only'; end if;
  select * into t from agent_topup_requests where id=p_id for update;
  if t is null then raise exception 'request not found'; end if;
  if t.status <> 'pending' then raise exception 'this request is already %', t.status; end if;
  if p_approve is null then raise exception 'choose approve or reject'; end if;
  if p_approve then
    if p_amount is null or p_amount <= 0 or p_amount > 500000 then raise exception 'enter the amount received in the bank'; end if;
    perform pg_advisory_xact_lock(hashtext('aw'||t.agent_id::text));
    insert into agent_wallet_ledger(agent_id,wallet,amount,kind,ref,note,created_by)
      values (t.agent_id,'cash',round(p_amount,2),'recharge',t.utr,case t.method when 'upi' then 'UPI payment' else 'Bank transfer' end,me);
  elsif length(trim(coalesce(p_note,''))) < 3 then raise exception 'write the reason for the agent';
  end if;
  update agent_topup_requests set status=case when p_approve then 'approved' else 'rejected' end, credited=case when p_approve then round(p_amount,2) end,
    note=nullif(left(trim(coalesce(p_note,'')),200),''), decided_at=now(), decided_by=me where id=p_id;
  return public.agent_wallets(t.agent_id);
end $function$;
revoke all on function public.admin_topup_decide(uuid,boolean,numeric,text) from public, anon;
grant execute on function public.admin_topup_decide(uuid,boolean,numeric,text) to authenticated;
