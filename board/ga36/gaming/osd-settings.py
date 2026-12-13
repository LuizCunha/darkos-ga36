"""Merge display settings without dropping per-device hotkeys."""
from pathlib import Path


def merge(config):
    template = Path(__file__).parent/'overlay/home/player/.config/retroarch/retroarch.cfg'
    settings = template.read_text().split('# GA36 OSD\n', 1)[1]
    keys = {s.split('=', 1)[0].strip() for s in settings.splitlines() if '=' in s}
    lines = [s for s in config.splitlines()
             if s.strip() != '# GA36 OSD' and s.split('=', 1)[0].strip() not in keys]
    return '\n'.join(lines).rstrip() + '\n# GA36 OSD\n' + settings
