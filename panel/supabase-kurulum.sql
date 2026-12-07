-- Atlas Yapı · yönetim paneli · Supabase şeması (SQL Editor'de bir kez çalıştırın)
-- Tablolar: projeler, daireler, gunluk, talepler (müşteriler), denetim, profiller + depo: gorseller
-- Güvenlik: satır düzeyi güvenlik (RLS). Site ziyaretçisi (anon) yalnızca yayındaki projeyi okur ve talep bırakır.
-- ERP Faz 2 tabloları (maliyet, kasa, cari...) aynı proje anahtarına (projeler.slug) bağlanacak; bkz. ../../erp-faz2-plan.md

create table if not exists profiller (
  id uuid primary key references auth.users on delete cascade,
  ad text not null default '',
  rol text not null default 'satis' check (rol in ('yonetici','satis'))
);
-- yeni kullanıcı açılınca profil satırı (varsayılan rol: satış danışmanı)
create or replace function yeni_profil() returns trigger language plpgsql security definer set search_path = public as $$
begin insert into profiller(id, ad) values (new.id, coalesce(new.raw_user_meta_data->>'ad', new.email)); return new; end $$;
drop trigger if exists yeni_profil_t on auth.users;
create trigger yeni_profil_t after insert on auth.users for each row execute function yeni_profil();

create or replace function rolum() returns text language sql stable security definer set search_path = public as
$$ select rol from profiller where id = auth.uid() $$;

create table if not exists projeler (
  slug text primary key,
  sira int not null default 0,
  yayinda boolean not null default false,
  silindi timestamptz,
  veri jsonb not null default '{}'::jsonb,   -- ad, konum, durum, künye (ada_parsel, insaat_alani), metinler, gorseller[], tipler[]
  guncellendi timestamptz not null default now()
);
create table if not exists daireler (
  id text primary key,
  proje text not null references projeler(slug) on delete cascade on update cascade,
  no text not null, blok text, kat int, tip text, net int, brut int, cephe text,
  nitelik text default 'Mesken',
  durum text not null default 'Müsait' check (durum in ('Müsait','Opsiyonlu','Satıldı')),
  fiyat bigint,
  tarih date,                 -- opsiyon / satış tarihi
  alici text, emlakci text,   -- sitede gösterilmez (aşağıdaki görünüm)
  silindi timestamptz,
  unique (proje, no)
);
create table if not exists gunluk (
  id text primary key,
  proje text not null references projeler(slug) on delete cascade on update cascade,
  tarih date not null, yuzde int check (yuzde between 0 and 100),
  baslik text, metin text, foto text, silindi timestamptz
);
create table if not exists talepler (
  id text primary key,
  zaman timestamptz not null default now(),
  ad text, tel text, proje text, proje_ad text, daire text, kanal text, kaynak text, mesaj text,
  durum text not null default 'Yeni' check (durum in ('Yeni','Arandı','Randevu','Satış','Olumsuz')),
  danisman text, notlar text, ornek boolean default false
);
create table if not exists denetim (
  id text primary key,
  zaman timestamptz not null default now(),
  kullanici text, rol text, islem text
);

alter table profiller enable row level security;
alter table projeler enable row level security;
alter table daireler enable row level security;
alter table gunluk enable row level security;
alter table talepler enable row level security;
alter table denetim enable row level security;

-- ZİYARETÇİ (anon): yayındaki, silinmemiş kayıtları okur; alıcı/emlakçı sütunlarını hiç görmez
create policy p_anon_oku on projeler for select to anon using (yayinda and silindi is null);
create policy g_anon_oku on gunluk for select to anon using (silindi is null and exists (select 1 from projeler p where p.slug = proje and p.yayinda and p.silindi is null));
create policy d_anon_oku on daireler for select to anon using (silindi is null and exists (select 1 from projeler p where p.slug = proje and p.yayinda and p.silindi is null));
revoke select on daireler from anon;
grant select (id, proje, no, blok, kat, tip, net, brut, cephe, nitelik, durum, fiyat, silindi) on daireler to anon;
create policy t_anon_ekle on talepler for insert to anon with check (durum = 'Yeni' and coalesce(ornek,false) = false);

-- PANEL (authenticated): herkes okur; yazma role göre
create policy pr_oku on profiller for select to authenticated using (true);
create policy pr_yaz on profiller for update to authenticated using (rolum() = 'yonetici');
create policy p_oku on projeler for select to authenticated using (true);
create policy p_yaz on projeler for all to authenticated using (rolum() = 'yonetici') with check (rolum() = 'yonetici');
create policy g_oku on gunluk for select to authenticated using (true);
create policy g_yaz on gunluk for all to authenticated using (rolum() = 'yonetici') with check (rolum() = 'yonetici');
create policy d_oku on daireler for select to authenticated using (true);
create policy d_yonetici on daireler for all to authenticated using (rolum() = 'yonetici') with check (rolum() = 'yonetici');
create policy d_satis on daireler for update to authenticated using (rolum() = 'satis') with check (rolum() = 'satis');
create policy t_oku on talepler for select to authenticated using (true);
create policy t_guncelle on talepler for update to authenticated using (rolum() in ('yonetici','satis'));
create policy a_oku on denetim for select to authenticated using (rolum() = 'yonetici');
create policy a_ekle on denetim for insert to authenticated with check (true);   -- silme/güncelleme politikası yok: kayıt değiştirilemez

-- Satış danışmanı dairede yalnızca durum, tarih, alıcı, emlakçı değiştirebilir (fiyat ve plan bilgisi değil)
create or replace function satis_kisit() returns trigger language plpgsql as $$
begin
  if rolum() = 'satis' and (new.fiyat is distinct from old.fiyat or new.no is distinct from old.no or new.tip is distinct from old.tip
     or new.net is distinct from old.net or new.brut is distinct from old.brut or new.kat is distinct from old.kat or new.silindi is distinct from old.silindi) then
    raise exception 'Satış danışmanı yalnızca durum ve alıcı bilgisini değiştirebilir';
  end if;
  return new;
end $$;
drop trigger if exists satis_kisit_t on daireler;
create trigger satis_kisit_t before update on daireler for each row execute function satis_kisit();

-- GÖRSEL DEPOSU: herkese açık okuma, yalnızca yönetici yükler
insert into storage.buckets (id, name, public) values ('gorseller', 'gorseller', true) on conflict (id) do nothing;
create policy gorsel_yukle on storage.objects for insert to authenticated with check (bucket_id = 'gorseller' and rolum() = 'yonetici');
create policy gorsel_sil on storage.objects for delete to authenticated using (bucket_id = 'gorseller' and rolum() = 'yonetici');
