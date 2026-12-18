# Proposal: Promote Refined Consecutive Bouts

## Status

Proposed. This document records the work required to replace the established
Most Consecutive Bouts artifact with the refined scheduling-window artifact.
It does not authorize or implement the replacement.

## Decision proposed

Promote the calculation currently published as
`most_consecutive_bouts_refined` to the canonical
`most_consecutive_bouts` page and artifact. Remove the original calculation,
the provisional duplicate page and all dual-publication wiring after the
promoted output has passed the differential and regression gates below.

The public URL remains:

```text
index.html?page=most_consecutive_bouts
```

Existing links and bookmarks therefore continue to work. The provisional
`most_consecutive_bouts_refined` page disappears.

## Why replace the original

The original producer adjudicates sub-sekitori absences only at basho level.
When a rikishi has fewer than the expected appearances, it can establish that
a break occurred but cannot reliably split appearances on the two sides of
the missed opportunity.

The refined producer uses the later JSA scheduling-window findings. From
1989/01, it combines dated outcomes with the independently published final
absence count and assigns an absence to an empty scheduling window when the
assignment is unique. A window-level location is sufficient to split a streak;
an invented exact absence day is neither required nor published.

The refined artifact also:

- treats `W`, `L`, `FS` and draws as appearance points;
- treats `FP` as an exact-day break;
- preserves declared sanctioned absences, currently Tamawashi's 2022/07
  heya-quarantine withdrawal;
- publishes a guaranteed total and possible maximum when absence placement can
  affect the longest streak;
- marks such a total with an accessible asterisk and explanatory hover text;
- separates streak precision from whether the represented career is whole;
  and
- displays an open end as `-` while sorting it after every dated end.

## Scope of the promotion

### Producer

1. Rename or replace
   `src.analysis.sumo_history.records.consecutive_bouts_v2` as the canonical
   `src.analysis.sumo_history.records.consecutive_bouts` producer.
2. Move the sanctioned-absence declaration out of the old implementation
   before deleting it. It may live in the promoted module or a small shared
   policy module.
3. Make the promoted producer write the canonical public filename:

   ```text
   longest_streak_candidates.csv
   ```

4. Retain the useful review outputs under settled names:

   ```text
   streaks_audit.csv
   comparison_previous.csv
   ```

   The comparison output is optional after promotion and may be removed once
   the migration has been accepted.
5. Remove the original producer after no production import or documented
   command refers to it.

### Site89 publication

1. Publish the promoted CSV under the existing canonical route:

   ```text
   sumo-history/records/most-consecutive-bouts/data/longest_streak_candidates.csv
   ```

2. Keep only the canonical artifact ID `most_consecutive_bouts` in the site89
   bundle contract, producer artifact set and runtime manifest.
3. Replace the canonical page's table, notes and `Whole career` filter with the
   refined declarations.
4. Remove the provisional page definition, navigation entry, artifact
   declaration, filter declaration and bundle file requirement.
5. Retarget the conditional generic-table annotation from the provisional
   artifact ID to the canonical ID.
6. Rewrite the refined-candidate documentation as the settled specification
   and remove provisional language.

### Deletion and simplification

The old producer currently contains about 649 lines. After preserving the
small sanctioned-absence policy, approximately 625 lines should be removable.
Collapsing the duplicate site declarations should remove or consolidate a
further 50 to 80 lines. The expected simplification is therefore roughly 680
to 710 lines, excluding the already redundant `make_site2` product.

This proposal does not broaden into a `make_site2` cleanup. No new dependency
on that product should be introduced.

## Required regression protection

### Refined-output equivalence

Before changing names or deleting the original, generate and retain the
refined candidate and audit outputs from fixed History and final-record inputs.
After promotion, the canonical producer must reproduce the same:

- rikishi identities and shikona;
- guaranteed and possible bout totals;
- positions and deterministic tie ordering;
- start and end labels;
- precision classifications;
- uncertainty explanations;
- represented-career status; and
- guaranteed and possible audit streaks.

Promotion changes ownership and public naming, not the accepted refined
calculation.

### Known-rikishi cases

Against the same fixed input snapshot, test at least:

- Tenichi, rikishi 179: 908 appearances from 1993/05/02 through 2015/01/10,
  exact and not whole;
- Otsukasa, rikishi 63: 1,256 appearances from 1993/07/15 through 2009/03/12,
  exact and not whole;
- Tokushoryu, rikishi 11726: 1,123 appearances without an asterisk when the
  later ambiguous absence cannot change that longest total; and
- Tamawashi, rikishi 5944: the sanctioned 2022/07 withdrawal preserves
  continuity and the end remains open at the selected snapshot.

Tamawashi's numeric total must be fixed to the selected snapshot rather than
to a moving live-store value.

### Calculation contract

Unit tests must continue to cover:

- each appearance and no-show outcome;
- missing sekitori days;
- assigned first, middle and final sub-sekitori windows;
- adjacent appearances across a window boundary;
- multiple assigned windows;
- FP and a separate absence in the same basho;
- exceptional eighth appearances;
- incomplete and cancelled basho;
- sanctioned absences;
- guaranteed and possible ambiguity bounds;
- ambiguity outside the longest streak;
- banzuke departure, retirement and later return; and
- open-end display and sorting.

### Public contract

Tests must establish that:

- `page=most_consecutive_bouts` renders the promoted artifact;
- the provisional page ID is absent;
- navigation contains one Most Consecutive Bouts entry;
- the bundle contains one canonical artifact and one canonical CSV path;
- exact totals have no asterisk;
- uncertain totals have accessible hover text;
- the Whole-career filter uses the represented-career field;
- shikona links retain the correct rikishi ID; and
- an open `-` end sorts after every dated end in ascending order.

## Proving that other artifacts are unchanged

Promotion changes shared orchestration and bundle declarations, so isolation
must be demonstrated rather than assumed.

### Differential build

1. Select fixed History, final-record, Future, banzuke, prior, bio and results
   inputs.
2. Build the current site89 bundle into a baseline directory.
3. Apply the promotion and build the site89 bundle into a separate candidate
   directory using exactly the same inputs.
4. Compare every declared artifact file by hash.
5. Permit differences only in:

   - the canonical consecutive-bouts CSV and its former provisional copy;
   - the consecutive-bouts entries in the bundle and runtime manifests;
   - navigation and generated shell files that embed the removed provisional
     page; and
   - cache-busting values caused solely by the changed runtime or manifest.

6. Require every other produced artifact to be byte-for-byte identical. If a
   producer writes timestamps, normalize only the known timestamp fields and
   compare the remaining structured content.

The comparison must explicitly cover ratings, standings, banzuke changes,
basho results, career comparisons, rating changes, probability artifacts,
ages, prospects, career-length outputs and all other model-independent
artifacts.

### Manifest and navigation comparison

Compare the baseline and candidate runtime manifests structurally. For every
unrelated page, headings, summaries, filters, artifact declarations, data
paths and renderer settings must be identical. The only navigation change is
removal of the provisional refined entry; the canonical link remains stable.

Because the asterisk renderer lives in the shared generic-table runtime, run
the generic-table tests for all declared table artifacts. The conditional
branch must affect only the canonical consecutive-bouts artifact.

## Acceptance criteria

Promotion is ready to commit only when:

1. refined-output equivalence passes on fixed inputs;
2. all calculation, known-rikishi and public-contract tests pass;
3. the differential build reports no unexplained change outside the promoted
   artifact and its expected shell wiring;
4. the full automated test suite passes;
5. a complete `src.analysis.site89` production run succeeds with progress
   reporting;
6. `src.products.make_site89 --local-only` builds and deploys successfully;
7. the canonical page is manually checked for default ordering, Whole-career
   filtering, links, hover behaviour and End sorting; and
8. repository search finds no production reference to the deleted producer,
   provisional artifact ID or provisional CSV filename.

## Rollback

Keep the last accepted pre-promotion commit and its site89 bundle until the
promoted page has been sanity checked. If a calculation or collateral-site
regression appears, revert the promotion commit and redeploy the retained
bundle. Do not attempt to restore only the public CSV when the bundle contract,
manifest and runtime were changed together.

