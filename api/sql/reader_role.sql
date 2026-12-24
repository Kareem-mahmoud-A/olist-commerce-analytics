-- The API and the dashboard read with a role that can only SELECT the marts.
-- Run once as a superuser, then point DATABASE_URL at olist_reader.
-- Change the password before using this anywhere but a local database.
do $$
begin
    if not exists (select 1 from pg_roles where rolname = 'olist_reader') then
        create role olist_reader login password 'change_me';
    end if;
end
$$;

grant connect on database olist to olist_reader;
grant usage on schema marts to olist_reader;
grant select on all tables in schema marts to olist_reader;
alter default privileges in schema marts grant select on tables to olist_reader;
