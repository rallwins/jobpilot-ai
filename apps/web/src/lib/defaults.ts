export const DEFAULT_PROFILE = {
  full_name: "Candidate",
  headline: "AI Solutions Architect | Cloud & Data Architecture",
  preferred_timezone: "Asia/Kolkata",
  summary_bullets: [
    "20+ years of software engineering and architecture experience",
    "Solutions Architecture and Technology Leadership",
    "AI, GenAI, LLM, RAG and Agentic AI",
    "AWS Cloud Architecture",
    "Databricks, Lakehouse, Delta Lake and Unity Catalog",
    "Data Engineering, PySpark, SQL and dbt",
    "Java, Spring Boot and Microservices",
    "Python and Full Stack Development",
    "Enterprise application modernization",
    "Cloud security, governance and architecture",
    "Technical project and stakeholder management",
  ],
} as const;

export const DEFAULT_PREFERENCES = {
  target_roles: {
    primary: [
      "AI Solutions Architect",
      "AI Architect",
      "Senior AI Architect",
      "GenAI Solutions Architect",
    ],
    secondary: [
      "Solutions Architect",
      "Cloud Solutions Architect",
      "Enterprise Architect",
      "Technical Architect",
    ],
    third: [
      "Project Manager – Cloud",
      "Technical Project Manager",
      "Cloud Delivery Manager",
    ],
  },
  locations: {
    preferred: [
      "Thiruvananthapuram, Kerala, India",
      "Remote – India",
      "Remote – Worldwide (Indian applicants eligible)",
    ],
    exclude_relocation_by_default: true,
    exclude_hybrid_outside_preferred_unless_approved: true,
  },
  work_arrangements: ["remote", "hybrid", "onsite"],
  match_weights: {
    technical_skill: 30,
    architecture_leadership: 25,
    responsibilities: 20,
    experience_requirements: 10,
    location_work_arrangement: 10,
    freshness: 5,
  },
  min_match_score: 70,
  freshness_hours: 48,
  email_digest_enabled: true,
  exclude_relocation: true,
  source_toggles: {
    greenhouse: true,
    lever: true,
    ashby: true,
    remote_boards: true,
    company_careers: true,
    indeed: false,
    linkedin: false,
    naukri: false,
    manual: true,
  },
} as const;
