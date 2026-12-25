CREATE TABLE IF NOT EXISTS systems (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL, organization TEXT, industry TEXT NOT NULL,
  purpose TEXT, model_type TEXT, data_sources TEXT, affected_people TEXT,
  geography TEXT, human_involvement TEXT, owner TEXT,
  uses_personal_data INTEGER DEFAULT 1, uses_profiling INTEGER DEFAULT 0,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS assessments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  system_id INTEGER NOT NULL REFERENCES systems(id) ON DELETE CASCADE,
  category TEXT NOT NULL, likelihood INTEGER, impact INTEGER, score INTEGER,
  band TEXT, rationale TEXT, mitigation TEXT, evidence_present INTEGER DEFAULT 0,
  residual REAL, needs_review INTEGER DEFAULT 0, review_reason TEXT,
  updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(system_id, category)
);
CREATE TABLE IF NOT EXISTS assessment_history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  system_id INTEGER, category TEXT, likelihood INTEGER, impact INTEGER,
  score INTEGER, band TEXT, rationale TEXT, recorded_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS controls (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  system_id INTEGER NOT NULL REFERENCES systems(id) ON DELETE CASCADE,
  mapping_id TEXT NOT NULL, framework TEXT, requirement TEXT, risk_category TEXT,
  description TEXT, owner_role TEXT DEFAULT '', status TEXT DEFAULT 'Not started',
  evidence_ref TEXT DEFAULT '', review_date TEXT DEFAULT '',
  verification TEXT DEFAULT 'Unverified',
  UNIQUE(system_id, mapping_id)
);
CREATE TABLE IF NOT EXISTS change_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  system_id INTEGER, change_type TEXT, detail TEXT, triggered_json TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS fairness_runs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  system_id INTEGER, dataset TEXT, metrics_json TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
