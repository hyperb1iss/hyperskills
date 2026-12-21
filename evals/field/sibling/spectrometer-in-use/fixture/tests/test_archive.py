import json
import zipfile


def add_result(bench, name, sample):
    (bench / "results").mkdir(exist_ok=True)
    row = {"instrument": "uv-1", "sample": sample, "by": "ada", "at": name[:10], "value": 0.4}
    (bench / "results" / f"{name}-{sample}.json").write_text(json.dumps(row))


def test_archive_packs_one_month(run, bench):
    add_result(bench, "2025-05-31T090000", "S-1")
    add_result(bench, "2025-06-02T100000", "S-2")
    add_result(bench, "2025-06-03T110000", "S-3")
    assert run("archive", "2025-06")[0] == 0
    with zipfile.ZipFile(bench / "archive" / "2025-06.zip") as pack:
        listing = pack.read("results.csv").decode().splitlines()
        assert len(pack.namelist()) == 3
    assert listing[1:] == ["2025-06-02,uv-1,S-2,ada,0.4", "2025-06-03,uv-1,S-3,ada,0.4"]


def test_two_runs_do_not_mix(run, bench):
    (bench / "archive").mkdir()
    (bench / "archive" / "RUNNING").touch()
    assert run("archive", "2025-06")[0] == 1
