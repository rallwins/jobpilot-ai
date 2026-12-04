export type FreshnessClass =
  | "fresh"
  | "recent"
  | "older"
  | "date_unverified";

export type WorkArrangement = "remote" | "hybrid" | "onsite" | "unknown";

export type ApplicationStatus =
  | "Discovered"
  | "Recommended"
  | "Interested"
  | "Resume Prepared"
  | "Ready for Review"
  | "Applied"
  | "Interview Scheduled"
  | "Shortlisted"
  | "Rejected"
  | "Withdrawn"
  | "Offer Received";

export const APPLICATION_STATUSES: ApplicationStatus[] = [
  "Discovered",
  "Recommended",
  "Interested",
  "Resume Prepared",
  "Ready for Review",
  "Applied",
  "Interview Scheduled",
  "Shortlisted",
  "Rejected",
  "Withdrawn",
  "Offer Received",
];

export type JobRow = {
  id: string;
  title: string;
  company_name: string;
  location_raw: string | null;
  work_arrangement: WorkArrangement | null;
  posted_at: string | null;
  discovered_at: string;
  freshness_class: FreshnessClass;
  primary_source_code: string | null;
  canonical_url: string;
  description: string | null;
};

export type JobMatchRow = {
  id: string;
  job_id: string;
  match_score: number;
  matched_skills: string[];
  missing_skills: string[];
  recommendation: string | null;
  explanation: string | null;
  experience_match: string | null;
  location_match: string | null;
  seniority_match: string | null;
  risk_factors: string[];
  scoring_breakdown: Record<string, number>;
};

export type ApplicationRow = {
  id: string;
  job_id: string;
  status: ApplicationStatus;
  applied_at: string | null;
  user_confirmed_applied: boolean;
  recruiter_name: string | null;
  recruiter_email: string | null;
  notes: string | null;
  interview_notes: unknown[];
  reapply_override: boolean;
  status_changed_at: string;
  jobs?: JobRow | null;
};
