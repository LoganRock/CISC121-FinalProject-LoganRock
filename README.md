# CISC121-FinalProject-LoganRock

## Chosen Problem

Problem 3, **Scholarship Shortlist**, ranks a small list of fictional applicants using a final score calculated from each applicant's GPA, volunteer hours, and essay score. The app will show the full ranking from highest to lowest score and display the top N applicants separately.

## Chosen Algorithm

**Merge Sort** fits because applicants can arrive in any order, and each merge compares the highest-scoring remaining applicant from each of two sorted groups. These comparisons are easy to follow on screen. When scores tie, the merge takes the applicant from the left group first, preserving original input order. If a tie crosses the shortlist cutoff, that same rule determines who appears in the top N.

### Scoring and input checks

Each record will have a nonblank name, a finite GPA from 0 to 4.3, a nonnegative whole number of volunteer hours, and a finite essay score from 0 to 100. The demo will use a 100-point scale with up to 50 points for GPA, 20 for volunteering, and 30 for the essay:

`final score = 50 × (GPA / 4.3) + 20 × (volunteer hours capped at 100 / 100) + 30 × (essay score / 100)`

The weights give GPA the largest share while recognizing the essay and volunteering. The 100-hour cap limits volunteering to its assigned share. The app will round final scores to two decimal places before ranking so the displayed scores match the values used for comparisons.

Merge Sort accepts applicants in any initial order. The app will check for at least one complete applicant record, validate each field before calculating scores, and require N to be a whole number from 1 through the number of valid applicants. Invalid input will produce a message identifying the field to correct. The ranking will use a hand-written Merge Sort.

### What users will see

- **Split** — Outlines show the two groups being separated.
- **Compare** — Two applicant rows are highlighted, one from each group. Their final scores stay visible.
- **Place** — The selected applicant is highlighted as the row moves into the next position in the merged group. When scores tie, a caption explains why the left row moves first.
- **Complete** — The app shows the full ranking and highlights the top N rows, which also appear in a separate shortlist.

## AI Acknowledgment

ChatGPT assisted with drafting the Step 1 README, including the algorithm rationale, scoring rules, input checks, and simulation plan.
