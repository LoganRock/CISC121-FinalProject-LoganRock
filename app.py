"""Scoring and Merge Sort for the Scholarship Shortlist."""

from decimal import Decimal, InvalidOperation
from math import log


def _read_number(value, field, minimum, maximum=None, *, whole=False):
    """Validate one table cell or the shortlist size."""
    message = f"{field} must be a finite {'whole number' if whole else 'number'}"
    if maximum is None:
        message += f" of at least {minimum}."
    else:
        message += f" from {minimum} to {maximum}."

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


def merge_sort(applicants, on_step=None):
    """Return applicants in descending score order, preserving ties.

    The optional on_step callback receives split, compare, and place events.
    Group and placement snapshots are tuples of applicant records.
    """
    if len(applicants) <= 1:
        return applicants[:]

    # Divide into contiguous halves so the left half always came first.
    midpoint = len(applicants) // 2
    left, right = applicants[:midpoint], applicants[midpoint:]
    if on_step is not None:
        on_step({"kind": "split", "left": tuple(left), "right": tuple(right)})
    left = merge_sort(left, on_step)
    right = merge_sort(right, on_step)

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
                    "left": left_applicant,
                    "right": right_applicant,
                    "tied": tied,
                })
        else:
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
                "merged": tuple(merged),
                "tied": tied,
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
