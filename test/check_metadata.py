"""Check the source manifest and project interface before submission."""
from pathlib import Path
import yaml

root = Path(__file__).resolve().parents[1]
info = yaml.safe_load((root / 'info.yaml').read_text())
project = info['project']
assert info['yaml_version'] == 6
assert project['tiles'] == '1x1'
assert project['clock_hz'] == 25_175_000
assert project['top_module'] == 'tt_um_bainiio_prism_vga'
assert set(info['pinout']) == {
    f'{bus}[{i}]' for bus in ('ui', 'uo', 'uio') for i in range(8)
}
assert [info['pinout'][f'uo[{i}]'] for i in range(8)] == [
    'R1', 'G1', 'B1', 'VSYNC', 'R0', 'G0', 'B0', 'HSYNC'
]
for source in project['source_files']:
    assert (root / 'src' / source).is_file(), source
print('Metadata, source manifest, clock, tile size and TinyVGA pin map: PASS')
