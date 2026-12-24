-- 1) Visitors could not load offers: the public policies called is_admin(), which anonymous visitors may not run (401).
-- 2) Coupons are for registered customers: visitors see the offer, only logged-in customers get the code and can use it.
drop policy "public active coupons" on public.coupons;
create policy "public active coupons" on public.coupons for select to anon, authenticated
  using (active and show_on_site and (valid_to is null or valid_to >= current_date));
alter policy "admin manages coupons" on public.coupons to authenticated;
alter policy "admin edits reward settings" on public.reward_settings to authenticated;

revoke select on public.coupons from anon;
grant select (title, description, kind, amount, max_discount, min_amount, services, valid_from, valid_to, active, show_on_site, created_at) on public.coupons to anon;

revoke execute on function public.coupon_check(text, numeric, text) from public, anon;
grant execute on function public.coupon_check(text, numeric, text) to authenticated, service_role;

-- last safety check: an online payment can never use a coupon without a logged-in customer
create function public.payment_coupon_needs_login() returns trigger language plpgsql set search_path = public as $$
begin
  if new.coupon is not null and new.user_id is null then
    raise exception 'Please log in to use a coupon.';
  end if;
  return new;
end $$;
create trigger payment_coupon_needs_login before insert on public.payments
  for each row execute function public.payment_coupon_needs_login();
