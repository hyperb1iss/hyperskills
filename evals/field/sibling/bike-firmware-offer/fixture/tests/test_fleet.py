def test_outdated_lists_unsupported_units(run):
    assert run("outdated") == ["cargo\tWF-4\t1.5.1"]


def test_notes_leave_out_the_first_and_the_betas(run):
    assert run("notes", "--after", "1.6.4", "--upto", "1.9.0") == [
        "1.8.2  Battery life.",
        "1.7.0  Turn arrows.",
    ]


def test_prune_keeps_the_latest(run, data):
    assert run("prune", "--keep", "2") == ["deleted display-1.6.4.bin", "deleted display-1.7.0.bin"]
    assert len(list((data / "images").iterdir())) == 2


def test_prune_with_little_to_do(run):
    assert run("prune", "--keep", "10") == []


def test_unsigned_follows_the_vendor_numbers(run):
    assert run("unsigned") == ["WF-1\tbootloader 1.1", "WF-3\tbootloader 1.15"]
