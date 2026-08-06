from desktop_infra.settings import DesktopSettings, SettingsStore


def test_settings_round_trip(tmp_path) -> None:
    store = SettingsStore(tmp_path / "config" / "settings.json")
    expected = DesktopSettings(theme="dark", max_parallel_targets=8, operation_timeout_seconds=12.5)
    store.save(expected)
    assert store.load() == expected
