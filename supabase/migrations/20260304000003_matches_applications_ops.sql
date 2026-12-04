-- JobPilot AI — job_matches, applications, search_runs, notifications, audit_logs

CREATE TABLE public.job_matches (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES public.profiles (id) ON DELETE CASCADE,
  job_id UUID NOT NULL REFERENCES public.jobs (id) ON DELETE CASCADE,
  resume_id UUID REFERENCES public.resumes (id) ON DELETE SET NULL,
  match_score NUMERIC(5,2) NOT NULL CHECK (match_score >= 0 AND match_score <= 100),
  scoring_breakdown JSONB NOT NULL DEFAULT '{}'::jsonb,
  matched_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
  missing_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
  experience_match TEXT,
  location_match TEXT,
  seniority_match TEXT,
  recommendation TEXT,
  explanation TEXT,
  risk_factors JSONB NOT NULL DEFAULT '[]'::jsonb,
  model_provider TEXT,
  scored_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (user_id, job_id, resume_id)
);

CREATE INDEX job_matches_user_score_idx ON public.job_matches (user_id, match_score DESC);
CREATE INDEX job_matches_job_id_idx ON public.job_matches (job_id);

CREATE TRIGGER job_matches_set_updated_at
  BEFORE UPDATE ON public.job_matches
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

ALTER TABLE public.job_matches ENABLE ROW LEVEL SECURITY;

CREATE POLICY job_matches_select_own ON public.job_matches
  FOR SELECT TO authenticated USING (auth.uid() = user_id);
CREATE POLICY job_matches_insert_own ON public.job_matches
  FOR INSERT TO authenticated WITH CHECK (auth.uid() = user_id);
CREATE POLICY job_matches_update_own ON public.job_matches
  FOR UPDATE TO authenticated USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);

-- ---------------------------------------------------------------------------
-- applications
-- ---------------------------------------------------------------------------
CREATE TABLE public.applications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES public.profiles (id) ON DELETE CASCADE,
  job_id UUID NOT NULL REFERENCES public.jobs (id) ON DELETE CASCADE,
  status TEXT NOT NULL DEFAULT 'Discovered'
    CHECK (status IN (
      'Discovered',
      'Recommended',
      'Interested',
      'Resume Prepared',
      'Ready for Review',
      'Applied',
      'Interview Scheduled',
      'Shortlisted',
      'Rejected',
      'Withdrawn',
      'Offer Received'
    )),
  applied_at TIMESTAMPTZ,
  user_confirmed_applied BOOLEAN NOT NULL DEFAULT false,
  recruiter_name TEXT,
  recruiter_email TEXT,
  notes TEXT,
  interview_notes JSONB NOT NULL DEFAULT '[]'::jsonb,
  reapply_override BOOLEAN NOT NULL DEFAULT false,
  status_changed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (user_id, job_id),
  CONSTRAINT applications_applied_requires_confirmation CHECK (
    status <> 'Applied' OR user_confirmed_applied = true
  )
);

CREATE INDEX applications_user_status_idx ON public.applications (user_id, status);
CREATE INDEX applications_job_id_idx ON public.applications (job_id);

CREATE TRIGGER applications_set_updated_at
  BEFORE UPDATE ON public.applications
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

ALTER TABLE public.applications ENABLE ROW LEVEL SECURITY;

CREATE POLICY applications_select_own ON public.applications
  FOR SELECT TO authenticated USING (auth.uid() = user_id);
CREATE POLICY applications_insert_own ON public.applications
  FOR INSERT TO authenticated WITH CHECK (auth.uid() = user_id);
CREATE POLICY applications_update_own ON public.applications
  FOR UPDATE TO authenticated USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);
CREATE POLICY applications_delete_own ON public.applications
  FOR DELETE TO authenticated USING (auth.uid() = user_id);

-- ---------------------------------------------------------------------------
-- search_runs
-- ---------------------------------------------------------------------------
CREATE TABLE public.search_runs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES public.profiles (id) ON DELETE SET NULL,
  run_type TEXT NOT NULL CHECK (run_type IN ('discovery', 'digest', 'manual')),
  status TEXT NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending', 'running', 'succeeded', 'failed')),
  lock_key TEXT,
  started_at TIMESTAMPTZ,
  finished_at TIMESTAMPTZ,
  metrics JSONB NOT NULL DEFAULT '{}'::jsonb,
  error TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX search_runs_active_lock_uidx
  ON public.search_runs (lock_key)
  WHERE status = 'running' AND lock_key IS NOT NULL;

CREATE INDEX search_runs_started_at_idx ON public.search_runs (started_at DESC NULLS LAST);

CREATE TRIGGER search_runs_set_updated_at
  BEFORE UPDATE ON public.search_runs
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

ALTER TABLE public.search_runs ENABLE ROW LEVEL SECURITY;

CREATE POLICY search_runs_select_own ON public.search_runs
  FOR SELECT TO authenticated
  USING (user_id IS NULL OR auth.uid() = user_id);

-- ---------------------------------------------------------------------------
-- notifications
-- ---------------------------------------------------------------------------
CREATE TABLE public.notifications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES public.profiles (id) ON DELETE CASCADE,
  search_run_id UUID REFERENCES public.search_runs (id) ON DELETE SET NULL,
  channel TEXT NOT NULL DEFAULT 'email',
  template TEXT NOT NULL,
  payload JSONB NOT NULL DEFAULT '{}'::jsonb,
  job_ids UUID[] NOT NULL DEFAULT '{}',
  dedupe_key TEXT NOT NULL,
  sent_at TIMESTAMPTZ,
  provider_message_id TEXT,
  status TEXT NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending', 'sent', 'failed', 'skipped')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (dedupe_key)
);

CREATE INDEX notifications_user_sent_idx ON public.notifications (user_id, sent_at DESC NULLS LAST);

CREATE TRIGGER notifications_set_updated_at
  BEFORE UPDATE ON public.notifications
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;

CREATE POLICY notifications_select_own ON public.notifications
  FOR SELECT TO authenticated USING (auth.uid() = user_id);

-- ---------------------------------------------------------------------------
-- audit_logs
-- ---------------------------------------------------------------------------
CREATE TABLE public.audit_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES public.profiles (id) ON DELETE SET NULL,
  entity_type TEXT NOT NULL,
  entity_id UUID,
  action TEXT NOT NULL,
  before JSONB,
  after JSONB,
  ip TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX audit_logs_user_created_idx ON public.audit_logs (user_id, created_at DESC);
CREATE INDEX audit_logs_entity_idx ON public.audit_logs (entity_type, entity_id);

ALTER TABLE public.audit_logs ENABLE ROW LEVEL SECURITY;

CREATE POLICY audit_logs_select_own ON public.audit_logs
  FOR SELECT TO authenticated USING (auth.uid() = user_id);

-- Audit application status changes
CREATE OR REPLACE FUNCTION public.audit_application_status_change()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
BEGIN
  IF TG_OP = 'UPDATE' AND OLD.status IS DISTINCT FROM NEW.status THEN
    INSERT INTO public.audit_logs (user_id, entity_type, entity_id, action, before, after)
    VALUES (
      NEW.user_id,
      'application',
      NEW.id,
      'status_change',
      jsonb_build_object('status', OLD.status, 'user_confirmed_applied', OLD.user_confirmed_applied),
      jsonb_build_object('status', NEW.status, 'user_confirmed_applied', NEW.user_confirmed_applied)
    );
    NEW.status_changed_at = now();
  END IF;
  RETURN NEW;
END;
$$;

CREATE TRIGGER applications_audit_status
  BEFORE UPDATE ON public.applications
  FOR EACH ROW EXECUTE FUNCTION public.audit_application_status_change();
