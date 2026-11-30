create extension if not exists vector;

create table chunks (
  id          bigint generated always as identity primary key,
  text        text not null,
  source      text not null,
  fiscal_year int not null,
  source_url  text not null,
  chunker     text not null,
  chunk_index int  not null,
  token_count int  not null,
  unique (source, fiscal_year, chunker, chunk_index)
);

create table embeddings (
  chunk_id  bigint not null references chunks(id) on delete cascade,
  model     text   not null,
  embedding vector not null,
  primary key (chunk_id, model)
);