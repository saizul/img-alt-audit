import json

from img_alt_audit.cli import main


def test_dir_scan(tmp_path, capsys):
    (tmp_path / "sub").mkdir()
    (tmp_path / "a.html").write_text('<img src="a.jpg" alt="Dhaka skyline at night">')
    (tmp_path / "sub" / "b.htm").write_text('<img src="b.jpg">')
    (tmp_path / "c.txt").write_text('<img src="c.jpg">')
    assert main([str(tmp_path)]) == 1
    out = capsys.readouterr().out
    assert "2 file(s), 2 image(s), 1 error(s)" in out


def test_ignore_and_strict(tmp_path):
    f = tmp_path / "a.html"
    f.write_text('<img src="a.jpg" alt="logo">')
    assert main([str(f)]) == 0
    assert main([str(f), "--strict"]) == 1
    assert main([str(f), "--strict", "--ignore", "generic-alt"]) == 0


def test_json(tmp_path, capsys):
    f = tmp_path / "a.html"
    f.write_text('<img src="a.jpg">')
    assert main([str(f), "--json"]) == 1
    assert json.loads(capsys.readouterr().out)[str(f)]["errors"] == 1


def test_missing_file():
    assert main(["/nonexistent/file.html"]) == 2
