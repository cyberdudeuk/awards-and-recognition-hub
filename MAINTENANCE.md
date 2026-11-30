# Maintenance

One person maintains this Hub. The effort below is **modelled**, not measured.

| Activity | Cadence | Modelled time |
|---|---|---|
| Re-read organiser pages flagged by the staleness check | 7 to 180 days per source | ~50 h/year |
| Approve and release calendar change records | As dates are published | ~20 h/year |
| Triage issues and ideas | Weekly | ~20 h/year |
| Dependency and security updates (Dependabot, CodeQL) | Weekly | ~12 h/year |
| Release checks and visual inspection (1280, 853 and 390 px; light and dark) | Each release | ~12 h/year |
| **Total** | | **~114 h/year** |

## Owner actions automation cannot do

- When the build stops on the name check, run `NAME_GUARD_SHOW=1 python build.py` to see the phrases. Add an award, organisation or place to `data/approved-names.json` in a pull request; a person only ever appears in a winner record with a public source link. The `NAME_SCAN_LIST` secret is optional.
- Protect the `main` branch (`tools/protect_branch.sh`, which needs an admin token).
- Re-read any page that blocks automated checks. The Ethnicity Awards page did this on 22 November 2026.
- Retire the Hub, or hand it to a successor, using the *Build hub › Handover* page.

## Rollback

Every release is tagged. To roll back:

1. Revert `main` to the previous tag.
2. Let the Pages workflow republish.

The `gh-pages` branch history also keeps every published build.

- **Never use GitHub's "Update branch" on a pull request that changes `data/portal-data.json`.** A text merge can join two release entries into one invalid object (30 Nov 2026, PR #23: the policy scan stopped the build with "duplicate JSON key"). Instead, restore the file from the branch's own last good commit, or rebuild the change on current main, and push a new commit. The policy scan is the check that catches it.

