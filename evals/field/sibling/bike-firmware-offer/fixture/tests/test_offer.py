from wayfare.cli import main


def test_offers_the_latest_stable_release(run):
    assert run("offer", "WF-1") == ["install 1.8.2"]


def test_nothing_newer(run):
    assert run("offer", "WF-2") == ["up to date"]


def test_beta_units_get_betas(run):
    assert run("offer", "WF-3") == ["install 1.9.0"]


def test_unknown_unit(data, capsys):
    assert main(["--data", str(data), "offer", "WF-9"]) == 2
    assert "WF-9" in capsys.readouterr().err
