from scoring import evaluate_site, report_score


def test_report_score_weights():
    assert report_score(0, 0, 0) == 0
    assert report_score(1, 0, 0) == 40
    assert report_score(0, 1, 0) == 30
    assert report_score(0, 0, 1) == 30
    assert report_score(1, 1, 1) == 100


def test_disagree_when_gap_at_least_30():
    reading = {"reading_date": "2026-07-15", "score": 80}
    reports = [
        {"observed_date": "2026-07-14", "green_water": 0, "bad_smell": 0, "dead_fish": 0},
        {"observed_date": "2026-07-16", "green_water": 1, "bad_smell": 0, "dead_fish": 0},
    ]
    result = evaluate_site(reading, reports)
    assert result["status"] == "disagree"
    assert result["community_score"] == 20
    assert result["gap"] == 60
    assert result["report_count"] == 2


def test_agree_when_gap_below_30():
    reading = {"reading_date": "2026-07-15", "score": 85}
    reports = [
        {"observed_date": "2026-07-12", "green_water": 1, "bad_smell": 1, "dead_fish": 0},
        {"observed_date": "2026-07-18", "green_water": 1, "bad_smell": 1, "dead_fish": 1},
    ]
    result = evaluate_site(reading, reports)
    assert result["status"] == "agree"
    assert result["community_score"] == 85
    assert result["gap"] == 0


def test_too_few_reports_outside_window():
    reading = {"reading_date": "2026-07-15", "score": 30}
    reports = [
        {"observed_date": "2026-07-15", "green_water": 0, "bad_smell": 1, "dead_fish": 0},
        {"observed_date": "2026-05-01", "green_water": 1, "bad_smell": 1, "dead_fish": 1},
    ]
    result = evaluate_site(reading, reports)
    assert result["status"] == "insufficient"
    assert result["report_count"] == 1
    assert result["gap"] is None


def test_no_satellite_reading():
    reports = [
        {"observed_date": "2026-07-05", "green_water": 1, "bad_smell": 0, "dead_fish": 0},
        {"observed_date": "2026-07-15", "green_water": 1, "bad_smell": 1, "dead_fish": 0},
    ]
    result = evaluate_site(None, reports)
    assert result["status"] == "no_satellite"
    assert result["community_score"] == 55
    assert result["satellite_score"] is None
    assert result["gap"] is None


def report(day, green=0, smell=0, fish=0):
    return {"observed_date": day, "green_water": green, "bad_smell": smell, "dead_fish": fish}


def test_window_includes_day_14_but_not_day_15():
    reading = {"reading_date": "2026-07-15", "score": 50}
    edges = [report("2026-07-01"), report("2026-07-29")]
    outside = [report("2026-06-30"), report("2026-07-30")]
    assert evaluate_site(reading, edges + outside)["window_reports"] == edges


def test_gap_of_exactly_30_disagrees_and_29_agrees():
    reports = [report("2026-07-15", green=1), report("2026-07-15", green=1)]
    at_30 = evaluate_site({"reading_date": "2026-07-15", "score": 70}, reports)
    at_29 = evaluate_site({"reading_date": "2026-07-15", "score": 69}, reports)
    assert (at_30["gap"], at_30["status"]) == (30, "disagree")
    assert (at_29["gap"], at_29["status"]) == (29, "agree")


def test_gap_is_not_rounded_up_to_threshold():
    reading = {"reading_date": "2026-07-15", "score": 53}
    reports = [report("2026-07-15", green=1), report("2026-07-15", smell=1), report("2026-07-15")]
    result = evaluate_site(reading, reports)
    assert result["status"] == "agree"
    assert result["gap"] == 29.7


def test_no_satellite_ignores_reports_older_than_14_days():
    reports = [report("2026-07-15", green=1), report("2026-07-01"), report("2026-06-30", 1, 1, 1)]
    result = evaluate_site(None, reports)
    assert result["report_count"] == 2
    assert result["community_score"] == 20


def test_no_satellite_and_no_reports():
    result = evaluate_site(None, [])
    assert result["report_count"] == 0
    assert result["community_score"] is None
