"""A one-page backspace on a synthetic, single-data-set print stream."""


def replay(completed: int, linect: int, skips_after: tuple[int, ...]) -> range:
    """Return one-based record numbers to print again after an interruption.

    Each record takes one line. Interrupt inside a page, before the next skip.
    Explicit skips identify records after which the program advanced the form.
    """
    if completed < 1 or linect < 0:
        raise ValueError("need at least one printed record and nonnegative LINECT")
    if any(skip < 1 or skip >= completed for skip in skips_after):
        raise ValueError("program skips must precede the interruption record")

    if linect == 0:
        boundary = 0
    elif skips_after:
        boundary = max(skips_after)
        if completed - boundary > linect:
            raise ValueError("mixed program and automatic overflow is outside this model")
    else:
        # The next automatic skip precedes the first record beyond the limit.
        boundary = ((completed - 1) // linect) * linect
    return range(boundary + 1, completed + 1)


if __name__ == "__main__":
    completed = 10
    print(f"Interrupt after record {completed} of 12. One record per line.")
    for limit, skips in [(6, (4, 8)), (0, (4, 8)), (6, ())]:
        repeated = replay(completed, limit, skips)
        print(f"LINECT={limit}  program skips after {str(skips):7}  "
              f"resume at {repeated.start:2}  repeat {len(repeated):2} records")
