# CISC121-FinalProject-LoganRock

## Chosen Problem

Problem 3, **Scholarship Shortlist**, ranks a small list of fictional applicants using a final score calculated from each applicant's GPA, volunteer hours, and essay score. The app will show the full ranking from highest to lowest score and display the top N applicants separately.

## Chosen Algorithm

**Merge Sort** fits because applicants can arrive in any order, and each merge compares the highest-scoring remaining applicant from each of two sorted groups. These comparisons are easy to follow on screen. When scores tie, the merge takes the applicant from the left group first, preserving original input order. If a tie crosses the shortlist cutoff, that same rule determines who appears in the top N.

### Scoring and input checks

Each record will have a nonblank name, a finite GPA from 0 to 4.3, a nonnegative whole number of volunteer hours, and a finite essay score from 0 to 100. The demo will use a 100-point scale with up to 50 points for GPA, 20 for volunteering, and 30 for the essay:

`final score = 50 × (GPA / 4.3) + volunteer points + 30 × (essay score / 100)`

For a nonnegative whole number of volunteer hours `h`:

- **Through 100 hours** — `volunteer points = 0.16 × h`.
- **Above 100 hours** — Set `L = ln(1 + (h − 100) / 25)`, then calculate `volunteer points = 16 + 4 × L / (1 + L)`.

The first 100 hours earn up to 16 points. Each additional hour earns a smaller increment, and the points approach 20 as hours increase. Here `ln` is the natural logarithm. For example, 100, 125, and 200 hours earn about 16.00, 17.64, and 18.47 volunteer points, respectively.

The app will round only the final score to two decimal places before ranking. Small differences in volunteer points may therefore produce a tie in the rounded final score.

Merge Sort accepts applicants in any initial order. The app will check for at least one complete applicant record, validate each field before calculating scores, and require N to be a whole number from 1 through the number of valid applicants. Invalid input will produce a message identifying the field to correct. The ranking will use a hand-written Merge Sort.

### What users will see

- **Split** — Outlines show the two groups being separated.
- **Compare** — Two applicant rows are highlighted, one from each group. Their final scores stay visible.
- **Place** — The selected applicant is highlighted as the row moves into the next position in the merged group. When scores tie, a caption explains why the left row moves first.
- **Complete** — The app shows the full ranking and highlights the top N rows, which also appear in a separate shortlist.

## Problem Breakdown & Computational Thinking

- **Decomposition.** Validate the applicant rows and shortlist size, then calculate each rounded final score once. Split the list into left and right halves until each group has one applicant. Merge the groups in descending score order, append the remaining rows when one group runs out, and take the first N rows from the finished ranking.
- **Pattern recognition.** Every merge repeats the same comparison. Look at the first remaining applicant in each group, place the one with the higher score in the merged group, and advance in that applicant's group. On a tie, take the left applicant first. Each merged group is ready to serve as one half of the next merge.
- **Abstraction.** Show applicant names, final scores, group boundaries, the two rows being compared, and the row being placed. Brief captions explain each action, including ties. Keep recursion depth and internal list indices out of the animation. The original applicant fields stay available in the input table.
- **Algorithm design.** The Gradio interface will provide an editable applicant table, a numeric Top N field, and a **Rank applicants** button. Python will store rows as a list of dictionaries with a string name, numeric GPA and essay score, integer volunteer hours, and a numeric final score added after validation. N will be an integer. If validation fails, Gradio will identify the field to correct. With valid inputs, it will play the split, compare, and place steps, then show the full ranking and a separate shortlist.

```mermaid
flowchart TD
    S(["Start"]) --> A[/"Enter applicant rows and Top N"/]
    A --> B{"Inputs valid?"}
    B -->|No| C[/"Show field-specific error"/]
    C --> A
    B -->|Yes| D["Calculate rounded final scores"]

    subgraph MS["Merge Sort"]
        Q{"One applicant?"}
        Q -->|No| E["Split into left and right halves"]
        E --> L[["Sort left half recursively"]]
        E --> R[["Sort right half recursively"]]
        J@{ shape: flip-tri, label: "Merge" }
        L --> J
        R --> J
        J --> F["Compare and place applicants in descending score order"]
        Q -->|Yes| P["Return ranked group"]
        F --> P
    end

    D --> Q
    P --> H[/"Show full ranking and Top N shortlist"/]
    H --> T(["End"])
```

Rounded terminators mark Start and End. Parallelograms show input and output, rectangles show processing steps, and diamonds show decisions. Double-sided rectangles call Merge Sort again on each half. The inverted merge triangle marks where the two sorted halves meet. The next rectangle shows the comparison and placement operation, which takes the left applicant first on ties.

### Python implementation

`rank_applicants(rows, top_n)` in `app.py` validates applicant table values and returns the full ranking and shortlist. Its optional `on_step` callback receives split, compare, and place events for the Gradio animation. Invalid input raises a `ValueError` with a field-specific message.

### Run locally

On macOS, open this repository in GitHub while signed in, select **Code → Download ZIP**, and unzip it. This setup uses Terminal only to install dependencies and run the app.

Use Python 3.12 for this setup. If `python3.12 --version` reports that the command is missing, install it using the macOS universal2 installer from the [Python 3.12.10 release page](https://www.python.org/downloads/release/python-31210/), then reopen Terminal.

If you extracted the ZIP to Downloads, run the commands below. If you extracted it elsewhere, type `cd ` in Terminal, drag the extracted folder into the window, and press Return.

```sh
cd ~/Downloads/CISC121-FinalProject-LoganRock-main &&
python3.12 -m venv .venv312 &&
.venv312/bin/python -m pip install --upgrade pip &&
.venv312/bin/python -m pip install -r requirements.txt &&
.venv312/bin/python app.py
```

The app was verified with Python 3.12.14. The `.venv312` environment keeps this setup separate from a virtual environment created with another version of Python.

Open the local URL shown in the terminal. Edit the fictional sample applicants or add your own rows, choose a whole-number Top N, and click **Rank applicants**. Leave **Animate Merge Sort** checked to watch the split, compare, and place steps. Clear it to go straight to the full ranking and shortlist.

## AI Acknowledgment

ChatGPT assisted with drafting the Step 1 README, including the algorithm rationale, scoring rules, input checks, and simulation plan. ChatGPT also assisted with the Step 2 computational thinking plan, flowchart, and revised volunteer scoring formula. ChatGPT assisted with the Step 3 Python implementation and its initial verification. ChatGPT also assisted with the Step 4 Gradio interface and its verification.
