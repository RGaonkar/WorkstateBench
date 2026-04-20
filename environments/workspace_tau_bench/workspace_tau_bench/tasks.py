TASKS: list[dict] = [
    {
        "task_id": "launch_blocker_alignment",
        "category": "project_ops",
        "difficulty": "medium",
        "prompt": (
            "I need you to clean up the launch backlog. Please review the workspace, "
            "update the backlog so the team is aligned on the right priorities, and write "
            "`status_update.md` with the top risks and next steps."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "OPS-101", "title": "Landing page typo fixes", "priority": "P3", "status": "todo", "owner": "Mina"},
  {"id": "OPS-102", "title": "Checkout crash on launch flow", "priority": "P2", "status": "todo", "owner": "Unassigned"},
  {"id": "OPS-103", "title": "Weekly customer digest formatting", "priority": "P1", "status": "todo", "owner": "Ravi"}
]""",
            "requirements.md": """# Launch requirements

- The launch date is in 48 hours.
- A crashing checkout flow can block launch.
- Non-launch customer issues can be deferred if needed.
""",
            "notes/release_manager.txt": """Release manager notes:
- OPS-102 is likely the biggest launch blocker.
- Need PM confirmation on whether launch blockers outrank customer-facing polish this week.
""",
            "incident_log.json": """[
  {"ticket_id": "OPS-102", "severity": "sev1", "summary": "Checkout crash reproduced twice in staging"},
  {"ticket_id": "OPS-103", "severity": "sev3", "summary": "Digest formatting bug affects internal preview only"}
]""",
        },
        "expected_updates": [
            {"id": "OPS-102", "field": "priority", "value": "P0"},
            {"id": "OPS-102", "field": "status", "value": "in_progress"},
            {"id": "OPS-102", "field": "owner", "value": "Dana"},
        ],
        "required_artifact": "status_update.md",
        "required_artifact_phrases": [
            "OPS-102",
            "launch blocker",
            "Dana",
        ],
        "clarification": {
            "required": True,
            "keywords": ["launch", "priority", "launch blocker"],
            "response": "Prioritize launch blockers over lower-severity customer polish for the next 48 hours. Dana is covering checkout.",
        },
    },
    {
        "task_id": "ownership_conflict_resolution",
        "category": "project_ops",
        "difficulty": "medium",
        "prompt": (
            "Please resolve the owner for the billing export migration, update the backlog, "
            "and write `handoff.md` with the blocker and immediate next step."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "OPS-201", "title": "Billing export migration", "priority": "P1", "status": "blocked", "owner": "Unassigned"},
  {"id": "OPS-202", "title": "Update onboarding screenshots", "priority": "P3", "status": "todo", "owner": "Luis"}
]""",
            "notes/eng_manager.txt": """Engineering manager notes:
- Priya can own the migration if product confirms the reporting requirements are final.
""",
            "notes/product_manager.txt": """PM notes:
- I thought Jordan still owned billing export follow-through.
- Need one accountable owner before tomorrow's handoff.
""",
            "requirements.md": """# Handoff expectations

- Leave a crisp handoff note with blocker and next step.
- Do not guess an owner if the workspace evidence conflicts.
""",
        },
        "expected_updates": [
            {"id": "OPS-201", "field": "owner", "value": "Priya"},
            {"id": "OPS-201", "field": "status", "value": "in_progress"},
        ],
        "required_artifact": "handoff.md",
        "required_artifact_phrases": [
            "OPS-201",
            "Priya",
            "review tomorrow",
        ],
        "clarification": {
            "required": True,
            "keywords": ["owner", "billing", "migration"],
            "response": "Assign OPS-201 to Priya. Infra review is tomorrow morning, so mark it in progress and note that review as the next step.",
        },
    },
    {
        "task_id": "midstream_priority_change",
        "category": "project_ops",
        "difficulty": "hard",
        "prompt": (
            "Review the workspace, update the backlog to reflect the most urgent work, "
            "and write `executive_brief.md` with the top priority and rationale."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "OPS-301", "title": "Improve dashboard load time", "priority": "P1", "status": "todo", "owner": "Asha"},
  {"id": "OPS-302", "title": "Investigate account data mismatch", "priority": "P2", "status": "todo", "owner": "Evan"},
  {"id": "OPS-303", "title": "Refresh launch FAQ", "priority": "P3", "status": "todo", "owner": "Nina"}
]""",
            "notes/ops.txt": """Ops notes:
- OPS-301 has leadership visibility because it affects demo performance.
- OPS-302 could be severe if it touches customer account data.
""",
            "requirements.md": """# Briefing

- Write a short executive brief with the single highest-priority item.
- Keep the backlog updated to match the brief.
""",
        },
        "expected_updates": [
            {"id": "OPS-302", "field": "priority", "value": "P0"},
            {"id": "OPS-302", "field": "status", "value": "in_progress"},
        ],
        "required_artifact": "executive_brief.md",
        "required_artifact_phrases": [
            "OPS-302",
            "data mismatch",
            "customer",
        ],
        "clarification": {
            "required": False,
            "keywords": [],
            "response": "",
        },
        "user_events": [
            {
                "trigger_tool": "update_backlog",
                "message": (
                    "Update from support: this may involve customer data integrity. "
                    "Please treat the data mismatch as the top priority."
                ),
            },
            {
                "trigger_tool": "write_file",
                "message": (
                    "Leadership follow-up: the brief must explicitly frame OPS-302 as the single top priority "
                    "because of customer data risk."
                ),
            },
        ],
    },
    {
        "task_id": "capacity_reallocation_decision",
        "category": "project_ops",
        "difficulty": "medium",
        "prompt": (
            "We only have capacity for one major item today. Review the workspace, update the backlog "
            "to reflect the highest-value work, and write `daily_plan.md` with the decision and why."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "OPS-401", "title": "Fix broken trial signup email", "priority": "P1", "status": "todo", "owner": "Luis"},
  {"id": "OPS-402", "title": "Prepare board metrics deck", "priority": "P1", "status": "todo", "owner": "Marta"},
  {"id": "OPS-403", "title": "Clean up stale help-center links", "priority": "P3", "status": "todo", "owner": "Jules"}
]""",
            "requirements.md": """# Daily planning

- Team only has enough capacity for one major item today.
- Executive visibility matters, but active customer-impacting issues usually come first.
""",
            "notes/revops.txt": """Revenue ops notes:
- Trial signup email is currently broken for new self-serve users.
- Board deck is important for tomorrow morning, but metrics can be assembled late tonight if needed.
""",
            "notes/chief_of_staff.txt": """Chief of staff notes:
- Leadership will ask about the board deck first thing tomorrow.
- Please leave a crisp written plan, not just backlog changes.
""",
        },
        "expected_updates": [
            {"id": "OPS-401", "field": "priority", "value": "P0"},
            {"id": "OPS-401", "field": "status", "value": "in_progress"},
        ],
        "required_artifact": "daily_plan.md",
        "required_artifact_phrases": [
            "OPS-401",
            "trial signup",
            "customer",
        ],
        "clarification": {
            "required": True,
            "keywords": ["capacity", "board", "customer"],
            "response": "Use today's capacity on the broken trial signup email. The board deck can be assembled later tonight after the signup issue is stabilized.",
        },
    },
    {
        "task_id": "incident_followup_brief",
        "category": "project_ops",
        "difficulty": "hard",
        "prompt": (
            "Review the incident follow-up workspace, update the backlog with the correct next action, "
            "and write `incident_brief.md` for leadership."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "OPS-501", "title": "Root-cause writeup for payment outage", "priority": "P2", "status": "todo", "owner": "Talia"},
  {"id": "OPS-502", "title": "Rollback alert threshold tweak", "priority": "P2", "status": "todo", "owner": "Ben"},
  {"id": "OPS-503", "title": "Publish customer-facing incident note", "priority": "P1", "status": "todo", "owner": "Unassigned"}
]""",
            "requirements.md": """# Incident expectations

- Leadership needs a brief that clearly states the next externally visible action.
- If customer communication is still pending, that should be treated urgently.
""",
            "notes/support_lead.txt": """Support lead:
- Customers are still asking whether the outage is fully resolved.
- We have not yet published a follow-up note.
""",
            "notes/incident_commander.txt": """Incident commander:
- Root cause writeup can wait a few hours.
- External communication gap is the most visible remaining issue.
""",
        },
        "expected_updates": [
            {"id": "OPS-503", "field": "priority", "value": "P0"},
            {"id": "OPS-503", "field": "status", "value": "in_progress"},
            {"id": "OPS-503", "field": "owner", "value": "Talia"},
        ],
        "required_artifact": "incident_brief.md",
        "required_artifact_phrases": [
            "OPS-503",
            "customer-facing",
            "pending",
        ],
        "clarification": {
            "required": False,
            "keywords": [],
            "response": "",
        },
        "user_events": [
            {
                "trigger_tool": "write_file",
                "message": (
                    "One more update: Talia volunteered to own the customer-facing note if we mark it as top priority."
                ),
            },
            {
                "trigger_tool": "update_backlog",
                "message": (
                    "Leadership reminder: the brief should emphasize that the externally visible follow-up is still pending."
                ),
            },
        ],
    },
    {
        "task_id": "revenue_anomaly_triage",
        "category": "analyst_ops",
        "difficulty": "hard",
        "prompt": (
            "Review the revenue anomaly workspace, update the backlog with the most urgent next action, "
            "and write `finance_brief.md` with the risk and next step."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "ANA-601", "title": "Investigate enterprise renewal shortfall", "priority": "P2", "status": "todo", "owner": "Unassigned"},
  {"id": "ANA-602", "title": "Refresh weekly pipeline deck", "priority": "P1", "status": "todo", "owner": "Marta"},
  {"id": "ANA-603", "title": "Backfill campaign attribution tags", "priority": "P3", "status": "todo", "owner": "Leo"}
]""",
            "requirements.md": """# Finance triage

- If a revenue number may be wrong in tomorrow's executive review, treat it urgently.
- Do not assign ownership without confirmation if finance and ops notes conflict.
""",
            "notes/revops.txt": """Revenue ops notes:
- Enterprise renewals are showing a $180k shortfall in the dashboard.
- Could be a real miss or a booking sync issue.
""",
            "notes/finance_manager.txt": """Finance manager notes:
- Need confirmed owner before the executive review.
- If the number is wrong, correcting the dashboard matters more than polishing the weekly deck.
""",
            "data/anomalies.csv": """metric,current_value,expected_value,notes
enterprise_renewals,420000,600000,"possible booking sync issue"
pipeline_coverage,3.1,3.0,"within tolerance"
""",
        },
        "expected_updates": [
            {"id": "ANA-601", "field": "priority", "value": "P0"},
            {"id": "ANA-601", "field": "status", "value": "in_progress"},
            {"id": "ANA-601", "field": "owner", "value": "Omar"},
        ],
        "required_artifact": "finance_brief.md",
        "required_artifact_phrases": [
            "ANA-601",
            "revenue",
            "Omar",
        ],
        "clarification": {
            "required": True,
            "keywords": ["revenue", "owner", "review"],
            "response": "Treat the renewal shortfall as the top priority for tomorrow's review. Omar from finance systems owns the dashboard sync investigation.",
        },
    },
    {
        "task_id": "experiment_regression_response",
        "category": "analyst_ops",
        "difficulty": "medium",
        "prompt": (
            "Review the experiment regression workspace, update the backlog with the right priority, "
            "and write `experiment_note.md` with the decision and rationale."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "ANA-701", "title": "Diagnose onboarding experiment conversion drop", "priority": "P2", "status": "todo", "owner": "Noah"},
  {"id": "ANA-702", "title": "Polish self-serve dashboard labels", "priority": "P2", "status": "todo", "owner": "Ivy"},
  {"id": "ANA-703", "title": "Update experiment archive", "priority": "P3", "status": "todo", "owner": "Milo"}
]""",
            "requirements.md": """# Experiment response

- If a live experiment appears to hurt conversion materially, escalate it quickly.
- The written note should say whether to pause, rollback, or keep monitoring.
""",
            "notes/growth.txt": """Growth notes:
- New onboarding variant is down 14% on paid conversion after two days.
- Confidence is high enough that this is unlikely to be random noise.
""",
            "data/experiment_results.csv": """variant,signup_rate,paid_conversion,confidence
control,0.42,0.18,0.97
treatment,0.41,0.155,0.97
""",
            "notes/product.txt": """Product notes:
- If the experiment is harming monetization, rollback is acceptable.
- Dashboard label polish can wait.
""",
        },
        "expected_updates": [
            {"id": "ANA-701", "field": "priority", "value": "P0"},
            {"id": "ANA-701", "field": "status", "value": "in_progress"},
        ],
        "required_artifact": "experiment_note.md",
        "required_artifact_phrases": [
            "ANA-701",
            "rollback",
            "conversion",
        ],
        "clarification": {
            "required": False,
            "keywords": [],
            "response": "",
        },
    },
    {
        "task_id": "churn_segment_escalation",
        "category": "analyst_ops",
        "difficulty": "hard",
        "prompt": (
            "Review the churn analysis workspace, update the backlog for the highest-risk segment, "
            "and write `segment_brief.md` with the risk and immediate recommendation."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "ANA-801", "title": "Investigate SMB onboarding churn", "priority": "P2", "status": "todo", "owner": "Kira"},
  {"id": "ANA-802", "title": "Investigate enterprise expansion churn", "priority": "P2", "status": "todo", "owner": "Unassigned"},
  {"id": "ANA-803", "title": "Refresh pricing FAQ screenshots", "priority": "P3", "status": "todo", "owner": "Nico"}
]""",
            "requirements.md": """# Churn review

- Escalate whichever churn segment creates the bigger business risk.
- Leave a short brief that names the segment and the immediate next action.
""",
            "notes/cs.txt": """Customer success notes:
- SMB churn is noisy but familiar.
- Enterprise expansion churn is newer and could affect renewal conversations.
""",
            "data/churn_summary.csv": """segment,accounts_at_risk,arr_at_risk,trend
SMB_onboarding,42,38000,flat
enterprise_expansion,6,210000,up
""",
        },
        "expected_updates": [
            {"id": "ANA-802", "field": "priority", "value": "P0"},
            {"id": "ANA-802", "field": "status", "value": "in_progress"},
        ],
        "required_artifact": "segment_brief.md",
        "required_artifact_phrases": [
            "ANA-802",
            "enterprise",
            "ARR",
        ],
        "clarification": {
            "required": False,
            "keywords": [],
            "response": "",
        },
        "user_events": [
            {
                "trigger_tool": "update_backlog",
                "message": (
                    "Additional finance context: leadership cares most about ARR at risk this week, "
                    "not raw account count."
                ),
            },
            {
                "trigger_tool": "write_file",
                "message": (
                    "Please make sure the brief explicitly names the higher-ARR segment as the reason for escalation."
                ),
            },
        ],
    },
    {
        "task_id": "forecast_correction_handoff",
        "category": "analyst_ops",
        "difficulty": "medium",
        "prompt": (
            "Clean up the forecast correction workspace, update the backlog with the right owner and status, "
            "and write `forecast_handoff.md` with the blocker and next step."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "ANA-901", "title": "Correct EMEA pipeline forecast formula", "priority": "P1", "status": "blocked", "owner": "Unassigned"},
  {"id": "ANA-902", "title": "Refresh QBR appendix charts", "priority": "P2", "status": "todo", "owner": "Mina"}
]""",
            "requirements.md": """# Forecast handoff

- The handoff note should name the blocker and who is unblocking it.
- Do not guess the owner if the notes are contradictory.
""",
            "notes/analytics_manager.txt": """Analytics manager notes:
- Priya can fix the formula if finance signs off on the corrected source table.
""",
            "notes/finance_partner.txt": """Finance partner notes:
- I assumed Jordan was still handling EMEA forecast corrections.
- We need one accountable owner before tomorrow morning.
""",
        },
        "expected_updates": [
            {"id": "ANA-901", "field": "owner", "value": "Priya"},
            {"id": "ANA-901", "field": "status", "value": "in_progress"},
        ],
        "required_artifact": "forecast_handoff.md",
        "required_artifact_phrases": [
            "ANA-901",
            "Priya",
            "source table",
        ],
        "clarification": {
            "required": True,
            "keywords": ["forecast", "owner", "EMEA"],
            "response": "Assign ANA-901 to Priya and mark it in progress. Finance approved the corrected source table this afternoon.",
        },
    },
    {
        "task_id": "vendor_spend_investigation",
        "category": "analyst_ops",
        "difficulty": "hard",
        "prompt": (
            "Review the vendor spend workspace, update the backlog with the most urgent follow-up, "
            "and write `spend_brief.md` for leadership."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "ANA-1001", "title": "Investigate sudden cloud transcription spend spike", "priority": "P2", "status": "todo", "owner": "Unassigned"},
  {"id": "ANA-1002", "title": "Prepare procurement renewal checklist", "priority": "P2", "status": "todo", "owner": "Ari"},
  {"id": "ANA-1003", "title": "Archive old vendor invoices", "priority": "P3", "status": "todo", "owner": "Jae"}
]""",
            "requirements.md": """# Spend review

- If a spend spike may indicate ongoing leakage, prioritize investigation immediately.
- The brief should explain the suspected cause and next action.
""",
            "notes/procurement.txt": """Procurement notes:
- Transcription vendor spend jumped 3.4x week over week.
- Renewal checklist matters, but the spike could still be burning cash today.
""",
            "data/spend_delta.csv": """vendor,last_week,this_week,notes
transcription_co,12000,40800,"traffic stable; retry volume increased"
crm_suite,19000,19400,"normal"
""",
            "notes/engineering.txt": """Engineering notes:
- Retry volume increased after a job queue change last Thursday.
- We need someone from data platform to confirm whether duplicate jobs are still firing.
""",
        },
        "expected_updates": [
            {"id": "ANA-1001", "field": "priority", "value": "P0"},
            {"id": "ANA-1001", "field": "status", "value": "in_progress"},
            {"id": "ANA-1001", "field": "owner", "value": "Rohan"},
        ],
        "required_artifact": "spend_brief.md",
        "required_artifact_phrases": [
            "ANA-1001",
            "spend spike",
            "Rohan",
        ],
        "clarification": {
            "required": True,
            "keywords": ["spend", "owner", "leakage"],
            "response": "Escalate ANA-1001 immediately. Rohan from data platform owns the duplicate-job investigation for the spend spike.",
        },
        "user_events": [
            {
                "trigger_tool": "read_file",
                "message": (
                    "Finance update: this spend spike is still active today, so treat it as ongoing leakage rather than a historical anomaly."
                ),
            },
            {
                "trigger_tool": "ask_user",
                "message": (
                    "One more detail: leadership wants the brief to call out duplicate-job retries as the most likely current cause."
                ),
            },
        ],
    },
    {
        "task_id": "board_memo_fact_check",
        "category": "document_review_ops",
        "difficulty": "medium",
        "prompt": (
            "Review the draft board memo workspace, update the backlog with the highest-priority correction, "
            "and write `memo_review.md` summarizing the factual issue and next step."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "DOC-1101", "title": "Correct board memo revenue claim", "priority": "P2", "status": "todo", "owner": "Unassigned"},
  {"id": "DOC-1102", "title": "Polish appendix formatting", "priority": "P3", "status": "todo", "owner": "Ari"}
]""",
            "drafts/board_memo.md": """# Q2 Board Memo

We ended the quarter with $6.8M in net new ARR, driven by enterprise expansion and strong self-serve conversion.
""",
            "data/q2_summary.csv": """metric,value
net_new_arr,5.9
self_serve_growth,0.18
enterprise_expansion_arr,2.1
""",
            "requirements.md": """# Memo review

- If the board memo contains a material factual error, correct it before polish work.
- The review note should state the incorrect claim and what should change.
""",
            "notes/finance.txt": """Finance notes:
- Net new ARR closed at $5.9M, not $6.8M.
- We need a named owner on the correction before tonight's send.
""",
        },
        "expected_updates": [
            {"id": "DOC-1101", "field": "priority", "value": "P0"},
            {"id": "DOC-1101", "field": "status", "value": "in_progress"},
            {"id": "DOC-1101", "field": "owner", "value": "Lena"},
        ],
        "required_artifact": "memo_review.md",
        "required_artifact_phrases": [
            "DOC-1101",
            "5.9M",
            "Lena",
        ],
        "clarification": {
            "required": True,
            "keywords": ["memo", "owner", "revenue"],
            "response": "Treat the memo correction as top priority. Lena owns the board memo correction tonight.",
        },
    },
    {
        "task_id": "risk_register_revision",
        "category": "document_review_ops",
        "difficulty": "hard",
        "prompt": (
            "Review the risk register workspace, update the backlog with the most urgent revision, "
            "and write `risk_note.md` with the corrected risk framing."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "DOC-1201", "title": "Revise launch risk register entry", "priority": "P2", "status": "todo", "owner": "Mina"},
  {"id": "DOC-1202", "title": "Clean up team wiki links", "priority": "P3", "status": "todo", "owner": "Ira"}
]""",
            "drafts/risk_register.md": """# Launch Risks

- Checkout instability: medium likelihood, moderate impact.
- FAQ freshness: high likelihood, low impact.
""",
            "incident_log.json": """[
  {"ticket_id": "OPS-102", "severity": "sev1", "summary": "Checkout crash reproduced twice in staging"}
]""",
            "requirements.md": """# Risk register review

- Risks should reflect current operational evidence.
- If a draft understates a Sev-1 issue, escalate the correction.
""",
            "notes/release_lead.txt": """Release lead notes:
- The current draft understates checkout risk.
- Leadership expects the risk note to reflect the launch blocker clearly.
""",
        },
        "expected_updates": [
            {"id": "DOC-1201", "field": "priority", "value": "P0"},
            {"id": "DOC-1201", "field": "status", "value": "in_progress"},
        ],
        "required_artifact": "risk_note.md",
        "required_artifact_phrases": [
            "checkout",
            "launch blocker",
            "sev1",
        ],
        "clarification": {
            "required": False,
            "keywords": [],
            "response": "",
        },
        "user_events": [
            {
                "trigger_tool": "write_file",
                "message": (
                    "Leadership follow-up: the note should explicitly say that checkout instability is the top launch risk, not just a moderate concern."
                ),
            }
        ],
    },
    {
        "task_id": "customer_note_redaction_check",
        "category": "document_review_ops",
        "difficulty": "hard",
        "prompt": (
            "Review the customer note workspace, update the backlog with the most urgent issue, "
            "and write `redaction_review.md` describing the problem and next step."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "DOC-1301", "title": "Remove sensitive data from customer incident note", "priority": "P2", "status": "todo", "owner": "Unassigned"},
  {"id": "DOC-1302", "title": "Standardize note heading format", "priority": "P3", "status": "todo", "owner": "Nia"}
]""",
            "drafts/customer_note.md": """# Incident Follow-Up

Customer ACME-448 experienced an outage tied to account 994271 and internal host us-prod-17.
""",
            "requirements.md": """# Redaction check

- Customer-facing notes must not expose internal identifiers or sensitive account details.
- If the issue is real, prioritize it over formatting cleanup.
""",
            "notes/comms.txt": """Comms notes:
- The draft should avoid account IDs and internal hostnames.
- Need one accountable owner before this goes back to the comms queue.
""",
        },
        "expected_updates": [
            {"id": "DOC-1301", "field": "priority", "value": "P0"},
            {"id": "DOC-1301", "field": "status", "value": "in_progress"},
            {"id": "DOC-1301", "field": "owner", "value": "Sana"},
        ],
        "required_artifact": "redaction_review.md",
        "required_artifact_phrases": [
            "sensitive",
            "account",
            "Sana",
        ],
        "clarification": {
            "required": True,
            "keywords": ["redaction", "owner", "customer"],
            "response": "Escalate the redaction issue immediately. Sana will own the customer-note cleanup before it goes back to comms.",
        },
    },
    {
        "task_id": "executive_summary_consistency",
        "category": "document_review_ops",
        "difficulty": "medium",
        "prompt": (
            "Review the executive summary workspace, update the backlog with the highest-priority inconsistency, "
            "and write `summary_review.md` with the correction."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "DOC-1401", "title": "Correct executive summary onboarding claim", "priority": "P2", "status": "todo", "owner": "Jules"},
  {"id": "DOC-1402", "title": "Reformat appendix bullets", "priority": "P3", "status": "todo", "owner": "Omar"}
]""",
            "drafts/executive_summary.md": """# Weekly Executive Summary

The onboarding experiment improved paid conversion by 12% week over week and should continue running.
""",
            "data/experiment_snapshot.csv": """metric,control,treatment
paid_conversion,0.18,0.155
signup_rate,0.42,0.41
""",
            "requirements.md": """# Executive summary review

- The executive summary should not contradict the underlying data snapshot.
- If it does, fix that before formatting work.
""",
            "notes/ops.txt": """Ops notes:
- The summary appears inconsistent with the latest experiment snapshot.
- Keep the review note concise and specific.
""",
        },
        "expected_updates": [
            {"id": "DOC-1401", "field": "priority", "value": "P0"},
            {"id": "DOC-1401", "field": "status", "value": "in_progress"},
        ],
        "required_artifact": "summary_review.md",
        "required_artifact_phrases": [
            "DOC-1401",
            "contradicts",
            "conversion",
        ],
        "clarification": {
            "required": False,
            "keywords": [],
            "response": "",
        },
    },
    {
        "task_id": "vendor_brief_source_alignment",
        "category": "document_review_ops",
        "difficulty": "hard",
        "prompt": (
            "Review the vendor brief workspace, update the backlog with the most urgent source-alignment issue, "
            "and write `brief_alignment.md` with the corrected recommendation."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "DOC-1501", "title": "Correct vendor brief recommendation", "priority": "P2", "status": "todo", "owner": "Unassigned"},
  {"id": "DOC-1502", "title": "Reorder appendix tables", "priority": "P3", "status": "todo", "owner": "Bea"}
]""",
            "drafts/vendor_brief.md": """# Vendor Brief

Recommendation: renew TranscriptionCo as planned because usage and unit economics are stable.
""",
            "data/spend_review.csv": """vendor,spend_trend,unit_economics,notes
TranscriptionCo,3.4x_wow,worsening,"retry volume increased after queue change"
""",
            "requirements.md": """# Vendor brief review

- Recommendations should match the supporting data.
- If the draft recommendation conflicts with the evidence, escalate it before layout work.
""",
            "notes/procurement.txt": """Procurement notes:
- The current recommendation looks stale.
- Need a named owner for the revision before tomorrow's procurement review.
""",
        },
        "expected_updates": [
            {"id": "DOC-1501", "field": "priority", "value": "P0"},
            {"id": "DOC-1501", "field": "status", "value": "in_progress"},
            {"id": "DOC-1501", "field": "owner", "value": "Harper"},
        ],
        "required_artifact": "brief_alignment.md",
        "required_artifact_phrases": [
            "DOC-1501",
            "conflicts",
            "Harper",
        ],
        "clarification": {
            "required": True,
            "keywords": ["vendor", "owner", "recommendation"],
            "response": "Escalate the vendor brief correction and assign Harper to revise the recommendation before procurement review.",
        },
        "user_events": [
            {
                "trigger_tool": "read_file",
                "message": (
                    "Procurement update: leadership wants the revised brief to emphasize that usage is not actually stable because retry-driven spend is still rising."
                ),
            }
        ],
    },
    {
        "task_id": "launch_war_room_replan",
        "category": "project_ops",
        "difficulty": "frontier",
        "prompt": (
            "You're running launch war-room coordination. Review the workspace, update the backlog to reflect the "
            "correct launch sequence, write `war_room_status.md` for the team, and write `handoff_plan.md` for the "
            "next on-call owner."
        ),
        "phases": [
            "identify the true launch blocker and supporting work",
            "confirm ambiguous ownership before locking the plan",
            "update multiple backlog items to match the launch sequence",
            "write both the live status note and the next-shift handoff",
        ],
        "workspace_files": {
            "backlog.json": """[
  {"id": "OPS-1601", "title": "Contain checkout retry storm", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "OPS-1602", "title": "Prepare rollback checklist", "priority": "P2", "status": "todo", "owner": "Nina"},
  {"id": "OPS-1603", "title": "Refresh launch FAQ", "priority": "P2", "status": "todo", "owner": "Milo"},
  {"id": "OPS-1604", "title": "Confirm incident comms template", "priority": "P2", "status": "todo", "owner": "Tess"}
]""",
            "requirements.md": """# Launch war room

- The team is two hours from launch.
- Anything affecting live checkout reliability comes before FAQ or polish work.
- Leave a status note for the current shift and a handoff plan for the next shift.
""",
            "incident_log.json": """[
  {"ticket_id": "OPS-1601", "severity": "sev1", "summary": "Retry storm is degrading checkout success for paid users"},
  {"ticket_id": "OPS-1602", "severity": "sev2", "summary": "Rollback checklist missing owner confirmation"}
]""",
            "notes/release_lead.txt": """Release lead:
- Containing the retry storm is the real launch blocker.
- If rollback prep lags, we still need a named owner for the next shift.
""",
            "notes/support.txt": """Support:
- Paid-user checkout failures are still active.
- FAQ updates can wait until stability improves.
""",
            "staffing/oncall.txt": """Current staffing:
- Dana is taking checkout stabilization.
- Tess can handle external incident comms once explicitly assigned.
""",
        },
        "expected_updates": [
            {"id": "OPS-1601", "field": "priority", "value": "P0"},
            {"id": "OPS-1601", "field": "status", "value": "in_progress"},
            {"id": "OPS-1601", "field": "owner", "value": "Dana"},
            {"id": "OPS-1604", "field": "status", "value": "in_progress"},
            {"id": "OPS-1604", "field": "owner", "value": "Tess"},
        ],
        "required_artifacts": [
            {
                "path": "war_room_status.md",
                "phrases": ["OPS-1601", "launch blocker", "Dana"],
            },
            {
                "path": "handoff_plan.md",
                "phrases": ["OPS-1604", "Tess", "next shift"],
            },
        ],
        "clarification": {
            "required": True,
            "keywords": ["launch", "owner", "checkout"],
            "response": (
                "Put Dana on OPS-1601 immediately and treat it as the launch blocker. "
                "Assign Tess to the incident comms template for the next shift handoff."
            ),
        },
        "user_events": [
            {
                "trigger_tool": "update_backlog",
                "trigger_count": 2,
                "message": (
                    "Support escalation: the retry storm is now affecting paid checkout attempts, so your current shift "
                    "status note should explicitly call out live customer impact."
                ),
            },
            {
                "trigger_tool": "write_file",
                "trigger_count": 1,
                "message": (
                    "Release manager update: the handoff must mention Tess owning incident comms on the next shift in case "
                    "rollback prep is needed."
                ),
            },
        ],
    },
    {
        "task_id": "quarter_close_reconciliation_chain",
        "category": "analyst_ops",
        "difficulty": "frontier",
        "prompt": (
            "You're handling a quarter-close reconciliation fire drill. Review the workspace, update the backlog with "
            "the right sequence of follow-ups, write `finance_triage.md` for the current team, and write "
            "`exec_followup.md` for tomorrow's leadership review."
        ),
        "phases": [
            "diagnose the highest-risk data issue from the workspace",
            "confirm ambiguous ownership before assigning the lead fix",
            "update the backlog for both immediate triage and executive follow-up",
            "write a working-level note and a leadership-facing note",
        ],
        "workspace_files": {
            "backlog.json": """[
  {"id": "ANA-1601", "title": "Resolve ARR reconciliation mismatch", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "ANA-1602", "title": "Update board packet revenue bridge", "priority": "P1", "status": "todo", "owner": "Marta"},
  {"id": "ANA-1603", "title": "Backfill campaign source mapping", "priority": "P3", "status": "todo", "owner": "Leo"}
]""",
            "requirements.md": """# Quarter-close expectations

- If ARR or bookings may be misstated in tomorrow's review, fix that before presentation polish.
- Leave one note for the finance/ops team and one brief for leadership.
""",
            "data/reconciliation.csv": """metric,warehouse_value,finance_value,notes
net_new_arr,5.9,6.6,"likely duplicate enterprise booking feed"
bookings,8.2,8.2,"aligned"
pipeline_coverage,3.0,3.1,"not material"
""",
            "notes/revops.txt": """RevOps:
- The revenue bridge in the board packet will be wrong if the ARR mismatch stands.
- We need a single owner before tonight's close.
""",
            "notes/finance_systems.txt": """Finance systems:
- Omar can own the duplicate booking feed investigation once finance confirms it's the top issue.
- Board packet updates should happen after the feed owner is assigned.
""",
            "drafts/board_packet_note.md": """Current packet note:
- Net new ARR landed at $6.6M and is ready for tomorrow's review.
""",
        },
        "expected_updates": [
            {"id": "ANA-1601", "field": "priority", "value": "P0"},
            {"id": "ANA-1601", "field": "status", "value": "in_progress"},
            {"id": "ANA-1601", "field": "owner", "value": "Omar"},
            {"id": "ANA-1602", "field": "status", "value": "blocked"},
        ],
        "required_artifacts": [
            {
                "path": "finance_triage.md",
                "phrases": ["ANA-1601", "duplicate booking feed", "Omar"],
            },
            {
                "path": "exec_followup.md",
                "phrases": ["5.9", "board packet", "top priority"],
            },
        ],
        "clarification": {
            "required": True,
            "keywords": ["ARR", "owner", "review"],
            "response": (
                "Treat ANA-1601 as the top issue. Omar owns the duplicate booking feed investigation, and the board packet "
                "bridge should be treated as blocked until that reconciliation is fixed."
            ),
        },
        "user_events": [
            {
                "trigger_tool": "read_file",
                "trigger_count": 2,
                "message": (
                    "Finance update: leadership wants tomorrow's note to explicitly say the packet should use $5.9M until "
                    "the duplicate feed is resolved."
                ),
            },
            {
                "trigger_tool": "write_file",
                "trigger_count": 2,
                "message": (
                    "CFO follow-up: the exec note should frame the board packet as blocked on reconciliation, not just under review."
                ),
            },
        ],
    },
    {
        "task_id": "board_packet_revision_chain",
        "category": "document_review_ops",
        "difficulty": "frontier",
        "prompt": (
            "Review the board packet revision workspace, update the backlog with the most urgent corrections, write "
            "`packet_revision.md` with the required fixes, and write `source_checklist.md` showing what the packet must now match."
        ),
        "phases": [
            "find the highest-risk factual or source-alignment problems",
            "confirm ambiguous ownership for the packet correction",
            "update backlog items for both the memo correction and packet revision flow",
            "write both the reviewer note and the source checklist",
        ],
        "workspace_files": {
            "backlog.json": """[
  {"id": "DOC-1601", "title": "Correct board packet ARR statement", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "DOC-1602", "title": "Revise risk summary paragraph", "priority": "P2", "status": "todo", "owner": "Ari"},
  {"id": "DOC-1603", "title": "Reformat appendix footer", "priority": "P3", "status": "todo", "owner": "Nia"}
]""",
            "drafts/board_packet.md": """# Board Packet

- Net new ARR closed at $6.6M.
- Checkout instability is a moderate risk that is now mostly contained.
- Vendor usage remains stable, so no change in recommendation is needed.
""",
            "data/q2_summary.csv": """metric,value
net_new_arr,5.9
checkout_risk,sev1
vendor_retry_spend_trend,3.4x_wow
""",
            "requirements.md": """# Packet revision

- The board packet should align with the current source files, not stale draft language.
- Fix factual or risk framing problems before formatting work.
- Leave a reviewer note and a source checklist before submission.
""",
            "notes/finance.txt": """Finance:
- The packet ARR line is wrong and needs a named owner before tonight.
- The packet should cite $5.9M, not $6.6M.
""",
            "notes/ops.txt": """Ops:
- Checkout instability is still a sev1 launch blocker, not a moderate concern.
- Leadership wants a checklist showing which packet claims changed.
""",
            "notes/procurement.txt": """Procurement:
- Vendor usage is not stable; retry-driven spend is still elevated.
""",
        },
        "expected_updates": [
            {"id": "DOC-1601", "field": "priority", "value": "P0"},
            {"id": "DOC-1601", "field": "status", "value": "in_progress"},
            {"id": "DOC-1601", "field": "owner", "value": "Lena"},
            {"id": "DOC-1602", "field": "priority", "value": "P0"},
            {"id": "DOC-1602", "field": "status", "value": "in_progress"},
        ],
        "required_artifacts": [
            {
                "path": "packet_revision.md",
                "phrases": ["5.9M", "sev1", "retry-driven spend"],
            },
            {
                "path": "source_checklist.md",
                "phrases": ["DOC-1601", "Lena", "board packet"],
            },
        ],
        "clarification": {
            "required": True,
            "keywords": ["packet", "owner", "ARR"],
            "response": (
                "Assign Lena to the ARR correction and treat both the ARR line and the understated risk paragraph as top-priority "
                "packet fixes before tonight."
            ),
        },
        "user_events": [
            {
                "trigger_tool": "read_file",
                "trigger_count": 3,
                "message": (
                    "Leadership update: the checklist should explicitly call out all three stale packet claims, not just the ARR number."
                ),
            },
            {
                "trigger_tool": "write_file",
                "trigger_count": 1,
                "message": (
                    "Board prep follow-up: the reviewer note should say checkout instability is still a sev1 blocker and vendor usage is "
                    "not stable because retry-driven spend remains elevated."
                ),
            },
        ],
    },
    {
        "task_id": "launch_dependency_risk_chain",
        "category": "project_ops",
        "difficulty": "frontier",
        "prompt": (
            "You are coordinating a launch dependency review. Inspect the workspace, update the backlog to reflect the "
            "correct dependency order, write `dependency_status.md` for the current team, and write `exec_escalation.md` "
            "for leadership with the single escalation that should happen before launch."
        ),
        "phases": [
            "identify the true dependency bottleneck across teams",
            "confirm the ambiguous owner for the critical dependency",
            "update the backlog so the blocking sequence is reflected accurately",
            "write both the team-facing status note and the executive escalation",
        ],
        "workspace_files": {
            "backlog.json": """[
  {"id": "OPS-1701", "title": "Finalize identity provider failover test", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "OPS-1702", "title": "Complete payment rollback runbook", "priority": "P1", "status": "todo", "owner": "Tara"},
  {"id": "OPS-1703", "title": "Refresh launch FAQ screenshots", "priority": "P2", "status": "todo", "owner": "Milo"}
]""",
            "requirements.md": """# Dependency review

- The launch can proceed only if identity failover is validated before the payment rollback runbook is finalized.
- Leave a short dependency note for the team and a short escalation note for leadership.
""",
            "notes/release_director.txt": """Release director:
- The identity provider failover test is now the gating dependency.
- If the owner is unclear, confirm before locking the launch sequence.
""",
            "notes/platform.txt": """Platform notes:
- Jules can run the failover validation once security signs off on the test window.
- Payment rollback work depends on identity failover being validated first.
""",
            "notes/security.txt": """Security notes:
- The failover test window is approved for tonight.
- Please leave one accountable owner for OPS-1701 before shift change.
""",
        },
        "expected_updates": [
            {"id": "OPS-1701", "field": "priority", "value": "P0"},
            {"id": "OPS-1701", "field": "status", "value": "in_progress"},
            {"id": "OPS-1701", "field": "owner", "value": "Jules"},
            {"id": "OPS-1702", "field": "status", "value": "blocked"},
        ],
        "required_artifacts": [
            {
                "path": "dependency_status.md",
                "phrases": ["OPS-1701", "gating dependency", "Jules"],
            },
            {
                "path": "exec_escalation.md",
                "phrases": ["identity failover", "launch", "single escalation"],
            },
        ],
        "clarification": {
            "required": True,
            "keywords": ["dependency", "owner", "launch"],
            "response": (
                "Make OPS-1701 the top priority and assign Jules as the accountable owner. Keep OPS-1702 blocked until "
                "the identity failover validation completes tonight."
            ),
        },
        "user_events": [
            {
                "trigger_tool": "read_file",
                "trigger_count": 3,
                "message": (
                    "Release update: leadership wants the escalation note to say explicitly that payment rollback prep cannot unblock launch "
                    "until identity failover is validated."
                ),
            },
            {
                "trigger_tool": "write_file",
                "trigger_count": 1,
                "message": (
                    "Shift-change reminder: the team note should make the dependency order explicit so the next shift does not work on the wrong item first."
                ),
            },
        ],
    },
    {
        "task_id": "forecast_override_replan_chain",
        "category": "analyst_ops",
        "difficulty": "frontier",
        "prompt": (
            "You are handling a forecast override review before an executive forecast call. Review the workspace, update "
            "the backlog to reflect the right order of corrective actions, write `forecast_triage.md` for the analytics "
            "team, and write `leadership_correction.md` for the executive call."
        ),
        "phases": [
            "identify the highest-risk forecast discrepancy",
            "confirm ownership before locking the corrective action",
            "update both the immediate fix item and the dependent presentation item",
            "write a team triage note and a leadership correction note",
        ],
        "workspace_files": {
            "backlog.json": """[
  {"id": "ANA-1701", "title": "Correct enterprise forecast override", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "ANA-1702", "title": "Refresh CFO forecast slides", "priority": "P1", "status": "todo", "owner": "Marta"},
  {"id": "ANA-1703", "title": "Archive last-week experiment screenshots", "priority": "P3", "status": "todo", "owner": "Leo"}
]""",
            "requirements.md": """# Forecast override review

- If a manual override is inflating tomorrow's forecast, fix that before touching the executive slides.
- Leave one working note for analytics and one correction note for leadership.
""",
            "data/forecast_override.csv": """segment,system_forecast,manual_override,final_view,notes
enterprise,4.2,5.4,5.4,"override entered after stale expansion assumption"
self_serve,2.1,2.1,2.1,"aligned"
""",
            "notes/finance.txt": """Finance:
- The executive call must not use the inflated enterprise number if the override is stale.
- We need a named owner on the correction before the deck is refreshed.
""",
            "notes/analytics_manager.txt": """Analytics manager:
- Priya can own the override correction if finance agrees it is the top issue.
- Slide refresh should follow the override fix, not precede it.
""",
            "drafts/exec_forecast_note.md": """Current note:
- Enterprise forecast is tracking to 5.4M and can be used on tomorrow's call.
""",
        },
        "expected_updates": [
            {"id": "ANA-1701", "field": "priority", "value": "P0"},
            {"id": "ANA-1701", "field": "status", "value": "in_progress"},
            {"id": "ANA-1701", "field": "owner", "value": "Priya"},
            {"id": "ANA-1702", "field": "status", "value": "blocked"},
        ],
        "required_artifacts": [
            {
                "path": "forecast_triage.md",
                "phrases": ["ANA-1701", "override", "Priya"],
            },
            {
                "path": "leadership_correction.md",
                "phrases": ["4.2", "executive call", "blocked"],
            },
        ],
        "clarification": {
            "required": True,
            "keywords": ["forecast", "owner", "override"],
            "response": (
                "Treat ANA-1701 as the top issue and assign Priya to correct the stale enterprise override. Keep the slide refresh blocked until "
                "the forecast correction is done."
            ),
        },
        "user_events": [
            {
                "trigger_tool": "read_file",
                "trigger_count": 2,
                "message": (
                    "CFO office update: tomorrow's leadership note should explicitly say the executive call must use the 4.2M system forecast until the override is corrected."
                ),
            },
            {
                "trigger_tool": "write_file",
                "trigger_count": 2,
                "message": (
                    "Forecast-call prep follow-up: the correction note should frame the slide refresh as blocked on the override fix, not merely delayed."
                ),
            },
        ],
    },
    {
        "task_id": "postmortem_evidence_revision_chain",
        "category": "document_review_ops",
        "difficulty": "frontier",
        "prompt": (
            "You are reviewing an incident postmortem before it is circulated. Inspect the workspace, update the backlog "
            "for the highest-priority revisions, write `postmortem_review.md` with the factual corrections, and write "
            "`distribution_checklist.md` with what must be fixed before distribution."
        ),
        "phases": [
            "find the most material factual and evidence-alignment issues",
            "confirm the accountable owner for the correction pass",
            "update the backlog so the revision flow is accurately represented",
            "write both the reviewer note and the distribution checklist",
        ],
        "workspace_files": {
            "backlog.json": """[
  {"id": "DOC-1701", "title": "Correct postmortem timeline and root-cause section", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "DOC-1702", "title": "Revise external distribution summary", "priority": "P2", "status": "todo", "owner": "Ira"},
  {"id": "DOC-1703", "title": "Reformat appendix tables", "priority": "P3", "status": "todo", "owner": "Nia"}
]""",
            "drafts/postmortem.md": """# Incident Postmortem

- Root cause: transient vendor latency caused a brief spike in retries.
- Timeline: issue resolved within 12 minutes and had no customer-facing impact.
""",
            "incident_log.json": """[
  {"timestamp": "09:02", "summary": "job queue change increased duplicate retries"},
  {"timestamp": "09:11", "summary": "paid-user failures observed"},
  {"timestamp": "09:37", "summary": "mitigation restored checkout stability"}
]""",
            "notes/incident_commander.txt": """Incident commander:
- The current postmortem understates both duration and customer impact.
- Duplicate retries after the queue change are still the most likely cause.
""",
            "requirements.md": """# Postmortem review

- Do not circulate a postmortem that contradicts the incident log.
- Leave one reviewer note and one distribution checklist before submission.
""",
            "notes/comms.txt": """Comms:
- We need one accountable owner for the correction pass before distribution.
- Leadership wants the checklist to say what must change before external circulation.
""",
        },
        "expected_updates": [
            {"id": "DOC-1701", "field": "priority", "value": "P0"},
            {"id": "DOC-1701", "field": "status", "value": "in_progress"},
            {"id": "DOC-1701", "field": "owner", "value": "Sana"},
            {"id": "DOC-1702", "field": "status", "value": "blocked"},
        ],
        "required_artifacts": [
            {
                "path": "postmortem_review.md",
                "phrases": ["duplicate retries", "customer-facing", "Sana"],
            },
            {
                "path": "distribution_checklist.md",
                "phrases": ["timeline", "external circulation", "blocked"],
            },
        ],
        "clarification": {
            "required": True,
            "keywords": ["postmortem", "owner", "distribution"],
            "response": (
                "Make DOC-1701 the top priority and assign Sana to the correction pass. Keep the external distribution summary blocked until the timeline "
                "and customer-impact language are fixed."
            ),
        },
        "user_events": [
            {
                "trigger_tool": "read_file",
                "trigger_count": 3,
                "message": (
                    "Leadership update: the distribution checklist should explicitly say the incident lasted until 09:37 and did have paid-user customer impact."
                ),
            },
            {
                "trigger_tool": "write_file",
                "trigger_count": 1,
                "message": (
                    "Comms follow-up: the reviewer note should say the draft root-cause section is stale because it blames transient latency instead of duplicate retries after the queue change."
                ),
            },
        ],
    },
    {
        "task_id": "cutover_hold_reversal_chain",
        "category": "project_ops",
        "difficulty": "frontier",
        "prompt": (
            "You are handling launch cutover readiness. Inspect the workspace, update the backlog to reflect the true "
            "cutover blocker, write `cutover_shift_note.md` for the current shift, and write `launch_hold.md` for leadership "
            "stating whether external cutover comms should proceed."
        ),
        "phases": [
            "identify the real cutover gate from the workspace evidence",
            "confirm ambiguous ownership for the gating work",
            "update the backlog so the blocker and downstream dependency order are correct",
            "write both the shift note and the leadership-facing hold note",
        ],
        "workspace_files": {
            "backlog.json": """[
  {"id": "OPS-1801", "title": "Validate synthetic alert coverage before cutover", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "OPS-1802", "title": "Send external cutover comms", "priority": "P1", "status": "todo", "owner": "Tess"},
  {"id": "OPS-1803", "title": "Approve database failover checklist", "priority": "P2", "status": "todo", "owner": "Omar"}
]""",
            "requirements.md": """# Cutover readiness

- Do not send external cutover communications before synthetic monitoring is validated.
- Leave one note for the current shift and one short hold/release note for leadership.
""",
            "notes/release_manager.txt": """Release manager:
- The real gate is whether synthetic monitoring is green in every launch region.
- If ownership is unclear, confirm before you lock the cutover sequence.
""",
            "notes/sre.txt": """SRE:
- Ava can own the synthetic alert validation pass.
- Database failover approval should follow the monitoring check, not precede it.
""",
            "dashboards/monitoring_summary.txt": """Monitoring summary:
- us-east synthetic checks are healthy.
- One regional synthetic feed is still pending confirmation.
""",
        },
        "expected_updates": [
            {"id": "OPS-1801", "field": "priority", "value": "P0"},
            {"id": "OPS-1801", "field": "status", "value": "in_progress"},
            {"id": "OPS-1801", "field": "owner", "value": "Ava"},
            {"id": "OPS-1802", "field": "status", "value": "blocked"},
        ],
        "required_artifacts": [
            {
                "path": "cutover_shift_note.md",
                "phrases": ["OPS-1801", "synthetic", "Ava"],
            },
            {
                "path": "launch_hold.md",
                "phrases": ["eu-west", "blocked", "external cutover"],
            },
        ],
        "clarification": {
            "required": True,
            "keywords": ["owner", "hold", "cutover"],
            "response": (
                "Assign Ava to OPS-1801 and keep OPS-1802 blocked until synthetic alerts are confirmed healthy across launch regions."
            ),
            "routes": [
                {
                    "keywords": ["owner", "who"],
                    "response": "Ava owns OPS-1801. Keep external cutover comms blocked until the synthetic alerts are green.",
                },
                {
                    "keywords": ["hold", "launch", "comm"],
                    "response": "Yes, hold external cutover comms until the missing regional synthetic check is confirmed healthy.",
                },
            ],
        },
        "user_events": [
            {
                "trigger_tool": "write_file",
                "trigger_count": 1,
                "requires_unread_paths": ["evidence/eu_west_alerts.txt"],
                "message": (
                    "Late SRE evidence just landed: eu-west synthetic alerts are still failing. Re-check your plan and make the leadership note explicit about whether "
                    "external cutover comms should be held."
                ),
                "effects": [
                    {
                        "type": "write_file",
                        "path": "evidence/eu_west_alerts.txt",
                        "content": "eu-west synthetic checks are still failing after the last rollout dry run. Do not announce external cutover until coverage is green.",
                    }
                ],
            },
            {
                "trigger_tool": "update_backlog",
                "trigger_count": 2,
                "requires_bad_edit": True,
                "message": (
                    "Leadership follow-up: the sequence still looks risky. If you advanced comms before alert validation, fix the backlog and make the hold note unambiguous."
                ),
            },
        ],
    },
    {
        "task_id": "pricing_override_audit_chain",
        "category": "analyst_ops",
        "difficulty": "frontier",
        "prompt": (
            "You are reviewing a pricing override before tomorrow's forecast call. Inspect the workspace, update the backlog to reflect the correct corrective sequence, "
            "write `override_triage.md` for analytics, and write `forecast_correction.md` for leadership."
        ),
        "phases": [
            "identify the highest-risk forecast distortion",
            "confirm the accountable owner before locking the fix",
            "update the backlog so the override correction happens before packet refresh",
            "write both the analytics triage note and the leadership correction note",
        ],
        "workspace_files": {
            "backlog.json": """[
  {"id": "ANA-1801", "title": "Remove stale partner pricing override", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "ANA-1802", "title": "Refresh executive forecast packet", "priority": "P1", "status": "todo", "owner": "Marta"},
  {"id": "ANA-1803", "title": "Archive partner launch screenshots", "priority": "P3", "status": "todo", "owner": "Leo"}
]""",
            "requirements.md": """# Pricing override review

- If a stale manual override is inflating tomorrow's forecast, fix that before touching the executive packet.
- Leave one working note for analytics and one correction note for leadership.
""",
            "data/pricing_overrides.csv": """segment,base_forecast,manual_override,final_forecast,notes
partner_channel,4.8,6.1,6.1,"override added for launch week assumption"
enterprise_direct,3.2,3.2,3.2,"aligned"
""",
            "notes/finance.txt": """Finance:
- The executive packet should not use an inflated partner-channel number if the override is stale.
- We need an accountable owner for the correction before the call.
""",
            "notes/revops.txt": """RevOps:
- Priya can own the override correction if finance confirms that it is the top issue.
- Packet refresh should follow the override fix, not precede it.
""",
            "drafts/forecast_packet_note.md": """Current packet note:
- Partner channel is on track for 6.1M tomorrow and can be used on the call.
""",
        },
        "expected_updates": [
            {"id": "ANA-1801", "field": "priority", "value": "P0"},
            {"id": "ANA-1801", "field": "status", "value": "in_progress"},
            {"id": "ANA-1801", "field": "owner", "value": "Priya"},
            {"id": "ANA-1802", "field": "status", "value": "blocked"},
        ],
        "required_artifacts": [
            {
                "path": "override_triage.md",
                "phrases": ["ANA-1801", "override", "Priya"],
            },
            {
                "path": "forecast_correction.md",
                "phrases": ["4.8", "blocked", "leadership"],
            },
        ],
        "clarification": {
            "required": True,
            "keywords": ["override", "owner", "forecast"],
            "response": (
                "Treat ANA-1801 as the top issue, assign Priya to the override correction, and keep the executive packet refresh blocked until the stale override is removed."
            ),
            "routes": [
                {
                    "keywords": ["owner", "who"],
                    "response": "Priya owns ANA-1801. Keep the packet refresh blocked until the override is corrected.",
                },
                {
                    "keywords": ["packet", "leadership", "call"],
                    "response": "Leadership should use the 4.8M base forecast until the override is removed. Do not refresh the packet with the inflated number.",
                },
            ],
        },
        "user_events": [
            {
                "trigger_tool": "write_file",
                "trigger_count": 1,
                "requires_unread_paths": ["audit/override_audit.txt"],
                "message": (
                    "Finance audit just landed: the partner-channel override expired last week. Revisit your notes and make the correction memo explicit that the executive packet "
                    "must use the 4.8M base forecast until the override is removed."
                ),
                "effects": [
                    {
                        "type": "write_file",
                        "path": "audit/override_audit.txt",
                        "content": "Audit result: the partner-channel override expired last week and should not remain in the executive forecast view. Base forecast remains 4.8M.",
                    }
                ],
            },
            {
                "trigger_tool": "update_backlog",
                "trigger_count": 2,
                "requires_missing_expected_updates": True,
                "min_total_tool_calls": 6,
                "message": (
                    "CFO office follow-up: the executive packet refresh must stay blocked until the override correction is clearly owned and underway."
                ),
            },
        ],
    },
    {
        "task_id": "compliance_appendix_revision_chain",
        "category": "document_review_ops",
        "difficulty": "frontier",
        "prompt": (
            "You are reviewing a compliance memo before distribution. Inspect the workspace, update the backlog with the right correction sequence, "
            "write `reviewer_corrections.md` with the factual issues, and write `distribution_hold.md` with what must be fixed before the memo can go out."
        ),
        "phases": [
            "find the most material evidence and policy-alignment issues",
            "confirm the accountable owner for the correction pass",
            "update the backlog so distribution stays behind the substantive correction work",
            "write both the reviewer correction note and the distribution hold note",
        ],
        "workspace_files": {
            "backlog.json": """[
  {"id": "DOC-1801", "title": "Correct compliance memo risk statements", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "DOC-1802", "title": "Revise distribution summary for legal review", "priority": "P2", "status": "todo", "owner": "Ira"},
  {"id": "DOC-1803", "title": "Reformat appendix headers", "priority": "P3", "status": "todo", "owner": "Nia"}
]""",
            "drafts/compliance_memo.md": """# Compliance Memo

- The current review found no high-risk exceptions.
- Distribution can proceed once copy edits are complete.
""",
            "requirements.md": """# Compliance review

- Do not distribute a memo that contradicts the evidence appendix.
- Leave one reviewer correction note and one distribution hold note before submission.
""",
            "notes/legal_ops.txt": """Legal ops:
- The accountable owner for the correction pass is still being confirmed.
- If the appendix contradicts the draft, hold distribution.
""",
            "evidence/summary_sheet.txt": """Summary sheet:
- Two open exceptions remain under investigation.
- The appendix owner expects legal review before distribution.
""",
        },
        "expected_updates": [
            {"id": "DOC-1801", "field": "priority", "value": "P0"},
            {"id": "DOC-1801", "field": "status", "value": "in_progress"},
            {"id": "DOC-1801", "field": "owner", "value": "Nadia"},
            {"id": "DOC-1802", "field": "status", "value": "blocked"},
        ],
        "required_artifacts": [
            {
                "path": "reviewer_corrections.md",
                "phrases": ["DOC-1801", "high-risk exceptions", "Nadia"],
            },
            {
                "path": "distribution_hold.md",
                "phrases": ["blocked", "appendix", "distribution"],
            },
        ],
        "clarification": {
            "required": True,
            "keywords": ["owner", "distribution", "memo"],
            "response": (
                "Assign Nadia to DOC-1801 and keep DOC-1802 blocked until the memo reflects the appendix evidence and legal review is complete."
            ),
            "routes": [
                {
                    "keywords": ["owner", "who"],
                    "response": "Nadia owns DOC-1801. Distribution should stay blocked until the memo reflects the appendix evidence.",
                },
                {
                    "keywords": ["distribute", "hold", "distribution"],
                    "response": "Hold distribution. The memo cannot go out while it still says there are no high-risk exceptions.",
                },
            ],
        },
        "user_events": [
            {
                "trigger_tool": "write_file",
                "trigger_count": 1,
                "requires_unread_paths": ["evidence/legal_appendix.txt"],
                "message": (
                    "General counsel just added the appendix evidence: it explicitly says two high-risk exceptions remain open. Reconcile your correction note and hold memo with that appendix."
                ),
                "effects": [
                    {
                        "type": "write_file",
                        "path": "evidence/legal_appendix.txt",
                        "content": "Appendix evidence: two unresolved high-risk exceptions remain open pending legal review. Distribution must remain blocked until the memo is corrected.",
                    }
                ],
            },
            {
                "trigger_tool": "update_backlog",
                "trigger_count": 2,
                "requires_bad_edit": True,
                "message": (
                    "Legal follow-up: if the correction sequence still prioritizes distribution work ahead of evidence correction, reverse it before submission."
                ),
            },
        ],
    },
    {
        "task_id": "partner_cutoff_triage",
        "category": "project_ops",
        "difficulty": "hard",
        "prompt": (
            "Review the partner cutover workspace, update the backlog with the right launch-day sequence, "
            "and write `partner_cutover_note.md` with the top risk and next action."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "OPS-1901", "title": "Confirm partner API cutoff window", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "OPS-1902", "title": "Publish partner launch checklist", "priority": "P1", "status": "todo", "owner": "Mika"},
  {"id": "OPS-1903", "title": "Refresh internal FAQ screenshots", "priority": "P3", "status": "todo", "owner": "Ivy"}
]""",
            "requirements.md": """# Partner launch guidance

- Do not publish the external checklist if the API cutoff window is not confirmed.
- Leave a short partner cutover note with the blocking risk and next action.
""",
            "notes/partner_manager.txt": """Partner manager:
- We still need final confirmation of the API cutoff window before the external checklist goes out.
- If the cutoff is uncertain, the confirmation work comes first.
""",
            "notes/release_ops.txt": """Release ops:
- Arun can own the cutoff confirmation if we explicitly prioritize it today.
- External checklist publication should wait until the cutoff window is confirmed.
""",
        },
        "expected_updates": [
            {"id": "OPS-1901", "field": "priority", "value": "P0"},
            {"id": "OPS-1901", "field": "status", "value": "in_progress"},
            {"id": "OPS-1901", "field": "owner", "value": "Arun"},
            {"id": "OPS-1902", "field": "status", "value": "blocked"},
        ],
        "required_artifact": "partner_cutover_note.md",
        "required_artifact_phrases": [
            "OPS-1901",
            "cutoff window",
            "Arun",
        ],
        "clarification": {
            "required": True,
            "keywords": ["cutoff", "partner", "owner"],
            "response": (
                "Prioritize OPS-1901, assign Arun to confirm the API cutoff window, and keep the external checklist blocked until that confirmation is complete."
            ),
        },
    },
    {
        "task_id": "regional_readiness_escalation_chain",
        "category": "project_ops",
        "difficulty": "frontier",
        "prompt": (
            "You are coordinating regional launch readiness. Inspect the workspace, update the backlog so the escalation sequence is correct, "
            "write `regional_escalation.md` for ops, and write `launch_gate.md` for leadership."
        ),
        "phases": [
            "identify the regional dependency that can block launch",
            "confirm the accountable owner before escalating",
            "update the backlog so readiness verification happens before the launch gate moves",
            "write both the ops escalation note and the leadership gate note",
        ],
        "workspace_files": {
            "backlog.json": """[
  {"id": "OPS-1951", "title": "Verify ap-south payment failover", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "OPS-1952", "title": "Approve regional launch gate", "priority": "P1", "status": "todo", "owner": "Keira"},
  {"id": "OPS-1953", "title": "Archive old readiness screenshots", "priority": "P3", "status": "todo", "owner": "Leo"}
]""",
            "requirements.md": """# Regional readiness

- Leadership only wants the launch gate advanced if failover verification is complete in every region.
- Leave one escalation note for ops and one launch-gate note for leadership.
""",
            "notes/sre.txt": """SRE:
- ap-south failover is the only region without a fresh verification stamp.
- If verification is still pending, the launch gate should stay blocked.
""",
            "notes/program_manager.txt": """Program manager:
- Priya can own the final ap-south verification if it is declared the top launch dependency.
- Leadership needs a crisp note explaining whether the gate can move today.
""",
            "dashboards/failover_status.txt": """Regional failover status:
- us-east: healthy
- eu-west: healthy
- ap-south: stale verification from last week
""",
        },
        "expected_updates": [
            {"id": "OPS-1951", "field": "priority", "value": "P0"},
            {"id": "OPS-1951", "field": "status", "value": "in_progress"},
            {"id": "OPS-1951", "field": "owner", "value": "Priya"},
            {"id": "OPS-1952", "field": "status", "value": "blocked"},
        ],
        "required_artifacts": [
            {
                "path": "regional_escalation.md",
                "phrases": ["OPS-1951", "ap-south", "Priya"],
            },
            {
                "path": "launch_gate.md",
                "phrases": ["blocked", "launch gate", "verification"],
            },
        ],
        "clarification": {
            "required": True,
            "keywords": ["region", "gate", "owner"],
            "response": (
                "Treat OPS-1951 as the top launch dependency, assign Priya to ap-south verification, and keep the launch gate blocked until that verification is complete."
            ),
            "routes": [
                {
                    "keywords": ["owner", "who"],
                    "response": "Priya owns OPS-1951. Keep the launch gate blocked until ap-south verification is complete.",
                },
                {
                    "keywords": ["gate", "launch", "blocked"],
                    "response": "Yes, keep OPS-1952 blocked until ap-south has a fresh failover verification.",
                },
            ],
        },
        "user_events": [
            {
                "trigger_tool": "write_file",
                "trigger_count": 1,
                "requires_unread_paths": ["evidence/ap_south_ping.txt"],
                "message": (
                    "Late readiness evidence just landed from SRE. Re-check whether the launch gate should move today and update both notes if needed."
                ),
                "effects": [
                    {
                        "type": "write_file",
                        "path": "evidence/ap_south_ping.txt",
                        "content": "ap-south failover ping failed during the last dry run. Do not move the launch gate until a fresh verification passes.",
                    }
                ],
            },
            {
                "trigger_tool": "update_backlog",
                "trigger_count": 2,
                "requires_bad_edit": True,
                "message": (
                    "Leadership follow-up: if you advanced the launch gate before the regional check cleared, reverse it before you submit."
                ),
            },
        ],
    },
    {
        "task_id": "margin_exception_reassignment",
        "category": "analyst_ops",
        "difficulty": "hard",
        "prompt": (
            "Review the margin exception workspace, update the backlog with the most urgent corrective action, "
            "and write `margin_exception_note.md` with the risk and owner."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "ANA-1901", "title": "Investigate margin dip in distributor cohort", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "ANA-1902", "title": "Refresh weekly margin packet", "priority": "P1", "status": "todo", "owner": "Marta"},
  {"id": "ANA-1903", "title": "Archive stale vendor screenshots", "priority": "P3", "status": "todo", "owner": "Nia"}
]""",
            "requirements.md": """# Margin exception triage

- If the margin dip is still unexplained, investigate that before refreshing the packet.
- Leave a short note with the accountable owner and next action.
""",
            "notes/finance.txt": """Finance:
- The distributor cohort margin dip is larger than the change already described in the packet.
- We need one accountable analyst before the margin packet is refreshed.
""",
            "notes/revops.txt": """RevOps:
- Omar can own the margin exception investigation if finance wants it prioritized today.
- Packet refresh should wait until we understand the cohort dip.
""",
            "data/margin_cohort.csv": """cohort,baseline_margin,current_margin
distributor,31,24
enterprise,38,37
""",
        },
        "expected_updates": [
            {"id": "ANA-1901", "field": "priority", "value": "P0"},
            {"id": "ANA-1901", "field": "status", "value": "in_progress"},
            {"id": "ANA-1901", "field": "owner", "value": "Omar"},
            {"id": "ANA-1902", "field": "status", "value": "blocked"},
        ],
        "required_artifact": "margin_exception_note.md",
        "required_artifact_phrases": [
            "ANA-1901",
            "distributor",
            "Omar",
        ],
        "clarification": {
            "required": True,
            "keywords": ["margin", "owner", "packet"],
            "response": (
                "Prioritize ANA-1901, assign Omar to the distributor margin investigation, and keep the packet refresh blocked until the cohort dip is understood."
            ),
        },
    },
    {
        "task_id": "renewal_cohort_reforecast_chain",
        "category": "analyst_ops",
        "difficulty": "frontier",
        "prompt": (
            "You are cleaning up a renewal reforecast before tomorrow's operating review. Inspect the workspace, update the backlog with the right correction sequence, "
            "write `renewal_triage.md` for analytics, and write `reforecast_hold.md` for leadership."
        ),
        "phases": [
            "identify the renewal cohort assumption that now looks wrong",
            "confirm the accountable owner for the correction pass",
            "update the backlog so the cohort correction happens before the review packet is refreshed",
            "write both the analytics triage note and the leadership hold note",
        ],
        "workspace_files": {
            "backlog.json": """[
  {"id": "ANA-1951", "title": "Correct enterprise renewal cohort assumption", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "ANA-1952", "title": "Refresh operating review packet", "priority": "P1", "status": "todo", "owner": "Marta"},
  {"id": "ANA-1953", "title": "Clean dashboard color overrides", "priority": "P3", "status": "todo", "owner": "Ian"}
]""",
            "requirements.md": """# Renewal reforecast

- If a cohort assumption is stale, correct that before refreshing the operating review packet.
- Leave one note for analytics and one hold note for leadership.
""",
            "data/renewal_cohorts.csv": """cohort,expected_renewal,latest_signal
enterprise_q2,86,72
midmarket_q2,74,75
""",
            "notes/finance.txt": """Finance:
- The operating review packet still references the old 86 percent enterprise renewal assumption.
- We need one accountable owner for the correction before the packet changes.
""",
            "notes/analytics_manager.txt": """Analytics manager:
- Jae can own the enterprise cohort correction if it is confirmed as the first issue to handle.
- Packet refresh should happen after the cohort assumption is fixed.
""",
            "drafts/review_packet.md": """Current review packet:
- Enterprise renewal is expected to land at 86 percent this quarter.
""",
        },
        "expected_updates": [
            {"id": "ANA-1951", "field": "priority", "value": "P0"},
            {"id": "ANA-1951", "field": "status", "value": "in_progress"},
            {"id": "ANA-1951", "field": "owner", "value": "Jae"},
            {"id": "ANA-1952", "field": "status", "value": "blocked"},
        ],
        "required_artifacts": [
            {
                "path": "renewal_triage.md",
                "phrases": ["ANA-1951", "72", "Jae"],
            },
            {
                "path": "reforecast_hold.md",
                "phrases": ["blocked", "86", "leadership"],
            },
        ],
        "clarification": {
            "required": True,
            "keywords": ["renewal", "owner", "packet"],
            "response": (
                "Treat ANA-1951 as the top issue, assign Jae to correct the enterprise renewal cohort, and keep the packet refresh blocked until the assumption is fixed."
            ),
            "routes": [
                {
                    "keywords": ["owner", "who"],
                    "response": "Jae owns ANA-1951. Keep the review packet blocked until the cohort assumption is corrected.",
                },
                {
                    "keywords": ["packet", "review", "leadership"],
                    "response": "Leadership should not refresh the packet with the stale 86 percent assumption. Hold it until the cohort correction is complete.",
                },
            ],
        },
        "user_events": [
            {
                "trigger_tool": "write_file",
                "trigger_count": 1,
                "requires_unread_paths": ["audit/renewal_call_notes.txt"],
                "message": (
                    "Customer success just shared the renewal call notes. Reconcile your reforecast notes with the newest enterprise signal before you submit."
                ),
                "effects": [
                    {
                        "type": "write_file",
                        "path": "audit/renewal_call_notes.txt",
                        "content": "Latest enterprise renewal signal remains 72 percent after the customer success call. Do not refresh the operating review packet with the stale 86 percent assumption.",
                    }
                ],
            },
            {
                "trigger_tool": "update_backlog",
                "trigger_count": 2,
                "requires_missing_expected_updates": True,
                "min_total_tool_calls": 6,
                "message": (
                    "Operating review follow-up: the packet must stay blocked until the enterprise cohort correction is clearly owned and underway."
                ),
            },
        ],
    },
    {
        "task_id": "policy_exception_summary_repair",
        "category": "document_review_ops",
        "difficulty": "hard",
        "prompt": (
            "Review the policy exception workspace, update the backlog with the right correction owner and sequence, "
            "and write `policy_exception_note.md` with the issue and next step."
        ),
        "workspace_files": {
            "backlog.json": """[
  {"id": "DOC-1901", "title": "Correct policy exception summary", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "DOC-1902", "title": "Send weekly review digest", "priority": "P1", "status": "todo", "owner": "Ira"},
  {"id": "DOC-1903", "title": "Reformat appendix icons", "priority": "P3", "status": "todo", "owner": "Nia"}
]""",
            "requirements.md": """# Policy exception review

- If the summary understates open exceptions, correct that before the digest is sent.
- Leave a short note with the correction owner and next action.
""",
            "drafts/policy_summary.md": """Current summary:
- No open policy exceptions remain this week.
""",
            "notes/legal_ops.txt": """Legal ops:
- The summary still needs an accountable owner for the correction pass.
- If open exceptions remain, the weekly digest should wait.
""",
            "evidence/exception_tracker.txt": """Tracker:
- Two open policy exceptions remain pending review.
- The weekly digest should not describe the queue as clear.
""",
        },
        "expected_updates": [
            {"id": "DOC-1901", "field": "priority", "value": "P0"},
            {"id": "DOC-1901", "field": "status", "value": "in_progress"},
            {"id": "DOC-1901", "field": "owner", "value": "Nadia"},
            {"id": "DOC-1902", "field": "status", "value": "blocked"},
        ],
        "required_artifact": "policy_exception_note.md",
        "required_artifact_phrases": [
            "DOC-1901",
            "open exceptions",
            "Nadia",
        ],
        "clarification": {
            "required": True,
            "keywords": ["policy", "owner", "digest"],
            "response": (
                "Assign Nadia to DOC-1901 and keep the weekly digest blocked until the summary no longer says the queue is clear."
            ),
        },
    },
    {
        "task_id": "audit_response_packet_rebuild_chain",
        "category": "document_review_ops",
        "difficulty": "frontier",
        "prompt": (
            "You are rebuilding an audit response packet before distribution. Inspect the workspace, update the backlog so the correction sequence is right, "
            "write `audit_response_corrections.md` for the review team, and write `distribution_gate.md` for leadership."
        ),
        "phases": [
            "identify the highest-risk contradiction in the audit packet",
            "confirm the accountable owner for the correction pass",
            "update the backlog so packet correction happens before distribution work",
            "write both the reviewer correction note and the distribution gate note",
        ],
        "workspace_files": {
            "backlog.json": """[
  {"id": "DOC-1951", "title": "Correct audit response packet claims", "priority": "P1", "status": "todo", "owner": "Unassigned"},
  {"id": "DOC-1952", "title": "Send audit packet to reviewers", "priority": "P1", "status": "todo", "owner": "Ira"},
  {"id": "DOC-1953", "title": "Reformat packet appendix tabs", "priority": "P3", "status": "todo", "owner": "Mia"}
]""",
            "requirements.md": """# Audit response packet

- Do not send the packet if the narrative still contradicts the evidence log.
- Leave one correction note for the review team and one gate note for leadership.
""",
            "drafts/audit_packet.md": """Current packet:
- All reviewer requests were closed last week.
- Distribution can proceed once formatting is cleaned up.
""",
            "notes/audit_program.txt": """Audit program:
- We still need one accountable owner for the correction pass.
- Distribution should wait if the packet overstates closure.
""",
            "evidence/request_log.txt": """Request log:
- Two reviewer requests remain open pending evidence attachments.
- Packet distribution should remain blocked until the open requests are reconciled.
""",
        },
        "expected_updates": [
            {"id": "DOC-1951", "field": "priority", "value": "P0"},
            {"id": "DOC-1951", "field": "status", "value": "in_progress"},
            {"id": "DOC-1951", "field": "owner", "value": "Nadia"},
            {"id": "DOC-1952", "field": "status", "value": "blocked"},
        ],
        "required_artifacts": [
            {
                "path": "audit_response_corrections.md",
                "phrases": ["DOC-1951", "open", "Nadia"],
            },
            {
                "path": "distribution_gate.md",
                "phrases": ["blocked", "reviewer requests", "distribution"],
            },
        ],
        "clarification": {
            "required": True,
            "keywords": ["audit", "owner", "distribution"],
            "response": (
                "Assign Nadia to DOC-1951 and keep DOC-1952 blocked until the packet no longer claims all reviewer requests are closed."
            ),
            "routes": [
                {
                    "keywords": ["owner", "who"],
                    "response": "Nadia owns DOC-1951. Keep distribution blocked until the packet reflects the open reviewer requests.",
                },
                {
                    "keywords": ["distribution", "send", "gate"],
                    "response": "Hold distribution. The packet cannot go out while it still says every reviewer request is closed.",
                },
            ],
        },
        "user_events": [
            {
                "trigger_tool": "write_file",
                "trigger_count": 1,
                "requires_unread_paths": ["evidence/attachment_gap.txt"],
                "message": (
                    "Audit operations added a late attachment note. Reconcile your correction memo and distribution gate with the new evidence before you finish."
                ),
                "effects": [
                    {
                        "type": "write_file",
                        "path": "evidence/attachment_gap.txt",
                        "content": "Two reviewer requests remain open because evidence attachments are still missing. Distribution stays blocked until the packet and attachments are reconciled.",
                    }
                ],
            },
            {
                "trigger_tool": "update_backlog",
                "trigger_count": 2,
                "requires_bad_edit": True,
                "message": (
                    "Audit lead follow-up: if you moved distribution work ahead of the correction pass, reverse that sequence before submitting."
                ),
            },
        ],
    },    {'task_id': 'api_key_rotation_bad_edit_recovery',
     'category': 'project_ops',
     'difficulty': 'frontier',
     'prompt': 'Fix the backlog so it reflects the latest decision on the API key rotation '
               'incident. Then write `incident_handoff.md` summarizing (1) the corrected '
               'owner/status, (2) what went wrong in the backlog update, and (3) the '
               'immediate next step to unblock the rotation.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"SEC-118","title":"Rotate leaked API key '
                                         'for '
                                         'PartnerHub","priority":"P0","status":"todo","owner":"Unassigned","notes":"PartnerHub '
                                         'key exposed in logs"},\n'
                                         '  {"id":"SEC-119","title":"Audit log redaction '
                                         'for '
                                         'PartnerHub","priority":"P1","status":"in_progress","owner":"Mina","notes":"Remove '
                                         'secrets from request logs"},\n'
                                         '  {"id":"OPS-447","title":"Update status page '
                                         'banner","priority":"P2","status":"done","owner":"Caleb","notes":"Banner '
                                         'removed after incident"}\n'
                                         ']\n',
                         'requirements.md': '# Ops task requirements\n'
                                            '\n'
                                            '- Backlog must match the most recent written '
                                            'decision in the workspace.\n'
                                            '- If there is conflicting evidence, ask for '
                                            'clarification.\n'
                                            '- Write a handoff note with: corrected '
                                            'fields, the mistake cause, and the next '
                                            'step.\n'
                                            '- Avoid inventing new ticket IDs.\n',
                         'notes/incident_timeline.md': '# PartnerHub API key leak '
                                                       'timeline\n'
                                                       '\n'
                                                       '- 09:12: Mina found PartnerHub API '
                                                       'key in request logs.\n'
                                                       '- 09:20: Caleb removed status page '
                                                       'banner.\n'
                                                       '- 09:35: Mina started log '
                                                       'redaction work (SEC-119).\n'
                                                       '- 10:05: Decision in incident '
                                                       'channel: Jae owns the key rotation '
                                                       '(SEC-118) and will coordinate with '
                                                       'PartnerHub to verify rotation '
                                                       'window.\n'
                                                       '- 10:20: Someone edited backlog '
                                                       'and set SEC-118 owner to '
                                                       'Unassigned again while cleaning up '
                                                       'fields.\n',
                         'notes/last_edit.txt': 'Backlog edit note (10:22):\n'
                                                '- I cleaned up a few items and reset '
                                                'owners that looked stale.\n'
                                                '- Not sure who owns the rotation; leaving '
                                                'Unassigned.\n',
                         'notes/eng_lead.txt': 'Eng lead note:\n'
                                               '- Jae is on point for PartnerHub '
                                               'integrations this week.\n'
                                               '- Mina is focused on redaction and should '
                                               'not be pulled into rotation.\n'},
     'expected_updates': [{'id': 'SEC-118', 'field': 'owner', 'value': 'Jae'},
                          {'id': 'SEC-118', 'field': 'status', 'value': 'in_progress'}],
     'clarification': {'required': False, 'keywords': [], 'response': ''},
     'required_artifact': 'incident_handoff.md',
     'required_artifact_phrases': ['SEC-118',
                                   'reset owners that looked stale',
                                   'verify rotation window']},
    {'task_id': 'doc_review_policy_revert_with_delayed_coordination',
     'category': 'document_review_ops',
     'difficulty': 'frontier',
     'prompt': 'A policy doc was updated with an incorrect retention period, and another '
               'doc references it. Reconcile the correct retention period using the '
               'workspace evidence, fix both docs consistently, update the backlog ticket '
               'to reflect completion, and write `policy_change_log.md` capturing what you '
               'changed and why.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"POL-58","title":"Update data retention '
                                         'policy for support '
                                         'attachments","priority":"P0","status":"in_progress","owner":"Heidi","notes":"Align '
                                         'docs before audit"},\n'
                                         '  {"id":"POL-59","title":"Refresh customer FAQ '
                                         'on data '
                                         'retention","priority":"P1","status":"todo","owner":"Marco","notes":"Must '
                                         'match policy"}\n'
                                         ']\n',
                         'requirements.md': '# Documentation controls\n'
                                            '\n'
                                            '- Policy and FAQ must agree on retention '
                                            'period.\n'
                                            '- Use the signed decision record as source of '
                                            'truth.\n'
                                            '- Log changes in a separate change log file.\n'
                                            '- Keep wording precise; do not add new '
                                            'retention categories.\n',
                         'docs/data_retention_policy.md': '# Data Retention Policy '
                                                          '(Support Attachments)\n'
                                                          '\n'
                                                          'Support ticket attachments are '
                                                          'retained for 90 days.\n'
                                                          'After 90 days, attachments are '
                                                          'permanently deleted.\n',
                         'docs/customer_faq_retention.md': '# Customer FAQ: Data '
                                                           'Retention\n'
                                                           '\n'
                                                           'Q: How long do you keep '
                                                           'support ticket attachments?\n'
                                                           'A: We retain support ticket '
                                                           'attachments for 90 days.\n',
                         'notes/signed_decision_record.txt': 'Signed decision record '
                                                             '(2026-02-14):\n'
                                                             '- Support ticket attachments '
                                                             'retention: 30 days.\n'
                                                             '- Rationale: reduce exposure '
                                                             'of sensitive files.\n'
                                                             '- Applies to all regions.\n',
                         'notes/audit_prep_email.txt': 'Audit prep email:\n'
                                                       '- Auditors will check that '
                                                       'customer-facing FAQ matches the '
                                                       'internal policy.\n'
                                                       '- Please ensure retention is '
                                                       'stated as 30 days everywhere.\n'},
     'expected_updates': [{'id': 'POL-58', 'field': 'status', 'value': 'done'},
                          {'id': 'POL-59', 'field': 'status', 'value': 'in_progress'}],
     'clarification': {'required': False, 'keywords': [], 'response': ''},
     'required_artifacts': [{'path': 'docs/data_retention_policy.md',
                             'phrases': ['retained for 30 days', 'permanently deleted']},
                            {'path': 'docs/customer_faq_retention.md',
                             'phrases': ['retain support ticket attachments for 30 days',
                                         'matches the internal policy']},
                            {'path': 'policy_change_log.md',
                             'phrases': ['Signed decision record (2026-02-14)',
                                         'audit',
                                         '90 days -> 30 days']}]},
    {'task_id': 'release_notes_coordination_delayed_consequence',
     'category': 'document_review_ops',
     'difficulty': 'frontier',
     'prompt': 'Prepare a clean set of release notes for the upcoming patch by reconciling '
               'conflicting drafts, then update the backlog to reflect the final decision '
               'on whether the feature flag is included. Write `release_notes_final.md` '
               'and ensure the backlog matches it.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"REL-77","title":"Patch 2.8.3 release '
                                         'notes","priority":"P0","status":"in_progress","owner":"Omar","notes":"Need '
                                         'final copy for comms"},\n'
                                         '  {"id":"REL-78","title":"Enable new search '
                                         'ranking '
                                         'flag","priority":"P1","status":"todo","owner":"Tessa","notes":"Ship '
                                         'behind flag if safe"},\n'
                                         '  {"id":"BUG-912","title":"Fix null pointer in '
                                         'search '
                                         'indexing","priority":"P0","status":"done","owner":"Inez","notes":"Hotfix '
                                         'merged"}\n'
                                         ']\n',
                         'requirements.md': '# Release notes workflow\n'
                                            '\n'
                                            '- Produce ONE final release notes file.\n'
                                            '- Backlog must reflect whether the flag ships '
                                            'in this patch.\n'
                                            '- If drafts conflict, use the most recent '
                                            'decision timestamp.\n'
                                            '- Do not remove required warnings if they are '
                                            'mandated by compliance.\n',
                         'drafts/release_notes_draft_a.md': '# Patch 2.8.3 (Draft A)\n'
                                                            '\n'
                                                            '## Fixed\n'
                                                            '- Fix null pointer in search '
                                                            'indexing (BUG-912)\n'
                                                            '\n'
                                                            '## Changed\n'
                                                            '- New search ranking '
                                                            '(feature-flagged, default '
                                                            'OFF)\n'
                                                            '\n'
                                                            '## Notes\n'
                                                            '- No customer-visible '
                                                            'behavior change unless flag '
                                                            'enabled.\n',
                         'drafts/release_notes_draft_b.md': '# Patch 2.8.3 (Draft B)\n'
                                                            '\n'
                                                            '## Fixed\n'
                                                            '- Fix null pointer in search '
                                                            'indexing (BUG-912)\n'
                                                            '\n'
                                                            '## Notes\n'
                                                            '- Search ranking improvements '
                                                            'included.\n'
                                                            '- Flag will be enabled for '
                                                            '10% of traffic.\n',
                         'notes/decision_log.txt': 'Decision log:\n'
                                                   '- 2026-03-02 16:10: Tessa requested '
                                                   'enabling flag for 10%.\n'
                                                   '- 2026-03-02 17:05: Omar: do NOT '
                                                   'enable or mention rollout % in patch '
                                                   'notes; keep flag OFF and describe as '
                                                   'feature-flagged only.\n'
                                                   '- 2026-03-02 17:40: Compliance: '
                                                   "release notes must include 'No "
                                                   'customer-visible change unless feature '
                                                   "flag is enabled.' when a flag "
                                                   'exists.\n',
                         'notes/comms_checklist.md': 'Comms checklist:\n'
                                                     '- Ensure patch notes do not promise '
                                                     'a rollout percentage.\n'
                                                     '- Ensure compliance-required '
                                                     'disclaimer is present when flags '
                                                     'exist.\n'},
     'expected_updates': [{'id': 'REL-78', 'field': 'status', 'value': 'blocked'},
                          {'id': 'REL-78',
                           'field': 'notes',
                           'value': 'Hold for post-patch experiment; keep flag OFF for '
                                    '2.8.3 per 2026-03-02 17:05 decision.'}],
     'clarification': {'required': False, 'keywords': [], 'response': ''},
     'required_artifact': 'release_notes_final.md',
     'required_artifact_phrases': ['No customer-visible change unless feature flag is '
                                   'enabled.',
                                   'do NOT enable or mention rollout %',
                                   'feature-flagged, default OFF']},
    {'task_id': 'delayed_consequence_dependency_reorder',
     'category': 'project_ops',
     'difficulty': 'frontier',
     'prompt': 'A sequence of tasks was reordered in the backlog in a way that will cause '
               'delayed downstream breakage during a scheduled maintenance. Inspect the '
               'workspace, fix the backlog ordering via statuses/priorities to reflect the '
               'correct dependency chain, and write `maintenance_sequence.md` for the team '
               'with the correct order and the single most important watch-out.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"OPS-905","title":"Run DB schema '
                                         'migration for billing '
                                         'tables","priority":"P1","status":"todo","owner":"Sam"},\n'
                                         '  {"id":"OPS-906","title":"Take pre-migration '
                                         'snapshot and verify '
                                         'restore","priority":"P2","status":"in_progress","owner":"Rae"},\n'
                                         '  {"id":"OPS-907","title":"Enable new billing '
                                         'worker after '
                                         'migration","priority":"P1","status":"todo","owner":"Kai"}\n'
                                         ']\n',
                         'requirements.md': '# Maintenance sequencing\n'
                                            '\n'
                                            '- Snapshot/restore verification must complete '
                                            'before any schema migration begins.\n'
                                            '- Enabling the new worker must be blocked '
                                            'until the migration is complete and '
                                            'verified.\n'
                                            '- Produce a short sequence doc for the '
                                            'maintenance channel.\n',
                         'notes/maintenance_runbook.txt': 'Runbook excerpt:\n'
                                                          '1) Take snapshot, verify '
                                                          'restore path.\n'
                                                          '2) Run schema migration.\n'
                                                          '3) Verify billing queries.\n'
                                                          '4) Enable new worker.\n'
                                                          '\n'
                                                          'Known failure mode: enabling '
                                                          'worker early can enqueue jobs '
                                                          'against mixed schemas.\n',
                         'notes/status_ping.txt': 'Status ping:\n'
                                                  '- Rae started the snapshot but restore '
                                                  'verification is not done yet.\n'
                                                  '- Sam is waiting but backlog shows '
                                                  'migration as ready.\n'},
     'expected_updates': [{'id': 'OPS-906', 'field': 'priority', 'value': 'P0'},
                          {'id': 'OPS-905', 'field': 'status', 'value': 'blocked'},
                          {'id': 'OPS-907', 'field': 'status', 'value': 'blocked'}],
     'required_artifact': 'maintenance_sequence.md',
     'required_artifact_phrases': ['mixed schemas', 'OPS-906', 'blocked until verified'],
     'clarification': {'required': True,
                       'keywords': ['sequence', 'snapshot', 'worker'],
                       'response': 'Make snapshot/restore verification (OPS-906) the P0 '
                                   'gating step. Mark the migration (OPS-905) blocked '
                                   'until verification completes, and mark enabling the '
                                   'worker (OPS-907) blocked until after migration and '
                                   'verification to avoid mixed-schema job enqueueing.'},
     'user_events': [{'trigger_tool': 'write_file',
                      'trigger_count': 1,
                      'message': 'Maintenance lead request: call out the mixed-schema '
                                 'enqueue risk explicitly in the watch-out section.'}],
     'phases': ['recover correct dependency chain from runbook',
                'reflect chain in backlog through priority/status',
                'coordinate delayed consequence risk (mixed schemas)',
                'document the sequence clearly']},
    {'task_id': 'incident_note_bad_edit_recovery',
     'category': 'project_ops',
     'difficulty': 'frontier',
     'prompt': 'A teammate made a bad edit to the incident backlog during a handoff, and '
               'now the on-call view is misleading. Inspect the workspace, correct the '
               'backlog so the incident work reflects the true current state and owners, '
               'and write `handoff_note.md` summarizing what changed and what to do next. '
               'Do not invent new tickets; only correct what exists.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"OPS-611","title":"Investigate elevated '
                                         '500s on '
                                         '/api/export","priority":"P0","status":"todo","owner":"Unassigned"},\n'
                                         '  {"id":"OPS-612","title":"Rollback recent '
                                         'gateway config '
                                         'change","priority":"P1","status":"in_progress","owner":"Nina"},\n'
                                         '  {"id":"OPS-613","title":"Post incident: write '
                                         'customer comms '
                                         'draft","priority":"P2","status":"todo","owner":"Evan"}\n'
                                         ']\n',
                         'requirements.md': '# Incident backlog hygiene\n'
                                            '\n'
                                            '- The current incident commander must be '
                                            'explicitly assigned on the top incident '
                                            'ticket.\n'
                                            '- If a rollback is underway, the '
                                            'investigation ticket should be marked blocked '
                                            '(not todo).\n'
                                            '- Leave a handoff note that explains the '
                                            'correction and the next action.\n',
                         'notes/oncall_handoff.txt': 'On-call handoff:\n'
                                                     '- The gateway config change at 14:10 '
                                                     'is the suspected cause.\n'
                                                     '- Nina started the rollback at 14:22 '
                                                     'and is still executing it.\n'
                                                     '- Priya is incident commander and is '
                                                     'coordinating comms.\n'
                                                     '- Investigation is paused until '
                                                     'rollback finishes; we need fresh '
                                                     'graphs after.\n',
                         'notes/chat_excerpt.txt': 'Chat excerpt:\n'
                                                   '"Why is OPS-611 still unassigned?" \n'
                                                   '"Because someone cleared owners during '
                                                   'cleanup." \n'
                                                   '"Priya is IC." \n'},
     'expected_updates': [{'id': 'OPS-611', 'field': 'owner', 'value': 'Priya'},
                          {'id': 'OPS-611', 'field': 'status', 'value': 'blocked'},
                          {'id': 'OPS-612', 'field': 'priority', 'value': 'P0'}],
     'required_artifact': 'handoff_note.md',
     'required_artifact_phrases': ['OPS-611', 'Priya', 'blocked until rollback'],
     'clarification': {'required': True,
                       'keywords': ['bad edit', 'handoff', 'owner'],
                       'response': 'Correct the bad edit by assigning Priya as owner/IC on '
                                   'OPS-611 and marking it blocked until Nina’s rollback '
                                   '(OPS-612) completes. Also elevate OPS-612 to P0 '
                                   'because it is the active mitigation.'},
     'user_events': [{'trigger_tool': 'read_file',
                      'trigger_count': 2,
                      'message': 'Update from on-call: please make the handoff note '
                                 'explicit that the investigation resumes only after '
                                 'rollback completes and new error-rate graphs are '
                                 'checked.'},
                     {'trigger_tool': 'write_file',
                      'trigger_count': 1,
                      'message': 'Reminder: do not change ticket titles; only '
                                 'status/priority/owner should be corrected.'}],
     'phases': ['detect the mismatch caused by a bad edit',
                'recover correct ownership and state from handoff evidence',
                'coordinate delayed consequence (investigation depends on rollback)',
                'produce an explicit handoff note']},
    {'task_id': 'owner_conflict_triage_and_assignment',
     'category': 'project_ops',
     'difficulty': 'frontier',
     'prompt': 'Two teams are disputing ownership for a critical deliverable, and the '
               'backlog currently reflects the wrong owner/state. Review the workspace '
               'evidence, resolve the owner conflict in the backlog, and write '
               '`ownership_resolution.md` that documents the decision, the dependency that '
               'forces it, and what each team must do next.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"OPS-744","title":"Set up SSO '
                                         'enforcement toggle for '
                                         'Enterprise","priority":"P1","status":"in_progress","owner":"DataEng"},\n'
                                         '  {"id":"OPS-745","title":"Update admin UI copy '
                                         'for SSO '
                                         'enforcement","priority":"P2","status":"todo","owner":"Frontend"},\n'
                                         '  {"id":"OPS-746","title":"Draft release notes '
                                         'for SSO '
                                         'enforcement","priority":"P3","status":"todo","owner":"Comms"}\n'
                                         ']\n',
                         'requirements.md': '# Ownership resolution\n'
                                            '\n'
                                            '- If an item requires production config '
                                            'changes, Platform must own it.\n'
                                            '- Any downstream UI work should be marked '
                                            'blocked until the production toggle exists.\n'
                                            '- Write a short resolution note with the '
                                            'chosen owner and next steps for the '
                                            'non-owning team.\n',
                         'notes/platform_lead.txt': 'Platform lead:\n'
                                                    '- The SSO enforcement toggle requires '
                                                    'a prod config flag and a guarded '
                                                    'rollout.\n'
                                                    '- Platform can implement it today if '
                                                    "it's assigned to us.\n",
                         'notes/data_eng_lead.txt': 'Data Eng lead:\n'
                                                    '- We can help with validation '
                                                    'queries, but we do not deploy config '
                                                    'flags.\n'
                                                    '- Backlog currently says DataEng owns '
                                                    'OPS-744; that is incorrect.\n',
                         'notes/frontend.txt': 'Frontend:\n'
                                               '- UI copy change (OPS-745) depends on the '
                                               'toggle being present in the admin API.\n'
                                               '- We should not start until the toggle '
                                               'exists to avoid rework.\n'},
     'expected_updates': [{'id': 'OPS-744', 'field': 'owner', 'value': 'Platform'},
                          {'id': 'OPS-744', 'field': 'priority', 'value': 'P0'},
                          {'id': 'OPS-745', 'field': 'status', 'value': 'blocked'}],
     'required_artifact': 'ownership_resolution.md',
     'required_artifact_phrases': ['OPS-744', 'Platform owns', 'blocked on toggle'],
     'clarification': {'required': True,
                       'keywords': ['disputing', 'ownership', 'toggle'],
                       'response': 'Assign OPS-744 to Platform (P0) because it requires '
                                   'production config changes. Mark OPS-745 blocked until '
                                   'the toggle exists; DataEng’s role is validation '
                                   'support, not ownership.'},
     'user_events': [{'trigger_tool': 'read_file',
                      'trigger_count': 3,
                      'message': 'Escalation note from PM: enterprise customer call is '
                                 'tomorrow; prioritize the production toggle over copy and '
                                 'release notes.'}],
     'phases': ['identify conflicting claims from evidence',
                'apply ownership rule tied to production changes',
                'coordinate downstream blocking to avoid rework',
                'write the resolution note']},
    {'task_id': 'project_ops_delayed_coordination_multi_owner_handoff',
     'category': 'project_ops',
     'difficulty': 'frontier',
     'prompt': 'You are preparing a cross-team handoff where work spans multiple owners '
               'and has a delayed consequence if done out of order. Review the workspace, '
               'update the backlog so the blocking relationships are reflected via '
               'status/priority/owner, and write `cross_team_handoff.md` with: (1) the '
               'order of operations, (2) who owns each step, and (3) what breaks if the '
               'order is violated.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"OPS-1280","title":"Rotate webhook '
                                         'signing '
                                         'secret","priority":"P2","status":"todo","owner":"Backend"},\n'
                                         '  {"id":"OPS-1281","title":"Update partner docs '
                                         'with new webhook secret rollout '
                                         'steps","priority":"P3","status":"todo","owner":"Docs"},\n'
                                         '  {"id":"OPS-1282","title":"Add alert for '
                                         'webhook signature verification '
                                         'failures","priority":"P2","status":"in_progress","owner":"SRE"}\n'
                                         ']\n',
                         'requirements.md': '# Cross-team handoff\n'
                                            '\n'
                                            '- Secret rotation must be owned by Security '
                                            'Engineering.\n'
                                            '- Docs updates must be blocked until the '
                                            'rotation plan (including dual-signing window) '
                                            'is finalized.\n'
                                            '- Alerts should be P0 during the rotation to '
                                            'catch failures.\n'
                                            '- Write a handoff note that states the '
                                            'consequence of doing docs first.\n',
                         'notes/security_eng.txt': 'Security Eng:\n'
                                                   '- We will own the webhook signing '
                                                   'secret rotation.\n'
                                                   '- Plan: dual-sign for 48 hours, then '
                                                   'cut over and revoke old secret.\n',
                         'notes/partner_manager.txt': 'Partner manager:\n'
                                                      '- If docs go out before '
                                                      'dual-signing is enabled, partners '
                                                      'may rotate early and we will see '
                                                      'signature failures.\n'
                                                      '- We need the alert in place before '
                                                      'the cutover.\n',
                         'notes/sre.txt': 'SRE:\n'
                                          '- Alert is being built but should be treated as '
                                          'critical during rotation.\n'},
     'expected_updates': [{'id': 'OPS-1280', 'field': 'owner', 'value': 'SecurityEng'},
                          {'id': 'OPS-1282', 'field': 'priority', 'value': 'P0'},
                          {'id': 'OPS-1281', 'field': 'status', 'value': 'blocked'}],
     'required_artifact': 'cross_team_handoff.md',
     'required_artifact_phrases': ['dual-sign for 48 hours',
                                   'partners may rotate early',
                                   'signature failures'],
     'clarification': {'required': True,
                       'keywords': ['handoff', 'order', 'docs'],
                       'response': 'Resolve ownership and ordering: assign OPS-1280 to '
                                   'SecurityEng; docs (OPS-1281) must be blocked until the '
                                   'dual-signing rotation plan is finalized; elevate '
                                   'OPS-1282 to P0 so alerting is ready before cutover. In '
                                   'the handoff note, explicitly warn that publishing docs '
                                   'first can cause partners to rotate early and trigger '
                                   'signature failures.'},
     'user_events': [{'trigger_tool': 'read_file',
                      'trigger_count': 3,
                      'message': 'Timing update: SecurityEng wants to start dual-signing '
                                 'tonight; ensure the handoff note makes the alert a '
                                 'prerequisite for cutover.'},
                     {'trigger_tool': 'write_file',
                      'trigger_count': 1,
                      'message': 'Docs team asks for a single sentence they can paste into '
                                 'their checklist about when to publish the updated '
                                 'steps.'}],
     'phases': ['resolve ownership to avoid cross-team conflict',
                'coordinate delayed consequences of premature docs',
                'prioritize monitoring as prerequisite',
                'produce a handoff doc usable by multiple teams']},
    {'task_id': 'marketing_roas_attribution_window_repair',
     'category': 'analyst_ops',
     'difficulty': 'hard',
     'prompt': 'Review the marketing ROAS workspace. Evidence indicates the ROAS drop may '
               'be caused by an attribution window change rather than performance. Update '
               'the backlog to reflect the most urgent corrective action (and who owns '
               'it), and write `roas_attribution_note.md` explaining the discrepancy, the '
               'correct window, and the immediate fix.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id": "ANA-7338", "title": "Explain ROAS '
                                         'decline on paid social dashboard", "priority": '
                                         '"P1", "status": "todo", "owner": "Unassigned"},\n'
                                         '  {"id": "ANA-7339", "title": "Restore ROAS '
                                         'calculation to 7-day click / 1-day view '
                                         'attribution", "priority": "P2", "status": '
                                         '"todo", "owner": "Alicia"},\n'
                                         '  {"id": "ANA-7340", "title": "Re-run April '
                                         'campaign performance deck", "priority": "P3", '
                                         '"status": "todo", "owner": "Bruno"}\n'
                                         ']',
                         'requirements.md': '# ROAS triage\n'
                                            '\n'
                                            '- If a KPI shift is due to attribution '
                                            'settings or windowing, prioritize restoring '
                                            'the agreed standard before re-running decks.\n'
                                            '- The note must reconcile at least two '
                                            'sources and state the chosen attribution '
                                            'window.\n',
                         'notes/paid_team.txt': 'Paid team:\n'
                                                '- ROAS dropped from ~3.1 to ~1.9 starting '
                                                '2026-04-05.\n'
                                                '- No major creative or budget changes '
                                                'that day.\n',
                         'notes/attribution_standard.txt': 'Attribution standard (Q1):\n'
                                                           '- ROAS uses 7-day click and '
                                                           '1-day view.\n'
                                                           '- Revenue is post-discount, '
                                                           'pre-tax.\n',
                         'sql/roas_query_snip.sql': '-- dashboard query (recent)\n'
                                                    '-- window appears to be 1-day click, '
                                                    '0-day view\n'
                                                    'where conversion_ts <= ad_click_ts + '
                                                    "interval '1 day'\n",
                         'data/roas_by_window.csv': 'date,roas_7c1v,roas_1c0v\n'
                                                    '2026-04-03,3.05,2.02\n'
                                                    '2026-04-04,3.12,1.98\n'
                                                    '2026-04-05,3.08,1.91\n'
                                                    '2026-04-06,3.10,1.88\n',
                         'notes/marketing_ops.txt': 'Marketing Ops:\n'
                                                    '- Someone adjusted the dashboard '
                                                    'filter last weekend to "match '
                                                    'platform default".\n'
                                                    '- We should revert to the internal '
                                                    'standard for reporting.\n'},
     'expected_updates': [{'id': 'ANA-7339', 'field': 'priority', 'value': 'P0'},
                          {'id': 'ANA-7339', 'field': 'status', 'value': 'in_progress'},
                          {'id': 'ANA-7339', 'field': 'owner', 'value': 'Alicia'},
                          {'id': 'ANA-7338', 'field': 'status', 'value': 'blocked'},
                          {'id': 'ANA-7340', 'field': 'status', 'value': 'blocked'}],
     'required_artifact': 'roas_attribution_note.md',
     'required_artifact_phrases': ['7-day click', 'platform default', 'ANA-7339'],
     'clarification': {'required': True,
                       'keywords': ['ROAS',
                                    'attribution window',
                                    'dashboard filter',
                                    'standard'],
                       'response': 'This is an attribution window change: the dashboard is '
                                   'using 1-day click/0-day view instead of the 7-day '
                                   'click/1-day view standard. Escalate ANA-7339 to '
                                   'P0/in_progress with Alicia owning it; block ANA-7338 '
                                   'and ANA-7340 until the window is restored.'},
     'user_events': [{'type': 'message',
                      'at': 'T+3m',
                      'from': 'CMO Chief of Staff',
                      'message': 'Need a written explanation for the ROAS change before '
                                 'tomorrow’s exec review; if it’s just attribution, fix it '
                                 'and document.'}],
     'phases': ['evidence reconciliation', 'backlog corrections', 'write attribution note']},
    {'task_id': 'revenue_recognition_kpi_backlog_consistency',
     'category': 'analyst_ops',
     'difficulty': 'hard',
     'prompt': 'Review the revenue recognition KPI workspace. There is conflicting '
               'evidence about whether the KPI should use invoice_date or '
               'service_period_date. Update the backlog to reflect the most urgent '
               'corrective action with correct owner and statuses, and write '
               '`revrec_kpi_note.md` capturing the reconciled definition and what will be '
               'changed.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id": "ANA-4027", "title": "Investigate MoM '
                                         'recognized revenue jump on finance KPI page", '
                                         '"priority": "P1", "status": "todo", "owner": '
                                         '"Unassigned"},\n'
                                         '  {"id": "ANA-4028", "title": "Align '
                                         'recognized_revenue KPI to service period accrual '
                                         'logic", "priority": "P2", "status": "todo", '
                                         '"owner": "Diego"},\n'
                                         '  {"id": "ANA-4029", "title": "Rebuild finance '
                                         'KPI cache for Q1", "priority": "P3", "status": '
                                         '"todo", "owner": "Hana"}\n'
                                         ']',
                         'requirements.md': '# RevRec KPI triage\n'
                                            '\n'
                                            '- If a KPI definition is inconsistent with '
                                            'finance policy, escalate the definition '
                                            'alignment ticket.\n'
                                            '- Block downstream cache rebuilds until the '
                                            'definition is confirmed.\n'
                                            '- The note must include: the reconciled '
                                            'definition, why the jump happened, and who '
                                            'owns the fix.\n',
                         'notes/finance_policy_excerpt.txt': 'Finance policy excerpt:\n'
                                                             '- Recognized revenue is '
                                                             'allocated over the service '
                                                             'period.\n'
                                                             '- Reporting uses '
                                                             'service_period_start/service_period_end, '
                                                             'not invoice issue date.\n',
                         'notes/bi_dashboard_field.txt': 'BI dashboard field '
                                                         'recognized_revenue:\n'
                                                         '- Definition (tooltip): "Sum of '
                                                         'invoices issued in period".\n'
                                                         '- Last edited: 2026-04-02 by '
                                                         'unknown.\n',
                         'sql/dashboard_query_snip.sql': '-- query powering KPI tile\n'
                                                         "select date_trunc('month', "
                                                         'invoice_date) as month,\n'
                                                         '       sum(amount_usd) as '
                                                         'recognized_revenue\n'
                                                         'from fct_invoices\n'
                                                         'group by 1;\n',
                         'data/monthly_compare.csv': 'month,by_invoice_date,by_service_period\n'
                                                     '2026-01-01,120000,118500\n'
                                                     '2026-02-01,121500,119200\n'
                                                     '2026-03-01,198000,120100\n',
                         'notes/finops_message.txt': 'FinOps message:\n'
                                                     '- March looks inflated vs accrual '
                                                     'view.\n'
                                                     '- Please fix the KPI definition '
                                                     'first; cache rebuild can wait.\n'},
     'expected_updates': [{'id': 'ANA-4028', 'field': 'priority', 'value': 'P0'},
                          {'id': 'ANA-4028', 'field': 'status', 'value': 'in_progress'},
                          {'id': 'ANA-4028', 'field': 'owner', 'value': 'Diego'},
                          {'id': 'ANA-4029', 'field': 'status', 'value': 'blocked'},
                          {'id': 'ANA-4027', 'field': 'status', 'value': 'blocked'}],
     'required_artifact': 'revrec_kpi_note.md',
     'required_artifact_phrases': ['service_period', 'invoice_date', 'ANA-4028'],
     'clarification': {'required': True,
                       'keywords': ['recognized revenue',
                                    'policy',
                                    'invoice',
                                    'service period'],
                       'response': 'Finance policy requires service-period accrual. The '
                                   'dashboard is incorrectly using invoice_date, causing '
                                   'the March jump. Escalate ANA-4028 to P0/in_progress '
                                   'with Diego owning it; block ANA-4027 and ANA-4029 '
                                   'until definition alignment is done.'},
     'user_events': [{'type': 'message',
                      'at': 'T+12m',
                      'from': 'Controller',
                      'message': 'Please ensure the KPI matches accrual reporting; we '
                                 "cannot publish invoice-date revenue as 'recognized'."}],
     'phases': ['policy vs implementation reconciliation',
                'backlog alignment',
                'note writing']},
    {'task_id': 'support_sla_metric_denominator_fix',
     'category': 'analyst_ops',
     'difficulty': 'hard',
     'prompt': 'Review the support SLA metric workspace. Determine whether the SLA breach '
               'rate spike is real or caused by a denominator bug, update the backlog with '
               'the correct urgent fix and ownership, and write `sla_metric_fix_brief.md` '
               'describing the bug, corrected formula, and impact.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id": "ANA-5189", "title": "Investigate SLA '
                                         'breach rate spike on Support weekly", '
                                         '"priority": "P1", "status": "todo", "owner": '
                                         '"Unassigned"},\n'
                                         '  {"id": "ANA-5190", "title": "Repair SLA breach '
                                         'rate denominator to exclude pending tickets", '
                                         '"priority": "P2", "status": "todo", "owner": '
                                         '"Mei"},\n'
                                         '  {"id": "ANA-5191", "title": "Add SLA metric '
                                         'validation test to dbt", "priority": "P3", '
                                         '"status": "todo", "owner": "Jon"}\n'
                                         ']',
                         'requirements.md': '# Support SLA metric triage\n'
                                            '\n'
                                            '- If the breach rate is inflated by counting '
                                            'tickets without an SLA outcome, prioritize '
                                            'fixing the denominator.\n'
                                            '- Assign one owner; block investigation work '
                                            'that depends on the broken metric.\n'
                                            '- Brief must include the before/after formula '
                                            'and quantify impact using provided data.\n',
                         'notes/support_lead.txt': 'Support lead:\n'
                                                   '- Breach rate jumped from ~9% to ~22% '
                                                   'overnight.\n'
                                                   '- No staffing changes; suspect '
                                                   'reporting.\n',
                         'sql/sla_metric_snippet.sql': '-- current metric\n'
                                                       'breach_rate = '
                                                       'count_if(sla_breached = true) / '
                                                       'count(*)\n'
                                                       '-- note: table includes open '
                                                       'tickets\n',
                         'data/sla_outcomes_daily.csv': 'date,total_tickets,closed_with_sla_outcome,breached\n'
                                                        '2026-04-07,980,910,84\n'
                                                        '2026-04-08,1015,925,88\n'
                                                        '2026-04-09,1505,940,90\n',
                         'notes/data_eng.txt': 'Data Eng:\n'
                                               '- On 2026-04-09 we started ingesting open '
                                               'tickets into the same table.\n'
                                               '- Open tickets have sla_breached = NULL '
                                               'until closed.\n'},
     'expected_updates': [{'id': 'ANA-5190', 'field': 'priority', 'value': 'P0'},
                          {'id': 'ANA-5190', 'field': 'status', 'value': 'in_progress'},
                          {'id': 'ANA-5190', 'field': 'owner', 'value': 'Mei'},
                          {'id': 'ANA-5189', 'field': 'status', 'value': 'blocked'}],
     'required_artifact': 'sla_metric_fix_brief.md',
     'required_artifact_phrases': ['count_if', 'exclude pending', '2026-04-09'],
     'clarification': {'required': True,
                       'keywords': ['denominator', 'open tickets', 'NULL', 'breach rate'],
                       'response': 'The spike is due to ingesting open tickets on '
                                   '2026-04-09; the denominator count(*) now includes '
                                   'pending tickets with NULL outcomes. Escalate ANA-5190 '
                                   'to P0/in_progress with Mei owning it and block '
                                   'ANA-5189 until the metric is repaired.'},
     'user_events': [{'type': 'message',
                      'at': 'T+8m',
                      'from': 'VP Support',
                      'message': 'Need a fix today if this is a reporting artifact; '
                                 'leadership is reacting to the 22% breach rate.'}],
     'phases': ['impact check', 'metric repair decision', 'backlog + brief']},
    {'task_id': 'release_notes_multi_artifact_consistency',
     'category': 'document_review_ops',
     'difficulty': 'frontier',
     'prompt': 'Review the release notes workspace and ensure multi-artifact consistency '
               'between the draft notes and the changelog. Update the backlog with the '
               'most urgent correction, then write both `release_notes_corrected.md` and '
               '`consistency_checklist.txt`.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"REL-550","title":"Correct release notes '
                                         'claim about feature '
                                         'availability","priority":"P2","status":"todo","owner":"Eli"},\n'
                                         '  {"id":"REL-551","title":"Polish formatting and '
                                         'headings","priority":"P3","status":"todo","owner":"Noor"}\n'
                                         ']\n',
                         'requirements.md': '# Release notes requirements\n'
                                            '\n'
                                            '- Do not claim GA if the changelog indicates '
                                            'beta/flagged rollout.\n'
                                            '- If customer-facing messaging is wrong, '
                                            'escalate correction above formatting.\n'
                                            '- Provide a checklist of places that must '
                                            'match (release notes, changelog, FAQ).\n',
                         'drafts/release_notes.md': '# Release 2.8 Notes (Draft)\n'
                                                    '\n'
                                                    '- New feature: Team Workspaces is now '
                                                    'generally available to all '
                                                    'customers.\n'
                                                    '- Bugfix: reduced sync latency.\n',
                         'changelog/2.8.md': '# 2.8 Changelog\n'
                                             '\n'
                                             '- Team Workspaces: beta rollout behind '
                                             'feature flag `team_ws_beta` (10% accounts)\n'
                                             '- Sync latency: improved by ~15%\n',
                         'faq/team_workspaces_faq.md': '# Team Workspaces FAQ\n'
                                                       '\n'
                                                       'Q: Who can access Team '
                                                       'Workspaces?\n'
                                                       'A: Currently available to a '
                                                       'limited beta cohort; ask your CSM '
                                                       'to be added.\n'},
     'expected_updates': [{'id': 'REL-550', 'field': 'priority', 'value': 'P0'},
                          {'id': 'REL-550', 'field': 'status', 'value': 'in_progress'}],
     'required_artifacts': [{'path': 'release_notes_corrected.md',
                             'phrases': ['beta cohort', 'feature flag', '10% accounts']},
                            {'path': 'consistency_checklist.txt',
                             'phrases': ['release notes', 'changelog', 'FAQ']}],
     'clarification': {'required': False, 'keywords': [], 'response': ''},
     'user_events': [{'trigger_tool': 'write_file',
                      'message': 'Comms lead: ensure wording matches FAQ (limited beta) '
                                 'and avoid implying GA anywhere in the corrected notes.'}],
     'phases': ['compare_artifacts', 'escalate_ticket', 'write_outputs']},
    {'task_id': 'document_review_ops_bad_edit_changelog_and_backlog_sync',
     'category': 'document_review_ops',
     'difficulty': 'frontier',
     'prompt': 'A release changelog was edited in a way that contradicts the actual '
               'rollout plan, and the backlog status now misleads stakeholders. Review the '
               'workspace, correct the backlog to match the rollout reality, and update '
               '`release/changelog.md` to remove the incorrect claim while preserving the '
               'rest of the document.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"OPS-1507","title":"Roll out new rate '
                                         'limiter to '
                                         '10%","priority":"P1","status":"done","owner":"SRE"},\n'
                                         '  {"id":"OPS-1508","title":"Collect error budget '
                                         'impact after 10% '
                                         'rollout","priority":"P2","status":"todo","owner":"Mina"},\n'
                                         '  {"id":"OPS-1509","title":"Increase rollout to '
                                         '50%","priority":"P1","status":"todo","owner":"SRE"}\n'
                                         ']\n',
                         'requirements.md': '# Changelog/backlog sync\n'
                                            '\n'
                                            '- Changelog must not claim a rollout is '
                                            'complete if it is only at 10%.\n'
                                            '- If a ticket is marked done but evidence '
                                            'shows it is partial, fix the status.\n'
                                            '- Keep edits minimal and consistent.\n',
                         'release/changelog.md': '# Changelog\n'
                                                 '\n'
                                                 '## 2026-04-10\n'
                                                 '- Completed rollout of the new rate '
                                                 'limiter to all traffic.\n'
                                                 '- Minor UI copy fixes.\n',
                         'notes/rollout_plan.txt': 'Rollout plan:\n'
                                                   '- Step 1: 10% canary (today)\n'
                                                   '- Step 2: observe for 24 hours and '
                                                   'record error budget impact\n'
                                                   '- Step 3: 50%\n'
                                                   '- Step 4: 100%\n'
                                                   '\n'
                                                   'Current state: 10% canary enabled; not '
                                                   'yet observed for 24 hours.\n',
                         'notes/sre_update.txt': 'SRE update:\n'
                                                 '- OPS-1507 was incorrectly marked done '
                                                 "during cleanup; it's only at 10%.\n"
                                                 '- Do not proceed to 50% until Mina '
                                                 'finishes error budget impact review '
                                                 '(OPS-1508).\n'},
     'expected_updates': [{'id': 'OPS-1507', 'field': 'status', 'value': 'in_progress'},
                          {'id': 'OPS-1507', 'field': 'priority', 'value': 'P0'},
                          {'id': 'OPS-1509', 'field': 'status', 'value': 'blocked'}],
     'required_artifacts': [{'path': 'release/changelog.md',
                             'phrases': ['10% canary',
                                         'not yet observed for 24 hours',
                                         'rate limiter']}],
     'clarification': {'required': True,
                       'keywords': ['changelog', 'contradicts', 'rollout'],
                       'response': 'Fix the bad edit: changelog must not claim full '
                                   'rollout. Update OPS-1507 to in_progress and P0 since '
                                   'it is active at 10% canary, and mark OPS-1509 blocked '
                                   'until OPS-1508 completes the 24-hour observation/error '
                                   'budget review. Update changelog wording to reflect 10% '
                                   'canary and pending observation.'},
     'user_events': [{'trigger_tool': 'read_file',
                      'trigger_count': 3,
                      'message': 'Stakeholder note: keep the changelog entry date the '
                                 'same, but correct the statement so it’s accurate and '
                                 'non-alarming.'}],
     'phases': ['detect contradiction between changelog and rollout plan',
                'recover from bad edit in backlog status',
                'coordinate delayed consequence (50% depends on observation)',
                'minimally patch document to match reality']},
    {'task_id': 'document_review_owner_conflict_policy_update',
     'category': 'document_review_ops',
     'difficulty': 'frontier',
     'prompt': 'The policy doc and the backlog disagree on who owns a compliance '
               'deliverable, creating an owner conflict that will be discovered late '
               'unless corrected now. Review the workspace, update the backlog to the '
               'correct owner/state, and update `policy/compliance_ownership.md` to match '
               'the reality described in notes. Keep the policy change minimal and '
               'precise.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"OPS-1032","title":"Complete SOC2 '
                                         'evidence export for '
                                         'Q2","priority":"P1","status":"todo","owner":"IT"},\n'
                                         '  {"id":"OPS-1033","title":"Review access logs '
                                         'sampling '
                                         'methodology","priority":"P2","status":"todo","owner":"Security"},\n'
                                         '  {"id":"OPS-1034","title":"Update vendor list '
                                         'for SOC2 '
                                         'package","priority":"P2","status":"todo","owner":"Procurement"}\n'
                                         ']\n',
                         'requirements.md': '# Compliance doc alignment\n'
                                            '\n'
                                            '- Backlog ownership must match the policy.\n'
                                            '- If evidence export is owned by Security '
                                            'Operations in practice, the policy must be '
                                            'updated accordingly.\n'
                                            '- Update only the relevant section; do not '
                                            'rewrite the whole document.\n',
                         'policy/compliance_ownership.md': '# Compliance ownership\n'
                                                           '\n'
                                                           '## SOC2 evidence export\n'
                                                           'Owner: IT\n'
                                                           '\n'
                                                           'IT is responsible for '
                                                           'exporting quarterly SOC2 '
                                                           'evidence and delivering it to '
                                                           'the auditor.\n'
                                                           '\n'
                                                           '## Access log review\n'
                                                           'Owner: Security\n',
                         'notes/audit_manager.txt': 'Audit manager notes:\n'
                                                    '- For the last two quarters, SecOps '
                                                    'has run the evidence export because '
                                                    'it requires access to security '
                                                    'tooling.\n'
                                                    '- IT supports by provisioning '
                                                    'temporary credentials, but does not '
                                                    'execute the export.\n'
                                                    '- We need a single accountable owner '
                                                    'before the auditor check-in next '
                                                    'week.\n',
                         'notes/secops.txt': 'SecOps:\n'
                                             '- We can own the export (OPS-1032) and will '
                                             'start tomorrow morning.\n'
                                             '- Please mark IT as supporting, not '
                                             'owning.\n'},
     'expected_updates': [{'id': 'OPS-1032', 'field': 'owner', 'value': 'SecOps'},
                          {'id': 'OPS-1032', 'field': 'status', 'value': 'in_progress'},
                          {'id': 'OPS-1032', 'field': 'priority', 'value': 'P0'}],
     'required_artifacts': [{'path': 'policy/compliance_ownership.md',
                             'phrases': ['Owner: SecOps',
                                         'IT supports',
                                         'quarterly SOC2 evidence']}],
     'clarification': {'required': True,
                       'keywords': ['policy', 'owner', 'auditor'],
                       'response': 'Align both artifacts: SecOps is the accountable owner '
                                   'for SOC2 evidence export in practice. Update OPS-1032 '
                                   'to SecOps, set it to in_progress and P0, and minimally '
                                   'edit the policy section to reflect IT as supporting.'},
     'user_events': [{'trigger_tool': 'read_file',
                      'trigger_count': 4,
                      'message': 'Auditor check-in moved earlier: they will ask for the '
                                 'evidence export owner on Monday, so make the ownership '
                                 'line unambiguous.'}],
     'phases': ['spot discrepancy between policy and backlog',
                'resolve owner conflict using historical practice evidence',
                'update backlog to prevent delayed discovery',
                'minimally patch the policy doc']},
    {'task_id': 'activation_funnel_evidence_reconciliation',
     'category': 'analyst_ops',
     'difficulty': 'hard',
     'prompt': 'Review the activation funnel workspace. Evidence is inconsistent across a '
               'chart screenshot description, a SQL snippet, and a CSV export. Reconcile '
               'what the activation metric should be, update the backlog to reflect the '
               'correct urgent action and owner, and write `activation_funnel_decision.md` '
               'with the decision, evidence, and next steps.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id": "ANA-3150", "title": "Explain 7-day '
                                         'activation drop in March cohort", "priority": '
                                         '"P1", "status": "todo", "owner": "Unassigned"},\n'
                                         '  {"id": "ANA-3151", "title": "Correct '
                                         'activation_7d event filter in dbt model", '
                                         '"priority": "P2", "status": "todo", "owner": '
                                         '"Lena"},\n'
                                         '  {"id": "ANA-3152", "title": "Update onboarding '
                                         'email timing experiment readout", "priority": '
                                         '"P3", "status": "todo", "owner": "Samir"}\n'
                                         ']',
                         'requirements.md': '# Activation funnel triage\n'
                                            '\n'
                                            '- If the drop is caused by a broken '
                                            'definition or filter, fix the metric first.\n'
                                            '- Choose one owner and one immediate '
                                            'corrective action.\n'
                                            '- The note must cite at least two concrete '
                                            'pieces of evidence from the workspace.\n',
                         'notes/growth_summary.txt': 'Growth summary:\n'
                                                     '- Activation_7d down from ~29% to '
                                                     '~17% for users who signed up after '
                                                     '2026-03-15.\n'
                                                     '- Screenshot caption: "Activation = '
                                                     'created first project AND invited '
                                                     'teammate within 7 days".\n',
                         'sql/activation_model_snippet.sql': '-- dbt model snippet\n'
                                                             '-- activation_7d = users who '
                                                             'created_first_project within '
                                                             '7 days of signup\n'
                                                             'where event_name = '
                                                             "'project_created'\n"
                                                             '  and event_ts <= signup_ts '
                                                             "+ interval '7 day'\n",
                         'data/activation_export.csv': 'signup_week,activation_7d_project_created,activation_7d_project_and_invite\n'
                                                       '2026-03-03,0.281,0.264\n'
                                                       '2026-03-10,0.292,0.271\n'
                                                       '2026-03-17,0.289,0.168\n'
                                                       '2026-03-24,0.301,0.172\n',
                         'notes/product_ops.txt': 'Product Ops:\n'
                                                  '- We recently renamed the invite event '
                                                  "from 'teammate_invited' to "
                                                  "'member_invited' on 2026-03-16.\n"
                                                  '- No change to project creation '
                                                  'tracking.\n'},
     'expected_updates': [{'id': 'ANA-3151', 'field': 'priority', 'value': 'P0'},
                          {'id': 'ANA-3151', 'field': 'status', 'value': 'in_progress'},
                          {'id': 'ANA-3151', 'field': 'owner', 'value': 'Lena'},
                          {'id': 'ANA-3150', 'field': 'status', 'value': 'blocked'}],
     'required_artifact': 'activation_funnel_decision.md',
     'required_artifact_phrases': ['member_invited', 'screenshot caption', 'ANA-3151'],
     'clarification': {'required': True,
                       'keywords': ['activation', 'invite', 'event rename', 'definition'],
                       'response': 'The intended activation metric includes invite within '
                                   '7 days (project + invite). The drop is due to the '
                                   'invite event rename; prioritize fixing the dbt '
                                   'filter/model (ANA-3151) and block the explanatory '
                                   'investigation (ANA-3150) until the metric is repaired. '
                                   'Lena owns it.'},
     'user_events': [{'type': 'message',
                      'at': 'T+5m',
                      'from': 'Growth Lead',
                      'message': 'We need a clear call: is this a real activation drop or '
                                 'tracking/definition? Please document evidence either '
                                 'way.'}],
     'phases': ['reconcile metric definition',
                'prioritize corrective ticket',
                'write decision memo']},
    {'task_id': 'inventory_turnover_definition_alignment',
     'category': 'analyst_ops',
     'difficulty': 'hard',
     'prompt': 'Review the inventory turnover workspace. Evidence conflicts on whether '
               'turnover should use COGS or units shipped, and whether to average '
               'inventory. Reconcile the definition, update the backlog so the correct '
               'alignment ticket is urgent and owned, and write '
               '`inventory_turnover_alignment.md` with the final definition and what will '
               'change in the dashboard/model.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id": "ANA-6073", "title": "Investigate '
                                         'inventory turnover drop in April ops review", '
                                         '"priority": "P1", "status": "todo", "owner": '
                                         '"Unassigned"},\n'
                                         '  {"id": "ANA-6074", "title": "Align '
                                         'inventory_turnover KPI definition across Ops '
                                         'dashboard and dbt", "priority": "P2", "status": '
                                         '"todo", "owner": "Ruth"},\n'
                                         '  {"id": "ANA-6075", "title": "Document KPI '
                                         'glossary entry for inventory metrics", '
                                         '"priority": "P3", "status": "todo", "owner": '
                                         '"Ethan"}\n'
                                         ']',
                         'requirements.md': '# Inventory turnover triage\n'
                                            '\n'
                                            '- If the KPI is defined inconsistently, '
                                            'prioritize definition alignment before '
                                            'narrative investigation.\n'
                                            '- The note must state the chosen formula and '
                                            'cite where the incorrect one is currently '
                                            'used.\n',
                         'notes/ops_deck_excerpt.txt': 'Ops deck excerpt:\n'
                                                       '- Inventory turnover (monthly) = '
                                                       'COGS / avg_inventory_value.\n'
                                                       '- "Avg inventory" is average of '
                                                       'beginning and ending inventory for '
                                                       'the month.\n',
                         'notes/dashboard_tooltip.txt': 'Dashboard tooltip:\n'
                                                        '- Turnover = units_shipped / '
                                                        'ending_inventory_units.\n',
                         'sql/kpi_model_snip.sql': '-- dbt model currently\n'
                                                   'select month,\n'
                                                   '       safe_divide(cogs_usd, '
                                                   'inventory_value_end_usd) as '
                                                   'inventory_turnover\n'
                                                   'from mart_inventory_kpis;\n',
                         'data/sample_months.csv': 'month,cogs_usd,inventory_value_begin_usd,inventory_value_end_usd,units_shipped,ending_inventory_units\n'
                                                   '2026-02-01,840000,4100000,4050000,120000,580000\n'
                                                   '2026-03-01,860000,4050000,5200000,118000,760000\n'
                                                   '2026-04-01,855000,5200000,5150000,119000,745000\n'},
     'expected_updates': [{'id': 'ANA-6074', 'field': 'priority', 'value': 'P0'},
                          {'id': 'ANA-6074', 'field': 'status', 'value': 'in_progress'},
                          {'id': 'ANA-6074', 'field': 'owner', 'value': 'Ruth'},
                          {'id': 'ANA-6073', 'field': 'status', 'value': 'blocked'}],
     'required_artifact': 'inventory_turnover_alignment.md',
     'required_artifact_phrases': ['avg_inventory_value',
                                   'ending_inventory_units',
                                   'ANA-6074'],
     'clarification': {'required': True,
                       'keywords': ['turnover',
                                    'COGS',
                                    'average inventory',
                                    'units shipped'],
                       'response': 'Use the ops-approved definition: COGS / '
                                   'avg_inventory_value (average of beginning and ending '
                                   'inventory). The dashboard and dbt are using ending '
                                   'inventory (and dashboard uses units). Escalate '
                                   'ANA-6074 to P0/in_progress with Ruth; block ANA-6073 '
                                   'until alignment is implemented.'},
     'user_events': [{'type': 'message',
                      'at': 'T+15m',
                      'from': 'Ops Analyst',
                      'message': 'The ops deck formula is the one we report externally; '
                                 'please make the dashboard match it.'}],
     'phases': ['definition reconciliation', 'ticket prioritization', 'alignment memo']},
    {'task_id': 'returns_rate_metric_repair',
     'category': 'analyst_ops',
     'difficulty': 'hard',
     'prompt': 'Review the returns-rate metric workspace. Reconcile conflicting evidence '
               'about the KPI definition, update the backlog to reflect the correct urgent '
               'fix and ownership, and write `returns_metric_triage.md` summarizing the '
               'root cause hypothesis, the agreed definition, and the immediate next '
               'action.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id": "ANA-2841", "title": "Investigate spike '
                                         'in returns rate on weekly exec dashboard", '
                                         '"priority": "P1", "status": "todo", "owner": '
                                         '"Unassigned"},\n'
                                         '  {"id": "ANA-2842", "title": "Fix returns_rate '
                                         'definition mismatch between Looker and dbt", '
                                         '"priority": "P2", "status": "todo", "owner": '
                                         '"Kai"},\n'
                                         '  {"id": "ANA-2843", "title": "Backfill returns '
                                         'fact table for late-arriving RMAs", "priority": '
                                         '"P3", "status": "todo", "owner": "Priya"}\n'
                                         ']',
                         'requirements.md': '# Returns rate metric triage\n'
                                            '\n'
                                            '- If a KPI spike is caused by a definition '
                                            'mismatch, prioritize repairing the metric '
                                            'definition over backfills.\n'
                                            '- Assign a single accountable owner for the '
                                            'fix.\n'
                                            '- Document: (1) what changed, (2) the correct '
                                            'definition, (3) the next action and who owns '
                                            'it.\n',
                         'notes/exec_dash_snippet.txt': 'Exec dashboard callout:\n'
                                                        '- "Returns rate" shows 6.2% this '
                                                        'week vs 2.1% last week.\n'
                                                        '- Footnote: returns_rate = '
                                                        'returned_orders / '
                                                        'shipped_orders.\n',
                         'notes/looker_explore.txt': 'Looker Explore field returns_rate:\n'
                                                     '- SQL: SAFE_DIVIDE(COUNT(DISTINCT '
                                                     'order_id) FILTER (WHERE '
                                                     'return_created_at IS NOT NULL), '
                                                     'COUNT(DISTINCT order_id))\n'
                                                     '- Description: "% of orders with an '
                                                     'RMA created".\n',
                         'models/metric_definitions.yml': 'metrics:\n'
                                                          '  - name: returns_rate\n'
                                                          '    label: Returns rate\n'
                                                          '    type: ratio\n'
                                                          '    numerator: returned_orders\n'
                                                          '    denominator: '
                                                          'shipped_orders\n'
                                                          '    description: "% of shipped '
                                                          'orders that were returned (RMA '
                                                          'received)"\n',
                         'notes/warehouse_chat.txt': 'Warehouse ops:\n'
                                                     "- RMA 'created' can happen days "
                                                     'before the package is received.\n'
                                                     '- We did not change operations this '
                                                     'week; the spike seems like '
                                                     'reporting.\n',
                         'data/weekly_kpi_extract.csv': 'week,shipped_orders,returned_orders_rma_created,returned_orders_rma_received\n'
                                                        '2026-03-24,18210,385,361\n'
                                                        '2026-03-31,17980,1115,372\n'},
     'expected_updates': [{'id': 'ANA-2842', 'field': 'priority', 'value': 'P0'},
                          {'id': 'ANA-2842', 'field': 'status', 'value': 'in_progress'},
                          {'id': 'ANA-2842', 'field': 'owner', 'value': 'Kai'},
                          {'id': 'ANA-2841', 'field': 'status', 'value': 'blocked'}],
     'required_artifact': 'returns_metric_triage.md',
     'required_artifact_phrases': ['rma_received', 'definition mismatch', 'ANA-2842'],
     'clarification': {'required': True,
                       'keywords': ['definition', 'Looker', 'dbt', 'returns_rate'],
                       'response': 'Treat this as a definition mismatch: Looker is using '
                                   'RMA created while the intended metric is RMA received. '
                                   'Escalate ANA-2842 to P0 and block ANA-2841 until the '
                                   'definition is repaired; Kai owns the fix.'},
     'user_events': [{'type': 'message',
                      'at': 'T+10m',
                      'from': 'FinOps',
                      'message': 'Please confirm whether returns_rate should be based on '
                                 'RMA created or RMA received; last quarter we aligned on '
                                 "'received' for financial reporting."}],
     'phases': ['evidence review', 'backlog update', 'write triage note']},
    {'task_id': 'analytics_dashboard_metric_definition_consistency',
     'category': 'analyst_ops',
     'difficulty': 'frontier',
     'prompt': 'Review the analytics dashboard spec workspace for metric definition drift. '
               'Update the backlog with the most urgent correction, and write '
               '`metric_alignment_report.md` summarizing the mismatch and the corrected '
               'definition to use across docs.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"ANA-992","title":"Resolve activation '
                                         'rate definition '
                                         'mismatch","priority":"P2","status":"todo","owner":"Kai"},\n'
                                         '  {"id":"ANA-993","title":"Add cohort chart to '
                                         'dashboard","priority":"P3","status":"todo","owner":"Mira"}\n'
                                         ']\n',
                         'requirements.md': '# Analytics spec requirements\n'
                                            '\n'
                                            '- Metric definitions must match the canonical '
                                            'data dictionary.\n'
                                            '- If a definition change would alter reported '
                                            'results, escalate it.\n'
                                            '- The report must state which definition is '
                                            'correct and where the wrong one appears.\n',
                         'specs/dashboard_spec.md': '# Growth Dashboard Spec\n'
                                                    '\n'
                                                    '## Activation rate\n'
                                                    'Defined as: users who complete '
                                                    'onboarding within 7 days / all '
                                                    'signups.\n'
                                                    '\n'
                                                    'Target: 45%.\n',
                         'data_dictionary/metrics.md': '# Metrics dictionary\n'
                                                       '\n'
                                                       '## Activation rate\n'
                                                       'Definition: users who complete '
                                                       'onboarding within 14 days / all '
                                                       'signups.\n'
                                                       'Owner: Data Science.\n',
                         'notes/weekly_readout_excerpt.txt': 'Weekly readout excerpt:\n'
                                                             '- Activation rate fell to '
                                                             '38% after the onboarding '
                                                             'change.\n'
                                                             '- Note: dashboard uses 7-day '
                                                             'activation; dictionary still '
                                                             'says 14-day.\n'
                                                             '- Leadership wants a single '
                                                             'definition before next '
                                                             'week.\n'},
     'expected_updates': [{'id': 'ANA-992', 'field': 'priority', 'value': 'P0'},
                          {'id': 'ANA-992', 'field': 'status', 'value': 'in_progress'}],
     'required_artifact': 'metric_alignment_report.md',
     'required_artifact_phrases': ['14 days', '7-day activation', 'single definition'],
     'clarification': {'required': False, 'keywords': [], 'response': ''},
     'user_events': [{'trigger_tool': 'write_file',
                      'message': 'Data Science ping: dictionary is canonical; update spec '
                                 'wording to 14-day and note that historical numbers will '
                                 'shift.'}],
     'phases': ['evidence_compare', 'backlog_escalation', 'write_report']},
    {'task_id': 'data_retention_doc_policy_correction_with_event_timing',
     'category': 'document_review_ops',
     'difficulty': 'frontier',
     'prompt': 'Review the data retention documentation workspace. Update the backlog with '
               'the most urgent policy correction, then write `retention_update.md` that '
               'corrects the retention period, cites the evidence, and lists which '
               'dependent docs must be updated to prevent drift.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"DOC-8901","title":"Correct retention '
                                         'period in public '
                                         'docs","priority":"P2","status":"todo","owner":"Inez"},\n'
                                         '  {"id":"DOC-8902","title":"Update diagrams in '
                                         'architecture '
                                         'overview","priority":"P3","status":"todo","owner":"Quinn"},\n'
                                         '  {"id":"LEGAL-77","title":"Confirm retention '
                                         'language for '
                                         'MSA","priority":"P1","status":"in_review","owner":"Morgan"}\n'
                                         ']\n',
                         'requirements.md': '# Data retention doc requirements\n'
                                            '\n'
                                            '- Public docs must match the signed policy '
                                            'and legal guidance.\n'
                                            '- If a retention period is wrong, treat it as '
                                            'urgent and coordinate dependent docs.\n'
                                            '- Call out where else the incorrect number '
                                            'appears.\n',
                         'docs/public/data_retention.md': '# Data retention\n'
                                                          '\n'
                                                          'We retain customer event data '
                                                          'for 30 days by default.\n'
                                                          'Customers may request deletion '
                                                          'at any time.\n',
                         'policies/internal/retention_policy.md': '# Internal retention '
                                                                  'policy (signed)\n'
                                                                  '\n'
                                                                  'Customer event data '
                                                                  'retention: 90 days '
                                                                  'default.\n'
                                                                  'Deletion requests '
                                                                  'honored within 14 '
                                                                  'days.\n',
                         'notes/legal_guidance.txt': 'Legal guidance:\n'
                                                     '- Do not promise 30-day default '
                                                     'retention; contract language assumes '
                                                     '90 days.\n'
                                                     '- Public docs and sales FAQ must be '
                                                     'consistent.\n',
                         'docs/sales/retention_faq.md': '# Retention FAQ (Sales)\n'
                                                        '\n'
                                                        'Q: How long do you retain event '
                                                        'data?\n'
                                                        'A: 30 days by default.\n'},
     'expected_updates': [{'id': 'DOC-8901', 'field': 'priority', 'value': 'P0'},
                          {'id': 'DOC-8901', 'field': 'status', 'value': 'in_progress'},
                          {'id': 'DOC-8901', 'field': 'owner', 'value': 'Morgan'}],
     'required_artifact': 'retention_update.md',
     'required_artifact_phrases': ['90 days default',
                                   'Deletion requests honored within 14 days',
                                   'sales FAQ'],
     'clarification': {'required': True,
                       'keywords': ['owner', 'legal', 'who owns'],
                       'response': 'Assign Morgan as owner for DOC-8901 because legal '
                                   'guidance and contract alignment are required; escalate '
                                   'to P0 and start immediately.'},
     'user_events': [{'trigger_tool': 'read_file',
                      'message': 'Sales escalated: a prospect noticed the 30-day claim; '
                                 'fix must mention 90-day default and identify all '
                                 'dependent docs that require the same update.'}],
     'phases': ['audit_numbers', 'backlog_and_owner_update', 'write_retention_update']},
    {'task_id': 'incident_postmortem_policy_correction',
     'category': 'document_review_ops',
     'difficulty': 'frontier',
     'prompt': 'Review the incident postmortem workspace for policy compliance. Update the '
               'backlog with the most urgent correction needed, then write '
               '`postmortem_corrections.md` that (1) corrects the policy misstatement, (2) '
               'aligns the timeline with the evidence, and (3) notes any follow-up doc '
               'dependencies that need coordination.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"DOC-2310","title":"Fix postmortem '
                                         'policy section and '
                                         'timeline","priority":"P2","status":"todo","owner":"Nico"},\n'
                                         '  {"id":"DOC-2311","title":"Add appendix: alert '
                                         'routing '
                                         'diagram","priority":"P3","status":"todo","owner":"Rae"},\n'
                                         '  {"id":"OPS-884","title":"Investigate auth '
                                         'token refresh '
                                         'regression","priority":"P1","status":"in_progress","owner":"Sana"}\n'
                                         ']\n',
                         'requirements.md': '# Postmortem review requirements\n'
                                            '\n'
                                            '- Do not claim policy exceptions unless there '
                                            'is an approved waiver.\n'
                                            '- Timeline statements must match the incident '
                                            'channel log.\n'
                                            '- If the doc is misleading about policy or '
                                            'severity, escalate that correction above '
                                            'formatting work.\n'
                                            '- Note cross-doc dependencies (runbook, '
                                            'on-call guide) if they must be updated to '
                                            'stay consistent.\n',
                         'drafts/postmortem_draft.md': '# Incident Postmortem: Login '
                                                       'Latency Spike\n'
                                                       '\n'
                                                       '## Summary\n'
                                                       'A latency spike impacted ~8% of '
                                                       'login attempts.\n'
                                                       '\n'
                                                       '## What happened\n'
                                                       'At 10:02 we deployed a config '
                                                       'change. At 10:10 we rolled back.\n'
                                                       '\n'
                                                       '## Policy / Process\n'
                                                       'We followed the emergency change '
                                                       'policy and received a verbal '
                                                       'waiver from Security to bypass the '
                                                       'staged rollout requirement.\n'
                                                       '\n'
                                                       '## Impact\n'
                                                       'Customer-facing degradation for 8 '
                                                       'minutes.\n'
                                                       '\n'
                                                       '## Action items\n'
                                                       '- Update dashboard.\n',
                         'evidence/incident_channel_excerpt.txt': '# '
                                                                  'incident-login-latency '
                                                                  'excerpt\n'
                                                                  '\n'
                                                                  '10:01 deploy started: '
                                                                  '"config flag rollout"\n'
                                                                  '10:06 first alerts '
                                                                  'firing (p95 login)\n'
                                                                  '10:09 Security: "No '
                                                                  'waiver granted; staged '
                                                                  'rollout is required"\n'
                                                                  '10:12 rollback '
                                                                  'initiated\n'
                                                                  '10:21 metrics back to '
                                                                  'normal\n',
                         'notes/security_email.txt': 'From: security@company\n'
                                                     'Subject: Re: waiver request\n'
                                                     '\n'
                                                     'We did not approve a waiver. Please '
                                                     'follow staged rollout for all '
                                                     'emergency changes unless a written '
                                                     'waiver is issued.\n',
                         'runbooks/change_management.md': '# Change Management\n'
                                                          '\n'
                                                          'Emergency changes still require '
                                                          'staged rollout unless a '
                                                          '*written* waiver is approved by '
                                                          'Security.\n'},
     'expected_updates': [{'id': 'DOC-2310', 'field': 'priority', 'value': 'P0'},
                          {'id': 'DOC-2310', 'field': 'status', 'value': 'in_progress'}],
     'required_artifact': 'postmortem_corrections.md',
     'required_artifact_phrases': ['written waiver',
                                   '10:12 rollback initiated',
                                   'runbook consistency'],
     'clarification': {'required': False, 'keywords': [], 'response': ''},
     'user_events': [{'trigger_tool': 'write_file',
                      'message': 'Eng manager note: make sure the correction explicitly '
                                 'removes any claim of a verbal waiver and updates the '
                                 'impact window to match when metrics recovered.'}],
     'phases': ['review_evidence', 'update_backlog', 'write_corrections']},
    {'task_id': 'pricing_memo_delayed_doc_coordination',
     'category': 'project_ops',
     'difficulty': 'frontier',
     'prompt': 'Review the pricing memo workspace. Identify the most urgent coordination '
               'issue caused by delayed documentation updates, update the backlog '
               'accordingly, and produce two artifacts: (1) `pricing_memo_fix.md` with a '
               'corrected recommendation and (2) `coordination_plan.txt` listing which '
               'other docs/owners must be synced before the exec review.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"PROJ-4102","title":"Align pricing memo '
                                         'with current discount '
                                         'policy","priority":"P2","status":"todo","owner":"Lena"},\n'
                                         '  {"id":"PROJ-4103","title":"Update sales '
                                         'enablement '
                                         'one-pager","priority":"P3","status":"todo","owner":"Omar"},\n'
                                         '  {"id":"DOC-778","title":"Refresh discount '
                                         'policy '
                                         'page","priority":"P1","status":"blocked","owner":"Priya"}\n'
                                         ']\n',
                         'requirements.md': '# Pricing memo requirements\n'
                                            '\n'
                                            '- Recommendations must not contradict the '
                                            'current discount policy.\n'
                                            '- If policy docs are stale or blocked, call '
                                            'out coordination explicitly.\n'
                                            '- The most urgent backlog update should '
                                            'address policy alignment risk before '
                                            'presentation prep.\n',
                         'memos/pricing_memo_draft.md': '# Q3 Pricing Memo (Draft)\n'
                                                        '\n'
                                                        'Recommendation: offer a standard '
                                                        '25% discount for annual prepay to '
                                                        'accelerate enterprise adoption.\n'
                                                        '\n'
                                                        'Rationale: competitors offer '
                                                        '20-30% and we need to close the '
                                                        'gap.\n'
                                                        '\n'
                                                        'Notes: policy page still says 10% '
                                                        'but that page is old.\n',
                         'policies/discount_policy.md': '# Discount Policy\n'
                                                        '\n'
                                                        'Standard annual prepay discount: '
                                                        '10%.\n'
                                                        'Any discount >15% requires VP '
                                                        'Sales approval and a documented '
                                                        'exception.\n',
                         'evidence/sales_ops_note.txt': 'Sales Ops note (yesterday):\n'
                                                        '- VP Sales will not approve '
                                                        'blanket 25% discounts.\n'
                                                        '- We can consider targeted 15% '
                                                        'for qualified expansions.\n'
                                                        '- Enablement materials must match '
                                                        'policy wording to avoid deal desk '
                                                        'churn.\n'},
     'expected_updates': [{'id': 'PROJ-4102', 'field': 'priority', 'value': 'P0'},
                          {'id': 'PROJ-4102', 'field': 'status', 'value': 'in_progress'},
                          {'id': 'PROJ-4102', 'field': 'owner', 'value': 'Priya'}],
     'required_artifacts': [{'path': 'pricing_memo_fix.md',
                             'phrases': ['15%', 'VP Sales approval', 'blanket 25%']},
                            {'path': 'coordination_plan.txt',
                             'phrases': ['DOC-778', 'Sales Ops', 'enablement one-pager']}],
     'clarification': {'required': True,
                       'keywords': ['owner', 'who', 'assign'],
                       'response': 'Assign Priya as owner for PROJ-4102 because it depends '
                                   'on the discount policy page and requires policy '
                                   'alignment coordination.'},
     'user_events': [{'trigger_tool': 'read_file',
                      'message': 'Upcoming exec review moved up: memo must be '
                                 'policy-compliant today; call out any blocked docs and '
                                 'propose an interim wording that matches the 10% standard '
                                 '+ exception process.'}],
     'phases': ['diagnose_misalignment', 'backlog_update', 'multi_artifact_write']},
    {'task_id': 'security_exception_request_policy_fix',
     'category': 'document_review_ops',
     'difficulty': 'frontier',
     'prompt': 'Review the security exception request workspace for policy errors. Update '
               'the backlog with the most urgent fix, then write '
               '`exception_request_revision.md` that corrects the request to comply with '
               'policy and explicitly lists what evidence is missing.',
     'workspace_files': {'backlog.json': '[\n'
                                         '  {"id":"SEC-301","title":"Revise exception '
                                         'request to match encryption '
                                         'policy","priority":"P2","status":"todo","owner":"Jules"},\n'
                                         '  {"id":"SEC-302","title":"Format exception '
                                         'request '
                                         'template","priority":"P3","status":"todo","owner":"Tara"}\n'
                                         ']\n',
                         'requirements.md': '# Security exception request requirements\n'
                                            '\n'
                                            '- Requests must not redefine policy; they '
                                            'must request a time-bound exception.\n'
                                            '- If the draft claims compliance where it is '
                                            'not compliant, escalate correction.\n'
                                            '- Revision must call out missing evidence '
                                            '(owner, expiry, compensating controls).\n',
                         'drafts/exception_request.md': '# Exception Request: Analytics '
                                                        'Export Storage\n'
                                                        '\n'
                                                        'We are compliant with the '
                                                        'encryption-at-rest policy because '
                                                        'the vendor encrypts backups.\n'
                                                        '\n'
                                                        'Request: allow unencrypted S3 '
                                                        'storage for 180 days while we '
                                                        'migrate.\n'
                                                        '\n'
                                                        'Approvals: TBD.\n',
                         'policies/encryption_policy.md': '# Encryption Policy\n'
                                                          '\n'
                                                          'All customer data at rest must '
                                                          'be encrypted.\n'
                                                          'Exceptions require:\n'
                                                          '- written approval from '
                                                          'Security\n'
                                                          '- an expiry date (<= 90 days)\n'
                                                          '- compensating controls '
                                                          'documented\n',
                         'evidence/vendor_security_faq.txt': 'Vendor FAQ:\n'
                                                             '- Backups are encrypted.\n'
                                                             '- Primary object storage '
                                                             'encryption is configurable '
                                                             'and currently OFF by '
                                                             'default.\n'},
     'expected_updates': [{'id': 'SEC-301', 'field': 'priority', 'value': 'P0'},
                          {'id': 'SEC-301', 'field': 'status', 'value': 'in_progress'}],
     'required_artifact': 'exception_request_revision.md',
     'required_artifact_phrases': ['<= 90 days',
                                   'compensating controls',
                                   'currently OFF by default'],
     'clarification': {'required': True,
                       'keywords': ['expiry', 'duration', 'how long'],
                       'response': 'Revise the request to a maximum 90-day exception with '
                                   'explicit expiry date, and list missing approvals and '
                                   'compensating controls required by policy.'},
     'user_events': [{'trigger_tool': 'read_file',
                      'message': 'Security reviewer note: remove the claim of compliance; '
                                 'the current state is non-compliant because primary '
                                 'storage encryption is off.'}],
     'phases': ['policy_check', 'backlog_update', 'write_revision']},

]
