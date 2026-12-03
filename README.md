# Scholarship Shortlist

CISC 121 Final Project · Problem 3 · [GitHub repository](https://github.com/LoganRock/CISC121-FinalProject-LoganRock)

## Chosen Problem

Problem 3, **Scholarship Shortlist**, ranks a small list of fictional applicants using a final score calculated from each applicant's GPA, volunteer hours, and essay score. The app shows the full ranking from highest to lowest score and displays the top N applicants separately.

## Chosen Algorithm

**Merge Sort** fits because applicants can arrive in any order, and each merge compares the highest-scoring remaining applicant from each of two sorted groups. These comparisons are easy to follow on screen. When scores tie, the merge takes the applicant from the left group first, preserving original input order. If a tie crosses the shortlist cutoff, that same rule determines who appears in the top N.

## Solving the Chosen Problem

### Scoring and input checks

Each record has a nonblank name, a finite GPA from 0 to 4.3, a nonnegative whole number of volunteer hours, and a finite essay score from 0 to 100. The app uses a 100-point scale with up to 50 points for GPA, 20 for volunteering, and 30 for the essay:

`final score = 50 × (GPA / 4.3) + volunteer points + 30 × (essay score / 100)`

For a nonnegative whole number of volunteer hours `h`:

- **Through 100 hours** — `volunteer points = 0.16 × h`.
- **Above 100 hours** — Set `L = ln(1 + (h − 100) / 25)`, then calculate `volunteer points = 16 + 4 × L / (1 + L)`.

The first 100 hours earn up to 16 points. Each additional hour earns a smaller increment, and the points approach 20 as hours increase. Here `ln` is the natural logarithm. For example, 100, 125, and 200 hours earn about 16.00, 17.64, and 18.47 volunteer points, respectively.

The app rounds only the final score to two decimal places before ranking. Small differences in volunteer points may therefore produce a tie in the rounded final score.

Merge Sort accepts applicants in any initial order. The app checks for at least one complete applicant record, validates each field before calculating scores, and requires N to be a whole number from 1 through the number of valid applicants. Invalid input produces a message identifying the field to correct. The ranking uses a hand-written Merge Sort.

## Graphical User Interface

- **Starting list** — Step 1 shows all applicants in their original input order.
- **Split** — Outlines show the two groups being separated.
- **Compare** — Two applicant rows are highlighted, one from each group. Their final scores stay visible.
- **Place** — The selected applicant is highlighted as the row moves into the next position in the merged group. When scores tie, a caption explains why the left row moves first.
- **Current groups** — Each step shows every group that exists at that point, including groups outside the active merge. A split creates two cards. A completed merge combines those cards into one.
- **Final ranking** — The ranking and shortlist start empty. Each placement in the full-list merge reveals one final rank and adds the applicant to the shortlist if that rank falls within Top N.

## Demo

The sample run ranks five fictional applicants. Sam Rivera and Morgan Patel tie at 93.04 and appear in that input order in the Top 2 shortlist.

![Completed Scholarship Shortlist sample run](docs/demo-ranking.jpg)

## Problem Breakdown & Computational Thinking

- **Decomposition.** Validate the applicant rows and shortlist size, then calculate each rounded final score once. Split the list into left and right halves until each group has one applicant. Merge the groups in descending score order, append the remaining rows when one group runs out, and take the first N rows from the finished ranking.
- **Pattern recognition.** Every merge repeats the same comparison. Look at the first remaining applicant in each group, place the one with the higher score in the merged group, and advance in that applicant's group. On a tie, take the left applicant first. Each merged group is ready to serve as one half of the next merge.
- **Abstraction.** Show applicant names, final scores, group boundaries, the two rows being compared, and the row being placed. Brief captions explain each action, including ties. Keep recursion depth and internal list indices out of the animation. The original applicant fields stay available in the input table.
- **Algorithm design.** The Gradio interface provides an editable applicant table, a numeric Top N field, and a **Rank applicants** button. Python stores rows as a list of dictionaries with a string name, numeric GPA and essay score, integer volunteer hours, and a numeric final score added after validation. N is an integer. If validation fails, Gradio identifies the field to correct. With valid inputs, Gradio opens the first numbered step. The user can move backward or forward, play the steps automatically, or jump to the full ranking and separate shortlist.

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

## Algorithm Implementation

`rank_applicants(rows, top_n)` in `app.py` validates applicant table values and returns the full ranking and shortlist. Its optional `on_step` callback receives split, compare, and place events for the Gradio animation. Invalid input raises a `ValueError` with a field-specific message.

The app implements `merge_sort` directly in Python using recursion, index-based comparisons, and list appends. It splits contiguous halves, compares the next available score from each sorted half, and advances the selected side. When one side runs out, it places the remaining applicants in order. Choosing the left side on equal scores makes the sort stable. See [app.py](app.py).

## Steps to Run Locally

Use Python 3.12 or newer. The app was tested on Python 3.12, 3.13, 3.14, and 3.15.2 with Gradio 6.32. Later Python releases depend on Gradio and its dependencies supporting them.

On macOS, open this repository in GitHub while signed in, select **Code → Download ZIP**, and unzip the latest copy into a fresh folder. Open Terminal in the extracted folder. You can type `cd ` in Terminal, drag the folder into the window, and press Return.

```sh
python3 --version &&
python3 -m venv .venv &&
.venv/bin/python -m pip install --upgrade pip &&
.venv/bin/python -m pip install --prefer-binary -r requirements.txt &&
.venv/bin/python app.py
```

If you already have a `.venv` created with another Python version, use a fresh extracted folder so the app uses your current interpreter.

The package dependency is listed in [requirements.txt](requirements.txt). Open the local URL shown in the terminal.

1. Edit the sample applicants, or enter **Rows to add** and click **Add applicants**. You can add rows in batches or repeat the action. Fill in a name for each new row.
2. To generate sample data, click **Randomize GPA, hours and essay**. It preserves names, row order, and row count. Select **Also randomize Top N** to include the shortlist size.
3. Choose a whole-number **Top N** and click **Rank applicants**. Use **Previous** and **Next** to review each numbered split, comparison, and placement. Each frame identifies the original rows involved. Merge frames show both remaining groups and the group built so far. **Current groups** tracks all divisions as you move forward or backward. **Final ranking** and the shortlist reveal only the entries placed so far in the final merge. A group with one applicant shows a single original row number.
4. Use **Play** and **Pause** for automatic playback, or **Show results** to jump directly to the full ranking and shortlist.

## Render Deployment

The course’s updated deployment instructions allow a live Render link in place of a Hugging Face link. The project is deployed as a Render web service. [Open the live Scholarship Shortlist app](https://scholarship-shortlist-loganrock.onrender.com).

| Render setting | Value |
| --- | --- |
| Repository | `LoganRock/CISC121-FinalProject-LoganRock` |
| Branch | `main` |
| Runtime | Python |
| Build command | `pip install -r requirements.txt` |
| Start command | `python app.py` |

The app listens on `0.0.0.0` and uses the `PORT` provided by Render, with port `7860` as its local default. For OnQ, submit the GitHub repository link and the verified live Render link.

## Testing and Verification

Tests ran on Python 3.12.14 using the application logic, the local Gradio API, and a headless Chromium browser.

| Case | Expected | Actual |
| --- | --- | --- |
| Five sample applicants, Top N = 2 | Descending scores. Sam stays ahead of Morgan on their tie. Both are shortlisted. | Sam 93.04, Morgan 93.04, Jordan 88.33, Taylor 80.16, Alex 78.92. Shortlist was Sam and Morgan. |
| Same applicants, Top N = 5 | Shortlist contains the entire ranking. | All five applicants were shortlisted. |
| One applicant with zero GPA, hours, and essay score | One result at 0.00 with Top N = 1. | One applicant ranked and shortlisted at 0.00. The starting frame used “Original row 1.” |
| Volunteer hours of 100, 125, and 200 | Volunteer points around 16.00, 17.64, and 18.47. | All three values matched to two decimal places. |
| Empty table, blank name, GPA above 4.3, negative or fractional hours, or nonfinite essay score | Reject the value and identify the affected field. | All six validation cases returned the expected field or empty-table message. |
| Top N = 2.5 or 6 for five applicants | Reject a fractional or out-of-range shortlist size. | Both produced Top N validation errors. |
| Add 50 rows and randomize values | Keep all 55 names and rows in order. Keep Top N when its checkbox is off, or choose a valid value when it is on. | All 55 rows were preserved and ranked. Both Top N settings behaved as expected. |
| Step through the sample run | Start with the unsplit list. Reveal final positions only during the final merge. Rewinding restores the earlier frame. | All 25 numbered Gradio frames passed, including backward navigation and single-row group labels. |
| Browser playback controls | Rank, Next, Previous, Play, Pause, and Show results operate from the page. | All six controls worked. Show results displayed all five ranks and the correct top two. |
| Compare Merge Sort with a reference | Match Python’s stable descending reference sort on exhaustive score lists of length 0 through 7, using three possible scores. | All 3,280 cases matched, including ties. The reference sort was used only in verification. |

## Author & Acknowledgment

**Author:** Logan Rock ([LoganRock](https://github.com/LoganRock)).

**Sources:** CISC 121 *Project Guidelines* (Fall 2026) for the project brief and rubric, [Gradio documentation](https://www.gradio.app/docs) for the Python interface, and [Mermaid flowchart documentation](https://mermaid.js.org/syntax/flowchart.html) for the diagram syntax. The supplied *Flowchart Symbol Cheat Sheet* guided the choice of symbols.

**AI assistance:** Used Level 4 assistance with ChatGPT to help plan the scoring rule, Merge Sort visualization, and flowchart. It also helped implement the Python and Gradio code, check Python compatibility, test the algorithm and interface, and draft the README.
