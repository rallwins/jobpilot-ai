-- JobPilot AI — job_sources, jobs, job_source_listings

CREATE TABLE public.job_sources (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  adapter_key TEXT NOT NULL,
  enabled BOOLEAN NOT NULL DEFAULT true,
  config JSONB NOT NULL DEFAULT '{}'::jsonb,
  last_success_at TIMESTAMPTZ,
  last_failure_at TIMESTAMPTZ,
  last_error TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TRIGGER job_sources_set_updated_at
  BEFORE UPDATE ON public.job_sources
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

-- Sources are reference data; authenticated users can read; writes via service role
ALTER TABLE public.job_sources ENABLE ROW LEVEL SECURITY;

CREATE POLICY job_sources_select_authenticated ON public.job_sources
  FOR SELECT TO authenticated
  USING (true);

CREATE TABLE public.jobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  canonical_url TEXT NOT NULL,
  title TEXT NOT NULL,
  company_name TEXT NOT NULL,
  company_key TEXT NOT NULL,
  title_key TEXT NOT NULL,
  location_raw TEXT,
  location_key TEXT,
  work_arrangement TEXT CHECK (
    work_arrangement IS NULL
    OR work_arrangement IN ('remote', 'hybrid', 'onsite', 'unknown')
  ),
  description TEXT,
  posted_at TIMESTAMPTZ,
  freshness_class TEXT NOT NULL DEFAULT 'date_unverified'
    CHECK (freshness_class IN ('fresh', 'recent', 'older', 'date_unverified')),
  posted_at_verified BOOLEAN NOT NULL DEFAULT false,
  discovered_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  primary_source_code TEXT REFERENCES public.job_sources (code),
  external_ats_id TEXT,
  embedding vector(1536),
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT jobs_canonical_url_unique UNIQUE (canonical_url)
);

CREATE INDEX jobs_posted_at_idx ON public.jobs (posted_at DESC NULLS LAST);
CREATE INDEX jobs_discovered_at_idx ON public.jobs (discovered_at DESC);
CREATE INDEX jobs_freshness_class_idx ON public.jobs (freshness_class);
CREATE INDEX jobs_company_key_idx ON public.jobs (company_key);
CREATE INDEX jobs_title_key_idx ON public.jobs (title_key);
CREATE INDEX jobs_location_key_idx ON public.jobs (location_key);
CREATE INDEX jobs_external_ats_id_idx ON public.jobs (external_ats_id)
  WHERE external_ats_id IS NOT NULL;
CREATE INDEX jobs_cross_dupe_idx ON public.jobs (company_key, title_key, location_key);

CREATE TRIGGER jobs_set_updated_at
  BEFORE UPDATE ON public.jobs
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

ALTER TABLE public.jobs ENABLE ROW LEVEL SECURITY;

CREATE POLICY jobs_select_authenticated ON public.jobs
  FOR SELECT TO authenticated
  USING (true);

-- Mutations via service role / backend only (no authenticated insert/update policies)

CREATE TABLE public.job_source_listings (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  job_id UUID NOT NULL REFERENCES public.jobs (id) ON DELETE CASCADE,
  source_id UUID NOT NULL REFERENCES public.job_sources (id) ON DELETE CASCADE,
  source_job_url TEXT NOT NULL,
  external_job_id TEXT,
  raw_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
  first_seen_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  last_seen_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX job_source_listings_source_external_uidx
  ON public.job_source_listings (source_id, external_job_id)
  WHERE external_job_id IS NOT NULL;

CREATE UNIQUE INDEX job_source_listings_source_url_uidx
  ON public.job_source_listings (source_id, source_job_url);

CREATE INDEX job_source_listings_job_id_idx ON public.job_source_listings (job_id);

CREATE TRIGGER job_source_listings_set_updated_at
  BEFORE UPDATE ON public.job_source_listings
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

ALTER TABLE public.job_source_listings ENABLE ROW LEVEL SECURITY;

CREATE POLICY job_source_listings_select_authenticated ON public.job_source_listings
  FOR SELECT TO authenticated
  USING (true);

-- Seed known sources
INSERT INTO public.job_sources (code, name, adapter_key, enabled, config) VALUES
  ('greenhouse', 'Greenhouse', 'greenhouse', true, '{}'::jsonb),
  ('lever', 'Lever', 'lever', true, '{}'::jsonb),
  ('ashby', 'Ashby', 'ashby', true, '{}'::jsonb),
  ('remote_boards', 'Remote Job Boards', 'remote_boards', true, '{}'::jsonb),
  ('company_careers', 'Company Career Pages', 'company_careers', true, '{}'::jsonb),
  ('indeed', 'Indeed', 'indeed', false, '{"status":"misconfigured","reason":"Requires official publisher credentials"}'::jsonb),
  ('linkedin', 'LinkedIn', 'linkedin', false, '{"status":"misconfigured","reason":"Requires official API or job-alert mailbox"}'::jsonb),
  ('naukri', 'Naukri', 'naukri', false, '{"status":"misconfigured","reason":"Requires authorized API or job-alert mailbox"}'::jsonb),
  ('manual', 'Manual URL Ingestion', 'manual', true, '{}'::jsonb);
