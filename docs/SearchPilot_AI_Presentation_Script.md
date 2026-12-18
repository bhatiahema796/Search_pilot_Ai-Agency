# SearchPilot AI - Detailed Presentation Script

## Slide 1 - SearchPilot AI submission demo

“Good morning/afternoon. This presentation demonstrates SearchPilot AI, an
autonomous SEO and AEO agency dashboard. I will show the local working demo,
task workflow, integrations, sample inputs, and submission status. Where the
public URL or video link is pending, I will identify that clearly rather than
claiming it is complete.”

## Slide 2 - Submission requirements

“The submission requires a working demo, local and hosted access, sample
inputs, credentials, repository information, and a demo-video link. The project
currently provides a working local Streamlit demo and submission assets. Hosted
access and the uploaded video remain environment/deployment steps.”

## Slide 3 - Working demo status

“The dashboard and SQLite task system are implemented. Assign task, live task
board, reports, CSV export, chat, and integrations are present. Google Sheets
and AI execution depend on valid secrets. One limitation is that the app has
only a Boss login: employee roles are role views, not separate authenticated
accounts.”

## Slide 4 - System overview

“The agency contains a Project Manager, six specialist roles, and a Quality
Auditor. Streamlit is the user interface, SQLite stores projects and tasks,
the worker executes employee instructions, and external integrations provide
AI, Sheets, and email functionality.”

## Slide 5 - Architecture and data flow

“The Boss registers or assigns work. The dashboard stores it in SQLite and
syncs to Google Sheets. The worker invokes the configured AI API and writes
status/output or failure back. The Quality Auditor can approve or request a
revision. The live board is the key operational view.”

## Slide 6 - Local setup

“To run locally, unzip the package, create a virtual environment, install
requirements, copy private test values into the project .env, initialize
Sheets if needed, run Streamlit, and open localhost. Do not use or publish
real secret values.”

## Slide 7 - Sample inputs

“Three sample-input reference files are included: a RocketBean website URL,
client-registration values, and Boss-task values. At present these are
copy/paste inputs rather than automatic file imports. A future version should
add upload/import controls if automatic import is required.”

## Slide 8 - Dashboard walkthrough

“In the live demo, start by logging in as Boss and show the overview. Then show
Client registration or Assign task. Submit a sample, confirm the success
message/project or task ID, open the live board, and filter by employee and
status. Finish with Reports and CSV export.”

## Slide 9 - Task assignment and execution

“Now show the full task lifecycle: Queued or Assigned, In Progress, Under
Review, revision if applicable, and Completed or Failed. Explain that the
Quality Auditor status is different from the employee task status. If an AI
call fails, the workflow should represent that failure rather than showing a
fabricated result.”

## Slide 10 - Google Sheets and email

“The Sheets ledger is one operational task ledger. Existing task IDs should
be updated rather than duplicated. The email report is a separate integration
that reads task status and can send a summary. Credentials must be deployment
secrets.”

## Slide 11 - Credentials and access

“The private credentials document lists the hosted URL and demo-video link
when available, the local URL, GitHub repository, Boss test login, and
environment variables. Employee roles have no separate authentication in the
current build. Real secret values belong only in a private submission package.”

## Slide 12 - Honest limitation and risk log

“I have not claimed a public deployment or Drive link unless it is confirmed.
OpenRouter is an external hosted API rather than a trained model bundled in
the ZIP. AI and quality-review failures can block the final report. Secret
values exposed previously must be rotated. In the final demo, say only what
the run evidence supports.”

## Slide 13 - Submission close-out checklist

“Before delivery, deploy and test HTTPS, upload and permission-test the video,
refresh the private credentials PDF, test sample inputs and the ZIP on a clean
machine, update the README and URLs, rebuild, and verify no .env or service
account JSON is accidentally included.”
