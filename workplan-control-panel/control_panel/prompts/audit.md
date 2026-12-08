Audit $id: $title.

Read the system record at docs/state.md, the task brief selected from the active
tracker at docs/workplan/$brief, skills/audit-task/SKILL.md,
and all applicable AGENTS.md files.
Audit $id as skills/audit-task/SKILL.md describes, against the implementation
pull request $pr_url at its head commit
$head on branch $branch.

Post the report as a review on $pr_url, submitted as a comment: do not approve
the pull request or request changes. Change no code, and do not commit or push.
Start the comment with exactly:
Report: audit $id $head
On the next line write the audit state: Not Complete, Input Required or Complete.
