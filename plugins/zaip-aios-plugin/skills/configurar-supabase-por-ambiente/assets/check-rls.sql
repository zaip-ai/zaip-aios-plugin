-- Run against a disposable database after applying the migration.
-- Supply two existing QA auth.users UUIDs with psql -v qa_a=... -v qa_b=...
-- Seed memberships only inside the transaction; no rows survive the test.
begin;
select set_config('qa.user_a', :'qa_a', true), set_config('qa.user_b', :'qa_b', true);
do $$begin
  if current_setting('qa.user_a') = current_setting('qa.user_b') then
    raise exception 'Two different QA users are required';
  end if;
end$$;
insert into public.stack_example_memberships values
  ('00000000-0000-4000-8000-000000000001',current_setting('qa.user_a')::uuid,'editor'),
  ('00000000-0000-4000-8000-000000000002',current_setting('qa.user_b')::uuid,'reader');
insert into public.stack_example_items (account_id,title) values
  ('00000000-0000-4000-8000-000000000001','qa-a'),
  ('00000000-0000-4000-8000-000000000002','qa-b');
set local role authenticated;
select set_config('request.jwt.claim.sub',current_setting('qa.user_a'),true);
do $$begin
  if not exists (select from public.stack_example_items where title='qa-a')
     or exists (select from public.stack_example_items where title='qa-b') then raise exception 'editor scope'; end if;
  insert into public.stack_example_items(account_id,title) values ('00000000-0000-4000-8000-000000000001','qa-editor');
  begin
    insert into public.stack_example_items(account_id,title) values ('00000000-0000-4000-8000-000000000002','qa-cross');
    raise exception 'cross-account write allowed';
  exception when insufficient_privilege then null; end;
end$$;
select set_config('request.jwt.claim.sub',current_setting('qa.user_b'),true);
do $$begin
  if exists (select from public.stack_example_items where title='qa-a')
     or not exists (select from public.stack_example_items where title='qa-b') then raise exception 'reader scope'; end if;
  begin
    insert into public.stack_example_items(account_id,title) values ('00000000-0000-4000-8000-000000000002','qa-reader');
    raise exception 'reader write allowed';
  exception when insufficient_privilege then null; end;
end$$;
rollback;
