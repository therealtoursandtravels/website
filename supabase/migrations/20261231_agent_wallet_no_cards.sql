-- Owner's decision 30 Dec 2026: agents cannot add wallet money through the payment gateway (no cards).
alter table public.payments drop constraint payments_kind_check;
alter table public.payments add constraint payments_kind_check check (kind in ('visa','passport','car','link'));
