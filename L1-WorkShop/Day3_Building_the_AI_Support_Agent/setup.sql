-- Day 3 – ShopAnywhere Support Agent v1
-- Run this once in your PostgreSQL database (for example in Supabase: SQL Editor → New query → Run).

-- Table for support tickets. The workflow saves one row for every message.
CREATE TABLE IF NOT EXISTS support_tickets (
  id               SERIAL PRIMARY KEY,
  created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
  session_id       TEXT NOT NULL,
  channel          TEXT NOT NULL,        -- 'web' or 'telegram'
  customer_message TEXT NOT NULL,
  answer           TEXT,
  sources          TEXT,                 -- file names, for example 'shopanywhere_faq.pdf'
  category         TEXT                  -- for example 'returns_refunds'
);

-- Note: you don't need to create the chat memory table.
-- The Postgres Chat Memory node creates "n8n_chat_histories" by itself the first time it runs.

-- Useful queries to check your data:
-- SELECT * FROM support_tickets ORDER BY created_at DESC;
-- SELECT category, COUNT(*) FROM support_tickets GROUP BY category;
-- SELECT * FROM n8n_chat_histories ORDER BY id DESC;
