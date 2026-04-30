-- Session 01: Foundation, Auth, and App Shells
-- Core tables: societies, users, refresh_tokens

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgvector" SCHEMA extensions;

-- SOCIETIES (one row per housing society)
CREATE TABLE IF NOT EXISTS societies (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name            TEXT NOT NULL,
  address         TEXT,
  city            TEXT NOT NULL DEFAULT 'Mumbai',
  pincode         TEXT,
  total_flats     INTEGER,
  society_code    TEXT UNIQUE NOT NULL,        -- 6-char code e.g. "PALM42"
  subscription_tier TEXT DEFAULT 'free'        -- free / standard / premium
                    CHECK (subscription_tier IN ('free', 'standard', 'premium')),
  subscription_valid_until TIMESTAMPTZ,
  razorpay_customer_id TEXT,                  -- for billing (Phase 3)
  is_active       BOOLEAN DEFAULT true,
  onboarded_at    TIMESTAMPTZ DEFAULT NOW(),
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- USERS (residents, committee, secretaries)
CREATE TABLE IF NOT EXISTS users (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  society_id      UUID NOT NULL REFERENCES societies(id) ON DELETE CASCADE,
  phone           TEXT NOT NULL,
  name            TEXT,
  flat_number     TEXT NOT NULL,
  role            TEXT DEFAULT 'resident'
                    CHECK (role IN ('resident', 'committee', 'secretary', 'super_admin')),
  is_approved     BOOLEAN DEFAULT false,       -- secretary must approve
  is_active       BOOLEAN DEFAULT true,
  fcm_token       TEXT,                        -- for push notifications
  expo_push_token TEXT,                        -- Expo push token
  preferred_language TEXT DEFAULT 'en'
                    CHECK (preferred_language IN ('en', 'hi', 'mr')),
  joined_at       TIMESTAMPTZ DEFAULT NOW(),
  last_active_at  TIMESTAMPTZ,
  UNIQUE(society_id, phone)                   -- phone unique per society
);

-- REFRESH_TOKENS (for JWT token refresh)
CREATE TABLE IF NOT EXISTS refresh_tokens (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  token_hash      TEXT NOT NULL UNIQUE,        -- hashed token (not stored plain)
  expires_at      TIMESTAMPTZ NOT NULL,
  revoked_at      TIMESTAMPTZ,                -- NULL = valid, set when revoked
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  last_used_at    TIMESTAMPTZ
);

-- OTP_REQUESTS (for tracking OTP attempts)
CREATE TABLE IF NOT EXISTS otp_requests (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  phone           TEXT NOT NULL,
  otp_hash        TEXT NOT NULL,               -- hashed OTP (not stored plain)
  attempt_count   INTEGER DEFAULT 0,
  is_verified     BOOLEAN DEFAULT false,
  expires_at      TIMESTAMPTZ NOT NULL,
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes for common queries
CREATE INDEX IF NOT EXISTS idx_users_society_id ON users(society_id);
CREATE INDEX IF NOT EXISTS idx_users_phone ON users(phone);
CREATE INDEX IF NOT EXISTS idx_societies_code ON societies(society_code);
CREATE INDEX IF NOT EXISTS idx_refresh_tokens_user_id ON refresh_tokens(user_id);
CREATE INDEX IF NOT EXISTS idx_otp_requests_phone ON otp_requests(phone);

-- Add comment on refresh_tokens table
COMMENT ON TABLE refresh_tokens IS 'JWT refresh tokens with expiry and revocation tracking';
COMMENT ON TABLE otp_requests IS 'OTP generation and verification tracking for phone auth';
