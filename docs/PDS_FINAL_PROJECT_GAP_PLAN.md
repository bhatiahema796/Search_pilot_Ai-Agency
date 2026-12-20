# PDS final-project gap plan for SearchPilot AI

## 1. Scope decision

Adapt SearchPilot AI itself into the PDS final-project application.

The proposed data-science task is:

- Predict whether an assigned task will be completed.
- Target: `1` for status `Completed`; `0` for other terminal/non-terminal statuses.
- Initial source: SearchPilot's SQLite `tasks` and `projects` tables.
- Initial model: a demonstrative task-completion classifier.

This task and data source are a reasonable fit for the SearchPilot application,
but the current 79-task sample is too small for a strong production claim.
The dataset must be expanded or the report must state the limitation clearly.

## 2. Mandatory project gaps

### Data science

Implemented in part:

- Raw and processed SearchPilot task exports.
- A reproducible data/feature script.
- A trained task-completion model file.
- A dashboard-facing ML section.

Missing or incomplete:

- A documented dataset approval and licence/ownership statement.
- Data dictionary and dataset version/checksum.
- Data validation, cleaning and before/after evidence.
- Executed 01–06 notebooks with HTML exports.
- At least three compared algorithms and hyperparameter tuning.
- Cross-validation with mean and standard deviation.
- Held-out test metrics and curves/analysis.
- Permutation importance or SHAP.
- Error analysis and fairness/privacy review.
- Model card and reproducible end-to-end pipeline.

### Application

Implemented in part:

- Streamlit dashboard.
- Agency modules and ML dashboard.
- SQLite persistence.

Missing or incomplete:

- Separate secure backend/API for authentication and authorization.
- Separate secure Admin and User / Analyst dashboards.
- Bcrypt password storage and session timeout.
- Backend-enforced role permissions.
- Data upload validation and dataset versions.
- EDA, insights, single/batch prediction, model management and report modules.
- Prediction history scoped to a user.
- Audit log for protected actions.
- REST API endpoint set described in the guidelines.

### Submission and operations

Missing:

- Final report PDF/DOCX.
- PRD, TRD, Data Science Design, UI/UX, flow, diagrams and implementation plan.
- Local Setup Guide PDF plus tested clean-machine evidence.
- Database export/seed and test accounts.
- Presentation PPTX/PDF.
- Public HTTPS demo that remains available.
- Google Drive "Anyone with link" screen recording.
- Credentials and Access PDF/private `.env`.
- Complete required ZIP folder structure.
- Declaration and references.

## 3. Implementation order

1. Expand/validate the SearchPilot task dataset and define the target precisely.
2. Add a versioned raw/processed export and data dictionary/checksums.
3. Refactor src/ into data, features, models, utils and an end-to-end pipeline.
4. Add executed notebooks 01–06 and HTML exports.
5. Compare at least three algorithms; tune and cross-validate; save final model.
6. Add backend authentication/authorization and role-scoped data.
7. Implement required application modules and exports.
8. Add tests and a reproducible database setup.
9. Create Docker, setup/run scripts and exact environment documentation.
10. Run clean-machine/Docker evidence and deployment.
11. Create report/documentation/PPT from verified project facts.
12. Record and package the complete submission.

## 4. Honest current status

The repository is not yet complete enough to satisfy this PDF. In particular,
current dashboard access and password handling are not equivalent to secure,
backend-enforced role-based access, and no public HTTPS demo or mandatory
submission package should be claimed yet.

The current one-split 95% task-completion result is not robust evidence for
the guideline's validation requirements.
