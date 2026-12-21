def test_board_shows_now_and_the_day(run):
    assert run("board") == ["Dairy\t4.3\t4.1 to 5.1", "Fruit\t6.2\t6.2 to 6.2"]


def test_defrost_lists_cold_coils(run):
    assert run("defrost") == ["Fruit\tcoil at 1.0"]


def test_nobody_on_battery(run):
    assert run("batteries") == []


def test_probes_beyond_the_tolerance(run):
    assert run("probes") == ["Fruit\tcs-02\toff by +0.9"]


def test_doors_count_past_the_hinges(run):
    assert run("doors") == ["Dairy\t50000\thinges due", "Fruit\t18833"]
