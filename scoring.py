from datetime import date, timedelta

WINDOW_DAYS = 14
MIN_REPORTS = 2
DISAGREE_GAP = 30


def report_score(green_water, bad_smell, dead_fish):
    return (
        (40 if green_water else 0)
        + (30 if bad_smell else 0)
        + (30 if dead_fish else 0)
    )


def reports_between(reports, start, end):
    return [
        r for r in reports if start <= date.fromisoformat(r["observed_date"]) <= end
    ]


def average_score(reports):
    return sum(
        report_score(r["green_water"], r["bad_smell"], r["dead_fish"]) for r in reports
    ) / len(reports)


def for_display(value):
    """Round to one decimal place, dropping a trailing .0"""
    rounded = round(value, 1)
    return int(rounded) if rounded == int(rounded) else rounded


def evaluate_site(latest_reading, reports):
    window = timedelta(days=WINDOW_DAYS)

    if not latest_reading:
        # No reading to anchor to, so use the days leading up to the latest report
        window_reports = []
        if reports:
            latest = max(date.fromisoformat(r["observed_date"]) for r in reports)
            window_reports = reports_between(reports, latest - window, latest)
        return {
            "status": "no_satellite",
            "label": "No satellite reading",
            "satellite_score": None,
            "community_score": (
                for_display(average_score(window_reports)) if window_reports else None
            ),
            "report_count": len(window_reports),
            "gap": None,
            "window_reports": window_reports,
        }

    satellite_score = latest_reading["score"]
    reading_date = date.fromisoformat(latest_reading["reading_date"])
    window_reports = reports_between(
        reports, reading_date - window, reading_date + window
    )

    if len(window_reports) < MIN_REPORTS:
        return {
            "status": "insufficient",
            "label": "Too few reports to judge",
            "satellite_score": satellite_score,
            "community_score": None,
            "report_count": len(window_reports),
            "gap": None,
            "window_reports": window_reports,
        }

    # Compare the exact average; rounding first could push a gap over the threshold
    community_score = average_score(window_reports)
    gap = abs(satellite_score - community_score)
    disagree = gap >= DISAGREE_GAP

    return {
        "status": "disagree" if disagree else "agree",
        "label": "Disagree" if disagree else "Agree",
        "satellite_score": satellite_score,
        "community_score": for_display(community_score),
        "report_count": len(window_reports),
        "gap": for_display(gap),
        "window_reports": window_reports,
    }
