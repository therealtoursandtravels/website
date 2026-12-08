-- Host a Group Trip: customers post a trip, the office approves it, others ask to join.
-- Public sees approved upcoming trips only (no phone/email). Hosts see requests without contact details.
-- Office admins (is_admin()) see and update everything.

create table public.group_trips (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  host_name text not null check (char_length(host_name) between 2 and 60),
  host_city text check (char_length(host_city) <= 60),
  phone text check (char_length(phone) <= 20),
  email text check (char_length(email) <= 160),
  title text not null check (char_length(title) between 5 and 80),
  destination text not null check (char_length(destination) between 2 and 120),
  start_date date not null,
  days int not null check (days between 1 and 45),
  group_size int not null check (group_size between 2 and 60),
  budget text check (char_length(budget) <= 40),
  group_type text not null default 'Anyone' check (group_type in ('Anyone','Women only','Families','Students','Senior citizens','Couples')),
  travel_by text check (travel_by in ('Flight','Train','Road','Not decided')),
  departing_from text check (char_length(departing_from) <= 60),
  itinerary text check (char_length(itinerary) <= 2000),
  status text not null default 'pending' check (status in ('pending','approved','rejected','closed')),
  admin_notes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index group_trips_status_start on public.group_trips (status, start_date);
create index group_trips_user on public.group_trips (user_id);

create table public.group_trip_requests (
  id uuid primary key default gen_random_uuid(),
  trip_id uuid not null references public.group_trips(id) on delete cascade,
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  name text not null check (char_length(name) between 2 and 60),
  city text check (char_length(city) <= 60),
  phone text not null check (char_length(phone) between 10 and 20),
  email text check (char_length(email) <= 160),
  travellers int not null default 1 check (travellers between 1 and 10),
  message text check (char_length(message) <= 500),
  status text not null default 'pending' check (status in ('pending','accepted','declined','withdrawn')),
  admin_notes text,
  created_at timestamptz not null default now(),
  unique (trip_id, user_id)
);
create index group_trip_requests_trip on public.group_trip_requests (trip_id);
create index group_trip_requests_user on public.group_trip_requests (user_id);

alter table public.group_trips enable row level security;
alter table public.group_trip_requests enable row level security;

create policy "host creates trip" on public.group_trips for insert to authenticated
  with check (user_id = (select auth.uid()) and status = 'pending' and admin_notes is null and start_date >= current_date);
create policy "host reads own trips" on public.group_trips for select to authenticated using (user_id = (select auth.uid()));
create policy "admin reads trips" on public.group_trips for select to authenticated using (is_admin());
create policy "admin updates trips" on public.group_trips for update to authenticated using (is_admin()) with check (is_admin());

create policy "traveller requests to join" on public.group_trip_requests for insert to authenticated
  with check (user_id = (select auth.uid()) and status = 'pending' and admin_notes is null
    and exists (select 1 from public.group_trips t where t.id = trip_id and t.status = 'approved' and t.start_date >= current_date and t.user_id <> (select auth.uid())));
create policy "traveller reads own requests" on public.group_trip_requests for select to authenticated using (user_id = (select auth.uid()));
create policy "admin reads requests" on public.group_trip_requests for select to authenticated using (is_admin());
create policy "admin updates requests" on public.group_trip_requests for update to authenticated using (is_admin()) with check (is_admin());

-- A host can have at most 3 open (pending or approved) trips.
create or replace function public.group_trips_limit() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if (select count(*) from public.group_trips where user_id = new.user_id and status in ('pending','approved')) >= 3 then
    raise exception 'You already have 3 open group trips. Close one before hosting another.';
  end if;
  return new;
end $$;
create trigger group_trips_limit before insert on public.group_trips for each row execute function public.group_trips_limit();

-- Public list: approved upcoming trips, first name only, no contact details.
create or replace function public.list_group_trips()
returns table (id uuid, host_name text, host_city text, title text, destination text, start_date date, days int, group_size int,
  budget text, group_type text, travel_by text, departing_from text, itinerary text, joined int, created_at timestamptz)
language sql stable security definer set search_path = public as $$
  select t.id, split_part(t.host_name, ' ', 1), t.host_city, t.title, t.destination, t.start_date, t.days, t.group_size,
    t.budget, t.group_type, t.travel_by, t.departing_from, t.itinerary,
    (1 + coalesce((select sum(r.travellers) from public.group_trip_requests r where r.trip_id = t.id and r.status = 'accepted'), 0))::int,
    t.created_at
  from public.group_trips t
  where t.status = 'approved' and t.start_date >= current_date
  order by t.start_date
  limit 200;
$$;

-- Host: requests for own trips (first name, city, travellers, message; no phone/email).
create or replace function public.my_group_trip_requests()
returns table (id uuid, trip_id uuid, name text, city text, travellers int, message text, status text, created_at timestamptz)
language sql stable security definer set search_path = public as $$
  select r.id, r.trip_id, split_part(r.name, ' ', 1), r.city, r.travellers, r.message, r.status, r.created_at
  from public.group_trip_requests r join public.group_trips t on t.id = r.trip_id
  where t.user_id = auth.uid() and r.status <> 'withdrawn'
  order by r.created_at desc;
$$;

create or replace function public.respond_group_trip_request(p_id uuid, p_accept boolean)
returns text language plpgsql security definer set search_path = public as $$
declare v_trip public.group_trips; v_req public.group_trip_requests; v_joined int;
begin
  select * into v_req from public.group_trip_requests where id = p_id;
  if not found then raise exception 'Request not found'; end if;
  select * into v_trip from public.group_trips where id = v_req.trip_id;
  if v_trip.user_id <> auth.uid() then raise exception 'Not your trip'; end if;
  if v_req.status = 'withdrawn' then raise exception 'This request was withdrawn'; end if;
  if p_accept then
    select 1 + coalesce(sum(travellers), 0) into v_joined from public.group_trip_requests where trip_id = v_trip.id and status = 'accepted' and id <> p_id;
    if v_joined + v_req.travellers > v_trip.group_size then raise exception 'Not enough spots left in this group'; end if;
  end if;
  update public.group_trip_requests set status = case when p_accept then 'accepted' else 'declined' end where id = p_id;
  return case when p_accept then 'accepted' else 'declined' end;
end $$;

create or replace function public.close_group_trip(p_id uuid) returns void language sql security definer set search_path = public as $$
  update public.group_trips set status = 'closed', updated_at = now() where id = p_id and user_id = auth.uid() and status in ('pending','approved');
$$;
create or replace function public.withdraw_group_trip_request(p_id uuid) returns void language sql security definer set search_path = public as $$
  update public.group_trip_requests set status = 'withdrawn' where id = p_id and user_id = auth.uid();
$$;

revoke all on function public.list_group_trips() from public;
revoke all on function public.my_group_trip_requests() from public;
revoke all on function public.respond_group_trip_request(uuid, boolean) from public;
revoke all on function public.close_group_trip(uuid) from public;
revoke all on function public.withdraw_group_trip_request(uuid) from public;
revoke all on function public.group_trips_limit() from public;
grant execute on function public.list_group_trips() to anon, authenticated;
grant execute on function public.my_group_trip_requests() to authenticated;
grant execute on function public.respond_group_trip_request(uuid, boolean) to authenticated;
grant execute on function public.close_group_trip(uuid) to authenticated;
grant execute on function public.withdraw_group_trip_request(uuid) to authenticated;
revoke all on public.group_trips from anon;
revoke all on public.group_trip_requests from anon;
grant select, insert, update on public.group_trips to authenticated;
grant select, insert, update on public.group_trip_requests to authenticated;

-- Supabase grants EXECUTE to anon/authenticated by default; host-only functions need a login, the trigger function needs no API access.
revoke execute on function public.my_group_trip_requests() from anon;
revoke execute on function public.respond_group_trip_request(uuid, boolean) from anon;
revoke execute on function public.close_group_trip(uuid) from anon;
revoke execute on function public.withdraw_group_trip_request(uuid) from anon;
revoke execute on function public.group_trips_limit() from anon, authenticated;
