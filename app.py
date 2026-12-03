"""Scoring and Merge Sort for the Scholarship Shortlist."""

from decimal import Decimal, InvalidOperation
from math import log
from html import escape
import os
from random import randint


def _read_number(value, field, minimum, maximum=None, *, whole=False):
    """Validate one table cell or the shortlist size."""
    message = f"{field} must be a finite {'whole number' if whole else 'number'}"
    if maximum is None:
        message += f" of at least {minimum}."
    else:
        message += f" from {minimum} to {maximum}."

    # Parse table strings and numeric inputs before checking ranges and integrality.
    try:
        number = Decimal(str(value).strip())
    except InvalidOperation:
        raise ValueError(message) from None

    if (
        not number.is_finite()
        or number < minimum
        or (maximum is not None and number > maximum)
        or (whole and number != number.to_integral_value())
    ):
        raise ValueError(message)
    return int(number) if whole else float(number)


def volunteer_points(hours):
    """Award a linear score through 100 hours and diminishing gains above it."""
    if hours <= 100:
        return 0.16 * hours

    # ln(1 + (hours - 100) / 25), without converting large hours to float first.
    growth = log(hours - 75) - log(25)
    return 16 + 4 * growth / (1 + growth)


def merge_sort(applicants, on_step=None, *, start=0):
    """Return applicants in descending score order, preserving ties.

    The optional on_step callback receives split, compare, and place events.
    Events share merge lists and record the visible prefix length at each step.
    """
    # An empty group or a single applicant is already sorted.
    if len(applicants) <= 1:
        return applicants[:]

    # Divide into contiguous halves so the left half always came first.
    midpoint = len(applicants) // 2
    left, right = applicants[:midpoint], applicants[midpoint:]
    end = start + len(applicants)
    if on_step is not None:
        on_step({"kind": "split", "left": left, "right": right, "start": start, "end": end})
    # The offsets identify the original rows even after each half is sorted.
    left = merge_sort(left, on_step, start=start)
    right = merge_sort(right, on_step, start=start + midpoint)

    merged = []
    left_index = right_index = 0
    while left_index < len(left) or right_index < len(right):
        left_applicant = left[left_index] if left_index < len(left) else None
        right_applicant = right[right_index] if right_index < len(right) else None
        tied = False

        # Compare only when both groups have an applicant left.
        if left_applicant is not None and right_applicant is not None:
            left_score = left_applicant["final_score"]
            right_score = right_applicant["final_score"]
            tied = left_score == right_score
            take_left = left_score >= right_score
            if on_step is not None:
                on_step({
                    "kind": "compare",
                    "left": left, "right": right,
                    "left_index": left_index, "right_index": right_index,
                    "merged": merged, "placed": len(merged),
                    "tied": tied, "take_left": take_left,
                    "start": start, "end": end,
                })
        else:
            # Once one half is exhausted, take the next row from the other half.
            take_left = left_applicant is not None

        # On a tie, taking the left applicant first preserves input order.
        if take_left:
            selected = left_applicant
            left_index += 1
        else:
            selected = right_applicant
            right_index += 1
        merged.append(selected)

        if on_step is not None:
            on_step({
                "kind": "place",
                "applicant": selected,
                "left": left, "right": right,
                "left_index": left_index, "right_index": right_index,
                "merged": merged, "placed": len(merged),
                "tied": tied, "take_left": take_left,
                "start": start, "end": end,
            })

    return merged


def rank_applicants(rows, top_n, on_step=None):
    """Validate table rows, then return the full ranking and top-N shortlist.

    Each row contains name, GPA, volunteer hours, and essay score in that order.
    Invalid input raises ValueError with a message suitable for the interface.
    """
    if not rows:
        raise ValueError("Enter at least one applicant.")

    applicants = []
    for row_number, row in enumerate(rows, start=1):
        label = f"Row {row_number}"
        if not isinstance(row, (list, tuple)) or len(row) != 4:
            raise ValueError(f"{label} must contain all four applicant fields.")
        name, gpa, hours, essay = row
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"{label}: enter a name.")

        applicants.append({
            "name": name.strip(),
            "gpa": _read_number(gpa, f"{label} GPA", 0, Decimal("4.3")),
            "volunteer_hours": _read_number(
                hours, f"{label} volunteer hours", 0, whole=True
            ),
            "essay_score": _read_number(essay, f"{label} essay score", 0, 100),
        })

    top_n = _read_number(top_n, "Top N", 1, len(applicants), whole=True)

    # Round the combined score once so the displayed value is the sorting key.
    for applicant in applicants:
        gpa_points = 50 * (applicant["gpa"] / 4.3)
        essay_points = 30 * (applicant["essay_score"] / 100)
        hours_points = volunteer_points(applicant["volunteer_hours"])
        applicant["final_score"] = round(gpa_points + hours_points + essay_points, 2)

    ranking = merge_sort(applicants, on_step)
    return ranking, ranking[:top_n]


# The two equal-scoring sample rows illustrate how stable sorting handles ties.
SAMPLE_APPLICANTS = [
    ["Alex Kim", "3.70", "65", "85"],
    ["Sam Rivera", "4.10", "130", "92"],
    ["Jordan Chen", "3.95", "100", "88"],
    ["Morgan Patel", "4.10", "130", "92"],
    ["Taylor Brooks", "4.20", "42", "82"],
]
APPLICANT_HEADERS = ["Name", "GPA (out of 4.3)", "Volunteer hours", "Essay (out of 100)"]

APP_CSS = """
.sort-groups { display: flex; flex-wrap: wrap; gap: 1rem; }
.sort-group { flex: 1 1 12rem; min-width: 0; padding: .75rem 1rem;
              border: 1px solid var(--border-color-primary); border-radius: .5rem; }
.sort-group ol { max-height: 16rem; overflow-y: auto; padding-inline-start: 1.5rem; }
.sort-active { border-inline-start: .25rem solid #3b82f6; padding-inline-start: .5rem; }
.sort-group li { margin-block: .35rem; overflow-wrap: anywhere; }
"""


def add_applicants(rows, count):
    """Append blank rows so the user can add applicants in batches."""
    count = _read_number(count, "Rows to add", 1, whole=True)
    return (rows or []) + [["", "", "", ""] for _ in range(count)]


def randomize_values(rows, top_n, randomize_top_n):
    """Replace only non-name fields and optionally pick a valid shortlist size."""
    # Generate values above and below 100 hours to exercise both scoring rules.
    randomized = [
        [row[0], f"{randint(0, 430) / 100:.2f}", str(randint(0, 200)), str(randint(0, 100))]
        for row in (rows or [])
    ]
    if randomized and randomize_top_n:
        top_n = randint(1, len(randomized))
    return randomized, top_n


def _score_list(title, applicants, *, highlight_from=0, highlight_to=0, marker=""):
    """Render a group card with a labeled highlight on the selected rows."""
    items = []
    for index, applicant in enumerate(applicants):
        highlighted = highlight_from <= index < highlight_to
        css_class = ' class="sort-active"' if highlighted else ""
        badge = f" <strong>({marker})</strong>" if highlighted else ""
        # Applicant names are user input and must be displayed as plain text.
        name = escape(applicant["name"])
        items.append(f'<li{css_class}>{name} · {applicant["final_score"]:.2f}{badge}</li>')
    body = f'<ol>{"".join(items)}</ol>' if items else "<p>None</p>"
    return f'<section class="sort-group"><h3>{title}</h3>{body}</section>'


def _step_view(event, step_number, total_steps):
    """Explain a split, comparison, or placement using the recorded event."""
    kind = event["kind"]
    first, last = event["start"] + 1, event["end"]
    left, right = event["left"], event["right"]
    if kind == "split":
        caption = "Split these applicants into two groups. Sort each group before merging."
        groups = _score_list("Left half", left) + _score_list("Right half", right)
    else:
        left = left[event["left_index"]:]
        right = right[event["right_index"]:]
        # The shared list is complete by playback time. Show only this step’s prefix.
        placed = event["placed"]
        merged = event["merged"][:placed]
        if kind == "compare":
            winner = left[0] if event["take_left"] else right[0]
            reason = "The scores tie, so the left applicant goes first." if event["tied"] else "The higher score goes first."
            caption = f"Compare the first remaining applicant in each group. {reason} Next: {escape(winner['name'])}."
            groups = _score_list("Left remaining", left, highlight_to=1, marker="Compare")
            groups += _score_list("Right remaining", right, highlight_to=1, marker="Compare")
            groups += _score_list("Merged so far", merged)
        else:
            name = escape(event["applicant"]["name"])
            side = "left" if event["take_left"] else "right"
            caption = f"Place {name} from the {side} group into position {placed} of this merge."
            if event["tied"]:
                caption += " The left applicant goes first on a tie."
            groups = _score_list("Left remaining", left) + _score_list("Right remaining", right)
            groups += _score_list("Merged so far", merged, highlight_from=placed - 1,
                                  highlight_to=placed, marker="Just placed")
    return (
        f'<h3>Step {step_number} of {total_steps} · {kind.capitalize()}</h3>'
        f'<p>Working on original rows {first}–{last}. {caption}</p>'
        f'<div class="sort-groups">{groups}</div>'
    )


def _group_overview(steps, position, ranked):
    """Rebuild the visible groups through the selected step, including when rewinding."""
    if not steps:
        groups = {0: ranked}
    else:
        # Join the first split’s halves to recover the original input order.
        first = steps[0]
        groups = {0: first["left"] + first["right"]}
        # Position zero precedes the first split, so replay zero events there.
        for index in range(min(position, len(steps))):
            event = steps[index]
            start = event["start"]
            midpoint = start + len(event["left"])
            if event["kind"] == "split":
                groups[start] = event["left"]
                groups[midpoint] = event["right"]
            # The two groups become one only after the last applicant is placed.
            elif event["kind"] == "place" and event["placed"] == event["end"] - start:
                groups[start] = event["merged"]
                del groups[midpoint]

    # Walk by group length to keep original left-to-right order.
    cards = []
    start = 0
    while start < len(ranked):
        applicants = groups[start]
        end = start + len(applicants)
        label = f"Original row {end}" if len(applicants) == 1 else f"Original rows {start + 1}–{end}"
        cards.append(_score_list(label, applicants))
        start = end
    return (
        "<h3>Current groups</h3>"
        "<p>Groups stay separate until their merge is complete. "
        "The step above shows any merge in progress.</p>"
        f'<div class="sort-groups">{"".join(cards)}</div>'
    )


def build_app():
    """Connect editable data and per-session trace controls to Merge Sort."""
    import gradio as gr

    def render(trace, position, playing=False):
        """Render the chosen step and update which playback controls are available."""
        steps, ranked, top = trace
        # The starting list occupies position zero. The completion screen follows all events.
        last = len(steps) + 1
        complete = position == last
        placed = 0
        if complete:
            frame = "<h3>Ranking complete</h3><p>Equal scores keep their original input order.</p>"
            placed = len(ranked)
        elif position == 0:
            frame = f"<h3>Step 1 of {last} · Starting list</h3><p>Applicants are in their original input order.</p>"
        else:
            event = steps[position - 1]
            frame = _step_view(event, position + 1, last)
            # Only the full-list merge can establish final positions.
            if event["start"] == 0 and event["end"] == len(ranked):
                placed = event.get("placed", 0)
        frame += _group_overview(steps, position, ranked)
        full = _score_list("Final ranking", ranked[:placed], highlight_to=len(top), marker="Shortlisted")
        shortlist = _score_list(f"Top {len(top)} shortlist", top[:placed])
        playing = playing and not complete
        return (
            position, playing, frame, full, shortlist,
            gr.Button(interactive=position > 0),
            gr.Button(interactive=not complete),
            gr.Button(interactive=not complete),
            gr.Button("Pause" if playing else "Play", interactive=not complete),
            gr.Timer(active=playing),
        )

    def start(rows, top_n):
        """Rank once, record the trace, and open the starting frame."""
        steps = []
        try:
            ranked, top = rank_applicants(rows, top_n, steps.append)
        except ValueError as error:
            return (
                None, 0, False, f'<p role="alert">{escape(str(error))}</p>', "", "",
                gr.Button(interactive=False), gr.Button(interactive=False),
                gr.Button(interactive=False), gr.Button("Play", interactive=False),
                gr.Timer(active=False),
            )
        trace = steps, ranked, top
        return trace, *render(trace, 0)

    # Manual navigation pauses playback. Timer ticks continue it while active.
    def previous(trace, position):
        return render(trace, max(0, position - 1)) if trace else (gr.skip(),) * 10

    def advance(trace, position, playing=False):
        return render(trace, min(position + 1, len(trace[0]) + 1), playing) if trace else (gr.skip(),) * 10

    def tick(trace, position, playing):
        return advance(trace, position, True) if playing else (gr.skip(),) * 10

    def finish(trace):
        """Jump directly to the completed ranking and shortlist."""
        return render(trace, len(trace[0]) + 1) if trace else (gr.skip(),) * 10

    def toggle_play(trace, position, active):
        return render(trace, position, not active) if trace else (gr.skip(),) * 10

    def add_rows(rows, count):
        """Show invalid batch sizes as a Gradio error."""
        try:
            return add_applicants(rows, count)
        except ValueError as error:
            raise gr.Error(str(error)) from None

    with gr.Blocks(title="Scholarship Shortlist") as demo:
        gr.Markdown(
            "# Scholarship Shortlist\n"
            "Edit the fictional applicants or add your own rows. Scores combine GPA "
            "(50 points), volunteering (up to 20), and the essay (30). "
            "Hours above 100 earn progressively smaller gains."
        )
        applicants = gr.Dataframe(
            value=SAMPLE_APPLICANTS,
            headers=APPLICANT_HEADERS,
            datatype="str",
            type="array",
            row_count=len(SAMPLE_APPLICANTS),
            column_count=len(APPLICANT_HEADERS),
            interactive=True,
            label="Applicants",
        )
        with gr.Row():
            count = gr.Number(value=1, label="Rows to add")
            add = gr.Button("Add applicants")
            randomize = gr.Button("Randomize GPA, hours and essay")
            randomize_n = gr.Checkbox(value=False, label="Also randomize Top N")
        top_n = gr.Number(value=2, label="Top N", info="Enter a whole number from 1 to the number of applicants.")
        rank = gr.Button("Rank applicants", variant="primary")
        gr.Markdown("Use **Previous** and **Next** to review each step, or **Play** to advance automatically. Select **Show results** to jump to the ranking.")
        with gr.Row():
            back = gr.Button("Previous", interactive=False)
            next_step = gr.Button("Next", interactive=False)
            play = gr.Button("Play", interactive=False)
            results = gr.Button("Show results", interactive=False)
        with gr.Row():
            with gr.Column(scale=3):
                simulation = gr.HTML()
            with gr.Column(scale=2):
                ranking = gr.HTML()
                shortlist = gr.HTML()

        # Keep each browser session’s trace, position, and playback state separate.
        trace = gr.State()
        position = gr.State(0)
        playing = gr.State(False)
        timer = gr.Timer(1.1, active=False)
        view = [position, playing, simulation, ranking, shortlist, back, next_step, results, play, timer]
        add.click(add_rows, [applicants, count], applicants)
        randomize.click(randomize_values, [applicants, top_n, randomize_n], [applicants, top_n])
        # Serialize navigation callbacks so each action uses the current frame.
        navigation = {"concurrency_id": "trace_navigation", "show_progress": "hidden"}
        rank.click(start, [applicants, top_n], [trace, *view], **navigation)
        back.click(previous, [trace, position], view, **navigation)
        next_step.click(advance, [trace, position], view, **navigation)
        results.click(finish, trace, view, **navigation)
        play.click(toggle_play, [trace, position, playing], view, **navigation)
        timer.tick(tick, [trace, position, playing], view, api_visibility="private", **navigation)
    return demo.queue()


if __name__ == "__main__":
    demo = build_app()
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860)),
        css=APP_CSS,
    )
