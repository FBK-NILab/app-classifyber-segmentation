import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from fix_tcks_json import fix_tcks_json


def write_tck(path, count):
    header = 'mrtrix tracks\ndatatype: Float32LE\n'
    if count is not None:
        header += 'count: {}\n'.format(count)
    header += 'file: . 0\nEND\n'
    with open(path, 'wb') as f:
        f.write(header.encode() + b'\x00' * 12)


def matlab_output(tmp_path, counts):
    """What the compiled MATLAB step writes: output/tcks/<name>.tck and a tcks.json
    whose filename entries point at <name>.json."""
    out = tmp_path / 'output'
    (out / 'tcks').mkdir(parents=True)
    entries = []
    for name, count in counts.items():
        write_tck(str(out / 'tcks' / (name + '.tck')), count)
        entries.append({'name': name, 'color': [0.1, 0.2, 0.3], 'filename': name + '.json'})
    (out / 'tcks.json').write_text(json.dumps(entries))
    return out


def test_rewrites_filename_and_adds_counts(tmp_path):
    out = matlab_output(tmp_path, {'Arc_L': 120, 'Arc_R': 98})
    fix_tcks_json(str(out))
    entries = json.loads((out / 'tcks.json').read_text())
    assert entries == [
        {'name': 'Arc_L', 'filename': 'Arc_L.tck', 'nfibers': 120, 'color': [0.1, 0.2, 0.3]},
        {'name': 'Arc_R', 'filename': 'Arc_R.tck', 'nfibers': 98, 'color': [0.1, 0.2, 0.3]},
    ]


def test_unknown_count_is_null(tmp_path):
    out = matlab_output(tmp_path, {'Arc_L': None})
    fix_tcks_json(str(out))
    assert json.loads((out / 'tcks.json').read_text())[0]['nfibers'] is None


def test_lists_every_bundle_even_without_matlab_json(tmp_path):
    out = matlab_output(tmp_path, {'Arc_L': 5, 'UF_L': 7})
    (out / 'tcks.json').unlink()
    fix_tcks_json(str(out))
    entries = json.loads((out / 'tcks.json').read_text())
    assert [(e['name'], e['filename'], e['nfibers']) for e in entries] == [
        ('Arc_L', 'Arc_L.tck', 5), ('UF_L', 'UF_L.tck', 7)]


def test_no_bundles_fails_and_writes_nothing(tmp_path):
    import pytest
    out = tmp_path / 'output'
    (out / 'tcks').mkdir(parents=True)
    with pytest.raises(SystemExit):
        fix_tcks_json(str(out))
    assert not (out / 'tcks.json').exists()
