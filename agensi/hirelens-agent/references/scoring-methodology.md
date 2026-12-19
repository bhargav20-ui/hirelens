# HireLens scoring methodology

HireLens reports two separate values.

## Skill match score

The original HireLens definition is retained:

100 × matched distinct recognized job skills ÷ distinct recognized job skills in the available job text.

The matcher uses the same technical vocabulary and common aliases as the public HireLens backend. Matching is case-insensitive and uses token boundaries. Each recognized skill is counted once.

- Not scorable: no vocabulary skills were recognized in the available job text. Do not display this as 0%.
- 0%: at least one recognized job skill exists, but none was found in the résumé text.
- 100%: every recognized job skill in the available job text was found in the résumé text.

This is a text-coverage measure. It does not assess depth, proficiency, recency, seniority, context, required versus preferred wording, or professional use.

## Advisory ranking score

When evidence exists, the helper combines:

| Dimension | Weight |
| --- | ---: |
| Skill coverage | 65% |
| Target-role title overlap | 20% |
| Preferred location | 10% |
| Preferred work mode | 5% |

Only dimensions that can actually be evaluated are included. Weights are renormalized to total 100%, so missing data is not treated as zero. Role overlap is token overlap between user-confirmed target titles and the listing title. Location and work-mode checks are simple text comparisons, not commute or legal eligibility checks.

If no dimension can be scored, ranking score is null and the result has insufficient evidence.

## Evidence labels

- full: a full description field was supplied.
- partial: only a snippet or summary was supplied.
- limited: only title or other short metadata was available.

Never claim a full-description assessment for partial or limited evidence.

## Responsible use

The helper does not evaluate personal or protected characteristics. Do not use it to make employment decisions. A human should verify the original listing, qualifications, eligibility and current vacancy status.
