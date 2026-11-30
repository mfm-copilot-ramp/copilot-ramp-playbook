"""
Reconciler · Edit & PR Step

Reads the verified workplan from select_issues.py, performs surgical edits,
and opens one PR per logical change with proper labels and formatting.

For accuracy-risk issues:
  - Corrects how the product/feature/rate is described across ALL affected pages
  - Searches broadly (stages, solutions, glossary, estimator) for repeated framing
  - Keeps edits minimal and precise

For new-resource issues:
  - Adds the link in RESOURCES.md and/or the relevant stage's resources section
  - Matches existing table formatting exactly

Usage:
    python automation/reconciler/edit_and_pr.py [--dry-run]

Requires:
    - gh CLI authenticated
    - git configured (user.name, user.email)
    - automation/state/reconciler-workplan.json from select_issues.py
"""

import argparse
import json
import logging
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

# ── Paths ────────────────────────────────────────────────────────────────────
REPO_ROOT = Path(__file__).resolve().parents[2]
WORKPLAN_FILE = REPO_ROOT / "automation" / "state" / "reconciler-workplan.json"
DOCS_DIR = REPO_ROOT / "docs"
RESOURCES_FILE = DOCS_DIR / "RESOURCES.md"

# ── Config ───────────────────────────────────────────────────────────────────
MAX_FILES_PER_PR = 3  # scope cap from copilot-instructions.md
REQUEST_TIMEOUT = 30
USER_AGENT = "CopilotRampCookbook-Reconciler/1.0"
HUMAN_REVIEW_LABEL = "needs-human-review"

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger("reconciler.edit")


def load_workplan() -> list[dict]:
    """Load the verified workplan."""
    if not WORKPLAN_FILE.exists():
        return []
    with open(WORKPLAN_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def git_branch_exists(branch: str) -> bool:
    """Check if a branch already exists locally or on origin (an open PR branch counts)."""
    result = subprocess.run(
        ["git", "branch", "--list", branch],
        capture_output=True, text=True, cwd=REPO_ROOT,
    )
    if result.stdout.strip():
        return True
    result = subprocess.run(
        ["git", "ls-remote", "--heads", "origin", branch],
        capture_output=True, text=True, cwd=REPO_ROOT, timeout=30,
    )
    return bool(result.stdout.strip())


def delete_remote_branch(branch: str) -> None:
    """Remove a pushed branch whose PR could not be opened, so the next run can retry."""
    subprocess.run(
        ["git", "push", "origin", "--delete", branch],
        capture_output=True, text=True, cwd=REPO_ROOT, timeout=60,
    )


def create_branch(branch_name: str) -> bool:
    """Create and checkout a new branch from the default branch."""
    # Fetch latest
    subprocess.run(["git", "fetch", "origin"], capture_output=True, cwd=REPO_ROOT)

    # Get default branch
    result = subprocess.run(
        ["gh", "repo", "view", "--json", "defaultBranchRef", "-q", ".defaultBranchRef.name"],
        capture_output=True, text=True, cwd=REPO_ROOT,
    )
    default_branch = result.stdout.strip() or "main"

    # Create branch
    result = subprocess.run(
        ["git", "checkout", "-b", branch_name, f"origin/{default_branch}"],
        capture_output=True, text=True, cwd=REPO_ROOT,
    )
    if result.returncode != 0:
        log.error(f"Failed to create branch: {result.stderr}")
        return False
    return True


def add_resource_to_resources_md(
    title: str,
    description: str,
    url: str,
    category: str,
) -> bool:
    """
    Add a new resource link to RESOURCES.md in the appropriate stage section.
    Returns True if the file was modified.
    """
    if not RESOURCES_FILE.exists():
        log.warning("RESOURCES.md not found")
        return False

STAGE_SECTIONS = {
    "cross-journey": ("## Cross-journey", "Cross-journey"),
    "chat": ("## Stage 1", "Stage 1 · Chat"),
    "first-party": ("## Stage 2", "Stage 2 · First-party agents"),
    "cowork": ("## Stage 3", "Stage 3 · Cowork"),
    "agent-builder": ("## Stage 4", "Stage 4 · Agent Builder"),
    "autopilots": ("## Stage 5", "Stage 5 · Autopilots"),
    "studio": ("## Stage 6", "Stage 6 · Copilot Studio"),
    "foundry": ("## Stage 7", "Stage 7 · Foundry"),
    "governance": ("## Governance", "Governance & IT"),
}

# Title keywords → stage, checked in order (most specific first). Used when the Watcher's
# category is the feed-level default ("cross-journey"), e.g. every M365 Roadmap item.
TITLE_STAGE_RULES = [
    (r"copilot studio|agent flow|power automate|power apps|power pages|dataverse|power platform|contact center", "studio"),
    (r"\bfoundry\b|azure ai", "foundry"),
    (r"autopilot|\bscout\b", "autopilots"),
    (r"agent builder|declarative agent", "agent-builder"),
    (r"\bcowork\b", "cowork"),
    (r"researcher|analyst|first[- ]party agent|sales research agent|facilitator", "first-party"),
    (r"admin center|cost management|spending polic|governance|purview|entra|intune|usage report", "governance"),
    (r"copilot chat|microsoft 365 copilot|microsoft copilot \(microsoft 365\)|teams|outlook|word|excel|powerpoint|onenote|edge", "chat"),
]

# Dated announcements (roadmap entries, changelogs, blog posts, release notes) go into
# "Recently announced" instead of the curated, evergreen stage tables.
NEWS_URL_PATTERN = re.compile(
    r"roadmap|changelog|/blog|blogs\.|techcommunity\.|release-notes|whats-new|what-s-new",
    re.IGNORECASE,
)
NEWS_SECTION = "## Recently announced"
NEWS_TABLE_HEADER = (
    "| Added | Stage | Announcement | Why it matters | Link |\n"
    "|-------|-------|--------------|----------------|------|"
)
NEWS_MAX_ROWS = 40


def strip_signal_prefix(title: str) -> str:
    """Drop the Watcher's emoji + 'New:'/'Changed:' prefix from an issue title."""
    return re.sub(r"^(?:\[intel:[\w-]+\]\s*|[📡🔄]\s*(?:New|Changed):\s*)", "", title or "").strip()


def md_cell(text: str, limit: int | None = None) -> str:
    """Make text safe for one Markdown table cell (no pipes, no line breaks)."""
    text = " ".join(str(text or "").split()).replace("|", "—")
    if limit and len(text) > limit:
        text = text[: limit - 1].rsplit(" ", 1)[0] + "…"
    return text


def infer_category(category: str, title: str, affected_files: list[str]) -> str:
    """Pick the RESOURCES.md section: specific Watcher category first, then the title."""
    if category and category in STAGE_SECTIONS and category != "cross-journey":
        return category
    lowered = (title or "").lower()
    for pattern, stage in TITLE_STAGE_RULES:
        if re.search(pattern, lowered):
            return stage
    return "cross-journey"


def link_label(url: str) -> str:
    bare = url.split("//", 1)[-1]
    return md_cell(bare if len(bare) <= 50 else bare[:50] + "…")


def add_news_row(title: str, why: str, url: str, category: str, content: str) -> str:
    """Insert a row at the top of the 'Recently announced' table, creating it if needed."""
    stage_label = STAGE_SECTIONS.get(category, STAGE_SECTIONS["cross-journey"])[1]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    row = (
        f"| {today} | {stage_label} | **{md_cell(title, 110)}** | {md_cell(why, 220)} | "
        f"[{link_label(url)}]({url}) |"
    )
    if NEWS_SECTION not in content:
        block = (
            f"\n---\n\n{NEWS_SECTION}\n\n"
            "Dated announcements picked up by the site's Watcher automation, newest first. Each one is\n"
            "Microsoft-direct; stage pages and the curated tables above get updated when an item changes\n"
            "how a stage works.\n\n"
            f"{NEWS_TABLE_HEADER}\n{row}\n"
        )
        return content.rstrip("\n") + "\n" + block
    header_end = content.index(NEWS_TABLE_HEADER, content.index(NEWS_SECTION)) + len(NEWS_TABLE_HEADER)
    content = content[:header_end] + "\n" + row + content[header_end:]
    # Keep the table bounded: drop the oldest rows beyond NEWS_MAX_ROWS.
    section_start = content.index(NEWS_SECTION)
    lines = content[section_start:].split("\n")
    table_rows = [i for i, l in enumerate(lines) if l.startswith("| 20")]
    for i in reversed(table_rows[NEWS_MAX_ROWS:]):
        del lines[i]
    return content[:section_start] + "\n".join(lines)


def add_resource_to_resources_md(
    title: str,
    description: str,
    url: str,
    category: str,
) -> bool:
    """
    Add a new resource link to RESOURCES.md. Dated announcements go into the
    'Recently announced' table; evergreen resources go into their stage table.
    Returns True if the file was modified.
    """
    if not RESOURCES_FILE.exists():
        log.warning("RESOURCES.md not found")
        return False

    content = RESOURCES_FILE.read_text(encoding="utf-8")

    # Check if URL already exists
    if url in content:
        log.info(f"  URL already in RESOURCES.md — skipping")
        return False

    if NEWS_URL_PATTERN.search(url):
        content = add_news_row(title, description, url, category, content)
        RESOURCES_FILE.write_text(content, encoding="utf-8")
        log.info(f"  Added to RESOURCES.md → {NEWS_SECTION} ({category})")
        return True

    target_section = STAGE_SECTIONS.get(category, STAGE_SECTIONS["cross-journey"])[0]

    # Find the section and its table
    section_pattern = re.escape(target_section)
    # Find the last row of the table in this section (before the next --- or ## heading)
    match = re.search(
        rf"({section_pattern}[^\n]*\n.*?\|[^\n]+\|[^\n]+\|[^\n]+\|)\s*(\n---|\n##|\n\*\*|\Z)",
        content,
        re.DOTALL,
    )

    if not match:
        log.warning(f"  Could not find section '{target_section}' table in RESOURCES.md")
        return False

    # Build the new row matching existing format
    new_row = f"\n| **{md_cell(title, 110)}** | {md_cell(description, 160)} | [{link_label(url)}]({url}) |"

    # Insert after the last table row
    insert_pos = match.end(1)
    content = content[:insert_pos] + new_row + content[insert_pos:]

    RESOURCES_FILE.write_text(content, encoding="utf-8")
    log.info(f"  Added resource to RESOURCES.md in {target_section}")
    return True


def search_and_replace_in_files(
    files: list[str],
    old_pattern: str,
    new_text: str,
    is_regex: bool = False,
) -> list[str]:
    """
    Search and replace across files. Returns list of modified file paths.
    Respects the 3-file cap.
    """
    modified = []
    for file_path in files[:MAX_FILES_PER_PR]:
        full_path = REPO_ROOT / file_path
        if not full_path.exists():
            continue

        content = full_path.read_text(encoding="utf-8")
        if is_regex:
            new_content = re.sub(old_pattern, new_text, content)
        else:
            new_content = content.replace(old_pattern, new_text)

        if new_content != content:
            full_path.write_text(new_content, encoding="utf-8")
            modified.append(file_path)
            log.info(f"  Modified: {file_path}")

    return modified


def run_quality_checks() -> bool:
    """Run check-content.py and mkdocs build --strict."""
    log.info("  Running quality checks...")

    # check-content.py
    result = subprocess.run(
        ["python", "tooling/qa/check-content.py"],
        capture_output=True, text=True, cwd=REPO_ROOT, timeout=60,
    )
    if result.returncode != 0:
        log.error(f"  check-content.py failed: {result.stdout}\n{result.stderr}")
        return False

    # mkdocs build --strict
    result = subprocess.run(
        ["python", "-m", "mkdocs", "build", "--strict"],
        capture_output=True, text=True, cwd=REPO_ROOT, timeout=300,
    )
    if result.returncode != 0:
        log.error(f"  mkdocs build --strict failed: {result.stderr}")
        return False

    log.info("  Quality checks passed ✓")
    return True


def create_pr(
    branch: str,
    title: str,
    body: str,
    issue_number: int,
    dry_run: bool = False,
    closes: list[int] | None = None,
) -> str | None:
    """Create a PR with proper labels. Returns PR URL or None."""
    closes = closes or [issue_number]
    if dry_run:
        log.info(f"  [DRY RUN] Would create PR: {title}")
        return "https://github.com/dry-run"

    # Stage and commit
    result = subprocess.run(
        ["git", "add", "-A"], capture_output=True, cwd=REPO_ROOT,
    )
    result = subprocess.run(
        ["git", "diff", "--cached", "--quiet"], capture_output=True, cwd=REPO_ROOT,
    )
    if result.returncode == 0:
        log.info("  No changes to commit")
        return None

    subprocess.run(
        ["git", "commit", "-m", f"fix: {title}\n\n" + "\n".join(f"Closes #{n}" for n in closes)],
        capture_output=True, cwd=REPO_ROOT,
    )

    # Push branch
    result = subprocess.run(
        ["git", "push", "--set-upstream", "origin", branch],
        capture_output=True, text=True, cwd=REPO_ROOT, timeout=60,
    )
    if result.returncode != 0:
        log.error(f"  Push failed: {result.stderr}")
        return None

    # Create PR
    cmd = [
        "gh", "pr", "create",
        "--title", title,
        "--body", body,
        "--label", "automation",
        "--label", "needs-human-review",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO_ROOT, timeout=30)
    if result.returncode != 0:
        log.error(f"  PR creation failed: {result.stderr}")
        if "not permitted to create or approve pull requests" in result.stderr:
            log.error(
                "  Enable Settings → Actions → General → 'Allow GitHub Actions to create "
                "and approve pull requests' for this repository."
            )
        delete_remote_branch(branch)
        return None

    pr_url = result.stdout.strip()
    log.info(f"  PR created: {pr_url}")
    return pr_url


def format_pr_body(
    item: dict,
    modified_files: list[str],
    change_description: str,
    retrieval_date: str,
) -> str:
    """Format PR body per copilot-instructions.md spec."""
    source_url = item["source_url"]
    issue_number = item["issue_number"]
    issue_type = item["issue_type"]

    files_list = "\n".join(f"- `{f}`" for f in modified_files)

    return f"""## What changed

{change_description}

**Files modified:**
{files_list}

## Why

{issue_type.replace('-', ' ').title()} detected by the Watcher automation.
Original signal: #{issue_number}

## Backlog issue

Closes #{issue_number}

## Sources

| Claim | URL | Retrieved |
|-------|-----|-----------|
| {item['issue_title'][:80]} | {source_url} | {retrieval_date} |

---
*Generated by the Reconciler automation. See `automation/README.md` for pipeline docs.*
"""


def handle_new_resource(item: dict, dry_run: bool = False) -> list[str]:
    """Handle a new-resource issue by adding to RESOURCES.md."""
    source_url = item["source_url"]
    title = item["issue_title"]
    # Clean up title (remove emoji prefixes)
    clean_title = re.sub(r"^[📡🔄]\s*(New|Changed):\s*", "", title).strip()

    # Determine category from the source verification
    verification = item.get("source_verified", {})
    page_title = verification.get("title", clean_title)

    category = infer_category(item.get("category", ""), clean_title, item.get("affected_files", []))
    description = item.get("why") or f"Official Microsoft resource — {page_title[:80]}"

    modified = []
    if add_resource_to_resources_md(
        title=clean_title,
        description=description,
        url=source_url,
        category=category,
    ):
        modified.append("docs/RESOURCES.md")

    return modified


def handle_accuracy_risk(item: dict, dry_run: bool = False) -> list[str]:
    """
    Handle an accuracy-risk issue.

    This is the most complex case — we need to understand what changed and
    update all affected pages. For safety, we do targeted string replacements
    guided by the issue content and source verification.
    """
    affected_files = item.get("affected_files", [])
    source_url = item["source_url"]

    # Fetch the source page to understand current state
    try:
        resp = requests.get(source_url, timeout=REQUEST_TIMEOUT, headers={"User-Agent": USER_AGENT})
        resp.raise_for_status()
        source_content = resp.text
    except requests.RequestException as e:
        log.warning(f"  Cannot fetch source for accuracy check: {e}")
        return []

    # For accuracy-risk, we add a verification comment to affected files
    # marking them as needing review with the current source state.
    # The actual text edits require understanding the specific change,
    # which is best done by a human or more sophisticated agent.
    #
    # However, we CAN handle common cases:
    # 1. URL redirects (source moved)
    # 2. Stale links that need updating

    verification = item.get("source_verified", {})
    modified = []

    # Case 1: URL redirect — update all references to the old URL
    if verification.get("redirected"):
        old_url = source_url
        new_url = verification["final_url"]
        log.info(f"  URL redirect detected: {old_url} → {new_url}")
        modified = search_and_replace_in_files(affected_files, old_url, new_url)

    # For other accuracy-risk cases, we can't safely auto-edit without
    # understanding the semantic change. Leave for human review but
    # update the issue with verification findings.
    if not modified and not dry_run:
        log.info("  Accuracy-risk requires human judgment — updating issue with findings")
        comment = (
            f"🔍 **Reconciler verification** ({datetime.now(timezone.utc).strftime('%Y-%m-%d')})\n\n"
            f"Source verified: {source_url}\n"
            f"- Status: {'✅ Reachable' if verification.get('reachable') else '❌ Unreachable'}\n"
            f"- Redirected: {'Yes → ' + verification.get('final_url', '') if verification.get('redirected') else 'No'}\n"
            f"- Page title: {verification.get('title', 'N/A')}\n\n"
            f"**Affected files identified:** {len(affected_files)}\n"
            + "\n".join(f"- `{f}`" for f in affected_files[:10])
            + "\n\n"
            f"⚠️ This accuracy-risk requires human judgment for the semantic edit. "
            f"The automated reconciler has verified the source is live and identified affected pages."
        )
        subprocess.run(
            ["gh", "issue", "comment", str(item["issue_number"]), "--body", comment],
            capture_output=True, timeout=15, cwd=REPO_ROOT,
        )
        # Park the issue for a human so the daily run doesn't re-post the same comment
        subprocess.run(
            ["gh", "issue", "edit", str(item["issue_number"]), "--add-label", HUMAN_REVIEW_LABEL],
            capture_output=True, timeout=15, cwd=REPO_ROOT,
        )

    return modified


def process_resource_batch(items: list[dict], retrieval_date: str, dry_run: bool) -> list[int]:
    """Add every new-resource item to RESOURCES.md in one branch and one PR.

    Issues whose link is already on the page are closed as covered, so they stop
    occupying the per-run cap. Returns the issue numbers whose PR could not be opened.
    """
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M")
    branch_name = f"reconciler/resources-{stamp}"
    log.info(f"\n{'='*50}")
    log.info(f"Resource batch: {len(items)} item(s) → {branch_name}")
    if not dry_run and not create_branch(branch_name):
        return []

    added: list[dict] = []
    for item in items:
        log.info(f"Issue #{item['issue_number']}: {item['issue_title'][:70]}")
        if handle_new_resource(item, dry_run=dry_run):
            added.append(item)
        elif not dry_run:
            subprocess.run(
                ["gh", "issue", "close", str(item["issue_number"]), "--reason", "completed",
                 "--comment", "The Reconciler found this link already listed in RESOURCES.md — closing as covered."],
                capture_output=True, timeout=30, cwd=REPO_ROOT,
            )

    def back_to_default() -> None:
        if not dry_run:
            subprocess.run(["git", "checkout", "--", "."], capture_output=True, cwd=REPO_ROOT)
            subprocess.run(["git", "checkout", "-"], capture_output=True, cwd=REPO_ROOT)

    if not added:
        log.info("  No new links to add — no PR")
        back_to_default()
        return []

    if not dry_run and not run_quality_checks():
        log.error("  Quality checks failed — reverting the batch")
        back_to_default()
        return [i["issue_number"] for i in added]

    numbers = [i["issue_number"] for i in added]
    rows = "\n".join(
        f"| #{i['issue_number']} | {md_cell(strip_signal_prefix(i['issue_title']), 90)} | "
        f"{infer_category(i.get('category', ''), i['issue_title'], i.get('affected_files', []))} | "
        f"{i['source_url']} | {retrieval_date} |"
        for i in added
    )
    body = f"""## What changed

Added {len(added)} official Microsoft link(s) to `docs/RESOURCES.md`. Dated announcements (roadmap,
changelog, blog, release notes) go into **Recently announced**; evergreen resources go into their stage table.

| Issue | Item | Section | Source | Retrieved |
|-------|------|---------|--------|-----------|
{rows}

## Backlog issues

{chr(10).join(f'Closes #{n}' for n in numbers)}

---
*Generated by the Reconciler automation. See `automation/README.md` for pipeline docs.*
"""
    pr_url = create_pr(
        branch=branch_name,
        title=f"[Reconciler] Add {len(added)} new Microsoft resource link(s)",
        body=body,
        issue_number=numbers[0],
        dry_run=dry_run,
        closes=numbers,
    )
    if pr_url and not dry_run:
        for n in numbers:
            subprocess.run(
                ["gh", "issue", "edit", str(n), "--add-label", "intel:in-progress",
                 "--remove-label", "intel:triage,intel:ready"],
                capture_output=True, timeout=15, cwd=REPO_ROOT,
            )
    if not dry_run:
        subprocess.run(["git", "checkout", "-"], capture_output=True, cwd=REPO_ROOT)
    return [] if (pr_url or dry_run) else numbers


def main():
    parser = argparse.ArgumentParser(description="Reconciler edit & PR step")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    workplan = load_workplan()
    if not workplan:
        log.info("No items in workplan — nothing to do")
        sys.exit(0)

    log.info(f"Processing {len(workplan)} workplan items")
    retrieval_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    pr_failures: list[int] = []

    # New-resource items all edit docs/RESOURCES.md, so one PR per issue made every PR after
    # the first conflict. Batch them into a single PR per run instead.
    resource_items = [i for i in workplan if i["issue_type"] == "new-resource"]
    workplan = [i for i in workplan if i["issue_type"] != "new-resource"]
    if resource_items:
        pr_failures += process_resource_batch(resource_items, retrieval_date, args.dry_run)

    for item in workplan:
        issue_number = item["issue_number"]
        issue_type = item["issue_type"]
        log.info(f"\n{'='*50}")
        log.info(f"Issue #{issue_number} ({issue_type}): {item['issue_title'][:60]}")

        # Create a branch for this change
        branch_name = f"reconciler/issue-{issue_number}"
        if git_branch_exists(branch_name):
            log.info(f"  Branch {branch_name} already exists — skipping (idempotency)")
            continue

        if not args.dry_run:
            if not create_branch(branch_name):
                continue

        # Perform the edit based on issue type
        if issue_type == "new-resource":
            modified_files = handle_new_resource(item, dry_run=args.dry_run)
            change_description = "Added new official Microsoft resource to RESOURCES.md"
        elif issue_type == "accuracy-risk":
            modified_files = handle_accuracy_risk(item, dry_run=args.dry_run)
            change_description = "Updated content to reflect current official Microsoft documentation"
        else:
            log.warning(f"  Unknown issue type: {issue_type}")
            continue

        if not modified_files:
            log.info(f"  No files modified — skipping PR")
            # Return to original branch
            if not args.dry_run:
                subprocess.run(
                    ["git", "checkout", "-"], capture_output=True, cwd=REPO_ROOT,
                )
            continue

        # Run quality checks before PR
        if not args.dry_run:
            if not run_quality_checks():
                log.error(f"  Quality checks failed — reverting")
                subprocess.run(
                    ["git", "checkout", "--", "."], capture_output=True, cwd=REPO_ROOT,
                )
                subprocess.run(
                    ["git", "checkout", "-"], capture_output=True, cwd=REPO_ROOT,
                )
                continue

        # Create PR
        pr_title = f"[Reconciler] {item['issue_title'][:70]}"
        pr_body = format_pr_body(item, modified_files, change_description, retrieval_date)

        pr_url = create_pr(
            branch=branch_name,
            title=pr_title,
            body=pr_body,
            issue_number=issue_number,
            dry_run=args.dry_run,
        )
        if not pr_url and not args.dry_run:
            pr_failures.append(issue_number)

        if pr_url and not args.dry_run:
            # Mark issue as in-progress
            subprocess.run(
                ["gh", "issue", "edit", str(issue_number),
                 "--add-label", "intel:in-progress",
                 "--remove-label", "intel:triage,intel:ready"],
                capture_output=True, timeout=15, cwd=REPO_ROOT,
            )

        # Return to default branch for next iteration
        if not args.dry_run:
            subprocess.run(
                ["git", "checkout", "-"], capture_output=True, cwd=REPO_ROOT,
            )

    log.info(f"\n{'='*50}")
    log.info("Reconciler edit step complete")
    if pr_failures:
        log.error(f"Could not open PRs for issue(s): {', '.join(f'#{n}' for n in pr_failures)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
