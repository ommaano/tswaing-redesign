-- Report a problem: residents' reports, their progress, and their photos.
-- Residents never touch the tables. They call submit_report and track_report,
-- which check every value and hand back only what a resident may see.
-- Staff (people in public.staff) sign in to read reports and change their status.

create schema if not exists private;
grant usage on schema private to authenticated;

-- True when the signed-in person is on the staff list.
create or replace function private.is_staff()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (select 1 from public.staff where user_id = (select auth.uid()));
$$;
revoke execute on function private.is_staff() from public, anon;
grant execute on function private.is_staff() to authenticated;

create sequence public.report_ref_seq;
revoke all on sequence public.report_ref_seq from public, anon, authenticated;

create table public.reports (
  id bigint generated always as identity primary key,
  ref text not null unique,
  kind text not null check (kind in ('electricity','streetlight','road','water','refuse','account','other')),
  town text not null check (town in ('Delareyville','Ottosdal','Sanieshof','Other village or farm')),
  location text not null check (char_length(location) between 3 and 200),
  phone text not null check (phone ~ '^(\+27|0)[0-9]{9}$'),
  name text check (char_length(name) <= 100),
  details text check (char_length(details) <= 1000),
  photo_path text unique,
  status text not null default 'logged' check (status in ('logged','assigned','in_progress','resolved')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index reports_created_at_idx on public.reports (created_at desc);
create index reports_status_idx on public.reports (status);
create index reports_phone_created_idx on public.reports (phone, created_at);

-- Every change of status, with a note the resident can read on Track my report.
create table public.report_updates (
  id bigint generated always as identity primary key,
  report_id bigint not null references public.reports (id) on delete cascade,
  status text not null check (status in ('logged','assigned','in_progress','resolved')),
  note text check (char_length(note) <= 500),
  created_by uuid default auth.uid() references auth.users (id) on delete set null,
  created_at timestamptz not null default now()
);
create index report_updates_report_idx on public.report_updates (report_id, created_at);
create index report_updates_created_by_idx on public.report_updates (created_by);

alter table public.reports enable row level security;
alter table public.report_updates enable row level security;

revoke all on public.reports, public.report_updates from anon, authenticated;
grant select on public.reports to authenticated;
grant update (status, updated_at) on public.reports to authenticated;
grant select, insert on public.report_updates to authenticated;

create policy "Staff can read reports" on public.reports
  for select to authenticated using ((select private.is_staff()));
create policy "Staff can update reports" on public.reports
  for update to authenticated using ((select private.is_staff())) with check ((select private.is_staff()));
create policy "Staff can read report updates" on public.report_updates
  for select to authenticated using ((select private.is_staff()));
create policy "Staff can add report updates" on public.report_updates
  for insert to authenticated with check ((select private.is_staff()) and created_by = (select auth.uid()));

-- Staff can see who their colleagues are, to know who changed a report.
create policy "Staff can read the staff list" on public.staff
  for select to authenticated using ((select private.is_staff()));

-- Photos: anyone may add one, only staff may look at them. Nobody may change or delete one.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('report-photos', 'report-photos', false, 5242880,
        array['image/jpeg','image/png','image/webp','image/heic','image/heif']);

create policy "Anyone can add a report photo" on storage.objects
  for insert to anon, authenticated
  with check (
    bucket_id = 'report-photos'
    and name ~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/photo\.(jpg|png|webp|heic|heif)$'
  );
create policy "Staff can see report photos" on storage.objects
  for select to authenticated
  using (bucket_id = 'report-photos' and (select private.is_staff()));

-- A resident sends a report. Returns its reference number.
create or replace function public.submit_report(
  p_kind text,
  p_town text,
  p_location text,
  p_phone text,
  p_name text default null,
  p_details text default null,
  p_photo_path text default null
)
returns jsonb
language plpgsql
volatile
security definer
set search_path = ''
as $$
declare
  v_phone text := regexp_replace(coalesce(p_phone, ''), '[\s()-]', '', 'g');
  v_ref text;
  v_id bigint;
  v_at timestamptz;
begin
  if v_phone !~ '^(\+27|0)[0-9]{9}$' then
    raise exception 'Enter a South African phone number, like 082 123 4567' using errcode = '22023', hint = 'phone';
  end if;
  if p_kind is null or p_kind not in ('electricity','streetlight','road','water','refuse','account','other') then
    raise exception 'Choose what the problem is' using errcode = '22023', hint = 'kind';
  end if;
  if p_town is null or p_town not in ('Delareyville','Ottosdal','Sanieshof','Other village or farm') then
    raise exception 'Choose the town' using errcode = '22023', hint = 'town';
  end if;
  if char_length(trim(coalesce(p_location, ''))) not between 3 and 200 then
    raise exception 'Say where the problem is' using errcode = '22023', hint = 'location';
  end if;
  if char_length(coalesce(p_name, '')) > 100 or char_length(coalesce(p_details, '')) > 1000 then
    raise exception 'That is too long' using errcode = '22023', hint = 'length';
  end if;
  if p_photo_path is not null and not exists (
       select 1 from storage.objects o
       where o.bucket_id = 'report-photos' and o.name = p_photo_path
         and o.created_at > now() - interval '1 hour')
     or exists (select 1 from public.reports r where r.photo_path = p_photo_path) then
    raise exception 'The photo did not upload. Try again, or send the report without it' using errcode = '22023', hint = 'photo';
  end if;
  -- Keep the test system from being flooded.
  if (select count(*) from public.reports r where r.phone = v_phone and r.created_at > now() - interval '1 hour') >= 5 then
    raise exception 'You have sent 5 reports in the last hour. Try again later' using errcode = '54000', hint = 'limit';
  end if;
  if (select count(*) from public.reports r where r.created_at > now() - interval '1 day') >= 500 then
    raise exception 'The test system is full for today. Try again tomorrow' using errcode = '54000', hint = 'limit';
  end if;

  v_ref := 'TSW-' || to_char(now() at time zone 'Africa/Johannesburg', 'YYYY') || '-'
           || lpad(nextval('public.report_ref_seq')::text, 5, '0');

  insert into public.reports (ref, kind, town, location, phone, name, details, photo_path)
  values (v_ref, p_kind, p_town, trim(p_location), v_phone,
          nullif(trim(p_name), ''), nullif(trim(p_details), ''), p_photo_path)
  returning id, created_at into v_id, v_at;

  insert into public.report_updates (report_id, status, created_by) values (v_id, 'logged', null);

  return jsonb_build_object('ref', v_ref, 'created_at', v_at);
end;
$$;
revoke execute on function public.submit_report(text,text,text,text,text,text,text) from public;
grant execute on function public.submit_report(text,text,text,text,text,text,text) to anon, authenticated;

-- Anyone with a reference number can follow it. No phone number, name, address or photo comes back.
create or replace function public.track_report(p_ref text)
returns jsonb
language sql
stable
security definer
set search_path = ''
as $$
  select jsonb_build_object(
    'ref', r.ref, 'kind', r.kind, 'town', r.town, 'status', r.status,
    'created_at', r.created_at, 'updated_at', r.updated_at,
    'updates', coalesce((
      select jsonb_agg(jsonb_build_object('status', u.status, 'note', u.note, 'at', u.created_at) order by u.created_at, u.id)
      from public.report_updates u where u.report_id = r.id), '[]'::jsonb))
  from public.reports r
  where r.ref = upper(regexp_replace(coalesce(p_ref, ''), '\s', '', 'g'));
$$;
revoke execute on function public.track_report(text) from public;
grant execute on function public.track_report(text) to anon, authenticated;

-- Staff move a report on, with an optional note for the resident.
create or replace function public.set_report_status(p_report_id bigint, p_status text, p_note text default null)
returns void
language plpgsql
volatile
security invoker
set search_path = ''
as $$
begin
  if not (select private.is_staff()) then
    raise exception 'Only staff can update reports' using errcode = '42501';
  end if;
  if p_status is null or p_status not in ('logged','assigned','in_progress','resolved') then
    raise exception 'Unknown status' using errcode = '22023';
  end if;
  update public.reports set status = p_status, updated_at = now() where id = p_report_id;
  if not found then
    raise exception 'Report not found' using errcode = 'P0002';
  end if;
  insert into public.report_updates (report_id, status, note)
  values (p_report_id, p_status, nullif(trim(p_note), ''));
end;
$$;
revoke execute on function public.set_report_status(bigint,text,text) from public, anon;
grant execute on function public.set_report_status(bigint,text,text) to authenticated;
