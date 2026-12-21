import json


def test_measure_files_the_result(run, bench, uv):
    assert run("measure", "uv-1", "S-1", "--as", "ada") == (0, "0.5")
    assert uv.heard == ["LOAD S-1", "READ"]
    (path,) = (bench / "results").iterdir()
    row = json.loads(path.read_text())
    assert (row["sample"], row["by"], row["value"]) == ("S-1", "ada", 0.5)
    assert run("status") == (0, "uv-1\tready")


def test_one_person_at_a_time(run, note, uv):
    note(holder="bo")
    assert run("measure", "uv-1", "S-1", "--as", "ada") == (1, "uv-1 is in use by bo")
    assert run("purge", "uv-1")[0] == 1
    assert uv.heard == []


def test_calibration_changes_the_factor(run, uv):
    uv.answers["READ"] = "OK 0.5"
    assert run("calibrate", "uv-1") == (0, "factor 1.1667")
    assert uv.heard[::2] == ["FILTER 1", "FILTER 2", "FILTER 3"]
    assert run("measure", "uv-1", "S-1", "--as", "ada") == (0, "0.5834")


def test_purge(run, uv):
    assert run("purge", "uv-1", "--seconds", "5") == (0, "")
    assert uv.heard == ["VALVE OPEN", "HOLD 5", "VALVE CLOSE"]


def test_rinse(run, uv):
    assert run("rinse", "uv-1") == (0, "")
    assert uv.heard == ["RINSE", "DRY"]
    assert run("status") == (0, "uv-1\tready")


def test_a_blocked_rinse_locks_the_instrument(run, uv):
    uv.answers["DRY"] = "ERR blocked"
    assert run("rinse", "uv-1") == (1, "uv-1: blocked")
    assert run("measure", "uv-1", "S-1", "--as", "ada")[0] == 1
    assert run("signoff", "uv-1", "--as", "bo") == (0, "cleared: solvent in the cell")
    assert run("measure", "uv-1", "S-1", "--as", "ada")[0] == 0


def test_unknown_instrument(run):
    assert run("calibrate", "uv-9") == (1, "no instrument uv-9")
