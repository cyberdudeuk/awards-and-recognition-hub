# Release log

The full log, with notes for every release since v2026.10.17.1, lives in `data/portal-data.json` (`releases`). The Hub shows it under *Build hub › Release log*.



## v2026.12.02.26 (2 December 2026)

- **D56. Bot checks are not broken links.** The weekly source check reports 401, 403 and 429 as "blocked by the site: read it in a browser", and opens an issue only for real breakage. This closes the false alarm in issue #25 (Diversity UK, 403).
- **D57. Passed deadlines are caught.** New live check K66 warns when a route row still calls a passed deadline open. The KAVS row now says its 2027 nominations closed on 1 December 2026; the organiser page was read on 1 December 2026.
- **D59. Per-route word limits.** The nomination draft now uses each route's own limit: Civil Service Awards 600, AI & Data Challenge 400. It also shows the Challenge form's shape (problem, change needed, datasets and organisations) mapped onto STAR, and passes it to the AI drafting prompt. K67 keeps limits in step with each route's stated format.
- **D62. Note layout.** Notes with an icon no longer leave an empty band under their text. The "To continue" note in every workflow no longer squeezes its text into one-letter lines.
- **D61. Word limits survive typos.** A typed word limit that is not a number now falls back to the route's own limit instead of switching the limit off.
- **D60. Duplicate check IDs are caught.** Check IDs must be unique: two checks sharing an ID let a break test test the wrong one. The smoke test now fails on duplicates.
- **D58. Publishing wording.** The pages.yml wording no longer claims a publishing gate that was removed in release 22. The GitHub config check now fails on that kind of drift.
## v2026.11.30.25 (30 November 2026)

- **Civil Service AI & Data Challenge 2026 to 2027 in full (CR-011).** Applications close at 6pm on Thursday 10 December 2026. The calendar adds:
  - workshops, February to March 2027 (tentative)
  - team submissions due, 25 March
  - Semi-Finalists announced, 5 May
  - Semi-Finals, 19 and 20 May
  - Grand Finale, 7 July 2027
- **Corrections.** The route row no longer says the cycle is unpublished, and the organisers now read DCMS, Cabinet Office, NTT DATA and Global Government Forum. Source read on 30 November 2026.
- **D54.** The smoke test refuses to run against a build that does not match the data.
## v2026.11.30.24 (30 November 2026)

- **OpenUK Awards 2027 countdown in the Hub.** Every route's at-a-glance card now counts down to its next nominations close and ceremony, with the status beside each. OpenUK shows 286 days to the estimated close (Sunday 12 September 2027) and 339 days to the estimated ceremony (Thursday 4 November 2027).
- The two OpenUK dates are estimates worked out from the 2023 to 2026 rounds. Both are held as TENTATIVE, say "(estimated)" in their titles and in every countdown, and join the OpenUK, Deadlines and Ceremonies calendars (CR-010). Replace them when OpenUK publishes its 2027 dates; the 1 June watch item is the reminder.
- `docs/openuk-awards-2027-plan.md`: a public copy of the OpenUK Awards 2027 nomination plan (dates, candidates, draft nominations, campaign and volunteer roles), so people without a Claude account can read it. It names the owner only as Em and carries no contact details.
- New self-checks, each with a deliberate break: K64 (an estimated date is never shown as confirmed) and K65 (the OpenUK route has a future close and ceremony in the calendar).
- Defect found and fixed: the OpenUK countdown was built as a separate page instead of in the Hub, so the Hub had no OpenUK dates to count down to. K65 now fails if the OpenUK close is dropped.
- Defect found and fixed: merging main into this pull request with "Update branch" left `data/portal-data.json` invalid (one release entry with two `status` and `notes` keys), and the policy scan stopped the build. The file was restored from the branch's last good commit; MAINTENANCE.md now says not to use "Update branch" on data changes.

## v2026.11.30.23 (30 November 2026)

- Maintenance release. The Civil Service Awards, British Diversity Awards and Analysis in Government Awards pages were re-read on 30 November. Everything matches the Hub: Civil Service Awards 2026 nominations are still closed with no shortlist or ceremony month (both stay tentative); British Diversity Awards dates are unchanged (finalists 14 January 2027, winners 17 March 2027); Analysis in Government Awards are still closed, with the shortlist "before Christmas". Registry rows CSA, BDA and AIG re-verified; no event or content changes.
- Defect found and fixed: none (overdue re-verification, raised by the staleness routine).

## v2026.11.30.22 (30 November 2026)

- **Name check replaces the private list as the publishing gate.** `tools/name_guard.py` runs in every build. It allows a person's name only inside a winner record with a public source (an https link, a date and a known source type), and stops the build on any other name-like phrase not in `data/approved-names.json`. That file holds 463 phrases for awards, organisations, places and interface wording, and no people. Found phrases are printed only with `NAME_GUARD_SHOW=1`, so a private name never reaches a public log.
- `NAME_SCAN_LIST` is now optional, for names that must never appear at all. The Pages and release workflows no longer refuse to publish without it.
- Answers review finding PR12: the old scan worked only when a secret held the list, and the list itself was personal data.
- Defect found and fixed: the Hub could not publish from 23 to 30 November because the gate depended on a secret that was never set (issue 15). New checks N1 and N2 have deliberate breaks, plus unit tests, and a planted name stops the build.

## v2026.11.29.21 (29 November 2026)

- **Source re-read: Ethnicity Awards.** The organiser's nomination-process page was blocked by a bot check on 22 November. It was read again on 29 November: every date matches the Hub (1 May open, 1 June close, 14 July Outstanding Employer, 22 October shortlist), and the ceremony is still "Autumn 2026" with no date. No calendar or content changes.
- Clears the staleness report for EA (issue 12).

## v2026.11.29.20 (29 November 2026)

- **New route: OpenUK Awards (CR-009).** These are the main UK awards for open technology. There is no public sector category, so the route explains how government open source can enter the general categories (Open Source Software, Governance, Community and others). Self-nomination is welcome.
- **Calendar.** A monthly watch reminder from 1 June 2027 (no 2027 dates published yet) and the OpenUK New Year's Honours List milestone on 31 December 2026. Both go into a new *OpenUK Awards* calendar file as well as the Watch and Milestones files.
- **Where it shows.** Route register (R21), At a glance, the route finder, the knowledge graph and a new *Open technology awards* group.
- **Sources.** OpenUK's awards and honours pages, read 29 November 2026. Other routes are unchanged since 22 November 2026.
- **Checks.** Build, lint, unit tests, smoke tests at 1280 px light and 390 px dark (118 pages, 77 deliberate breaks caught), five widths in both schemes, accessibility (236 views, 0 serious) and search evaluation all pass. The new cards were inspected visually at 1280 px light and 390 px dark.

## v2026.11.24.19 (24 November 2026)

- **Fixed: every check and publish had stopped (D51).** Merged dependency updates left `axe-core` and `eslint` listed twice in `package.json`, so `npm ci` refused it. One version of each is kept and the lockfile regenerated. A new duplicate-key check runs before any install.
- **Tools updated:** ESLint 10 (with `@eslint/js`, now a separate package), axe-core 4.14, Playwright 1.65 and newer pinned Actions.
- **Dead code removed (D52):** found by ESLint 10's new unused-assignment rule.
- No content or calendar changes. Sources were last verified on 22 November 2026.

## v2026.11.22.18 (22 November 2026)

- **Renamed.** The Recognition Opportunities Portal is now the Awards and Recognition Hub. Identifiers are unchanged (ADR-11).
- **Sources re-read.** All 17 organiser sources were read again: 16 confirmed. The Ethnicity Awards page sits behind a bot check and is marked not re-verified.
- **New deadline.** The Civil Service AI & Data Challenge 2026 to 2027 closes on 10 December 2026 (CR-008).
- **Corrections.**
  - AiG: the page now gives 16 October.
  - KAVS: the announcement date is no longer stated on the nomination page.
  - Honours: the 12-to-18-month timescale is on the GOV.UK honours page.
- **New self-checks**, each with a deliberate-break test:
  - K62: old name
  - K63: release codes
  - K12: break test added
- **Defects fixed**, each with a check:
  - D40: old name in the masthead
  - D41: hand-pasted release codes
  - D42: false late-reminder warning
  - D43: email-shaped placeholder
  - D44: inline handler blocked by the CSP
  - D45: calendar subscription file not published
  - D46: phone-width overflow on two pages
  - D47: low-contrast hero buttons in dark mode
  - D48: small link targets
  - D49: squeezed route titles
  - D50: notes split into one line per link
- **Repository.** Source moved to a public repository, with CI, Pages, a policy scan, llms.txt, JSON-LD and `artefact:*` metadata.
