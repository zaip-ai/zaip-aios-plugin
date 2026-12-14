-- Execute once with the environment's migration role.
begin;
create table public.stack_example_memberships (
  account_id uuid not null,
  user_id uuid not null references auth.users(id) on delete cascade,
  membership_role text not null check (membership_role in ('reader', 'editor')),
  primary key (account_id, user_id)
);
create table public.stack_example_items (
  id uuid primary key default gen_random_uuid(),
  account_id uuid not null,
  title text not null
);
create index stack_example_items_account on public.stack_example_items (account_id);
alter table public.stack_example_memberships enable row level security;
alter table public.stack_example_items enable row level security;
revoke all on public.stack_example_memberships, public.stack_example_items from public, anon, authenticated;
grant select on public.stack_example_memberships, public.stack_example_items to authenticated;
grant insert on public.stack_example_items to authenticated;
create policy read_own_membership on public.stack_example_memberships for select to authenticated
  using (user_id = (select auth.uid()));
create policy read_own_items on public.stack_example_items for select to authenticated using (
  exists (select 1 from public.stack_example_memberships m
           where m.account_id = stack_example_items.account_id and m.user_id = (select auth.uid()))
);
create policy editor_creates_items on public.stack_example_items for insert to authenticated with check (
  exists (select 1 from public.stack_example_memberships m
           where m.account_id = stack_example_items.account_id and m.user_id = (select auth.uid())
             and m.membership_role = 'editor')
);
commit;
