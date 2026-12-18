from pathlib import Path
import runpy


def module():
    return runpy.run_path(str(Path(__file__).parents[2] / "roles/fail2ban/files/fail2ban-telemetry"))


def test_counters_and_missing_jail(monkeypatch):
    m = module()
    monkeypatch.setattr(m["shutil"], "which", lambda _: True)
    def status(*args):
        if not args:
            return "Jail list: sshd"
        return "Currently failed: 2\nTotal failed: 8\nCurrently banned: 1\nTotal banned: 3\nBanned IP list: 192.0.2.1"
    monkeypatch.setitem(m["collect"].__globals__, "status", status)
    lines = m["collect"]({"sshd", "web"})
    assert 'fail2ban_jail_up{jail="web"} 0' in lines
    assert 'fail2ban_banned_total{jail="sshd"} 3' in lines
    assert '192.0.2.1' not in str(lines)


def test_cursor_rotation_and_privacy(tmp_path, capsys):
    read = module()["events"]
    log, state = tmp_path / "events", tmp_path / "cursor"
    line = "2026-12-18 20:00:00,000 fail2ban.actions [12]: NOTICE [sshd] Ban "
    log.write_text(line + "192.0.2.2\n")
    read(log, state)
    with log.open("a") as f:
        f.write(line + "2001:db8::1\n" + line + "invalid\n")
    log.rename(tmp_path / "events.1")
    log.write_text(line + "192.0.2.1\n")
    read(log, state)
    read(log, state)
    assert capsys.readouterr().out.splitlines() == [
        "fail2ban_event jail=sshd action=Ban ip=2001:db8::1",
        "fail2ban_event jail=sshd action=Ban ip=192.0.2.1",
    ]
