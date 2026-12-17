#!/usr/bin/env python3
"""Rewrite output/tcks.json in the neuro/tcks format.

The compiled MATLAB step lists each bundle's file as <name>.json and gives no
streamline count. neuro/tcks expects one entry per file in tcks/:
{"name": "<name>", "filename": "<name>.tck", "nfibers": <count or null>}.
Other fields the MATLAB step wrote (such as color) are kept.
"""
import json
import os
import sys


def tck_count(path):
    """Streamline count from the MRtrix .tck header, or None if it has none."""
    with open(path, 'rb') as f:
        for line in f:
            line = line.decode('latin-1').strip()
            if line == 'END':
                break
            if line.startswith('count:'):
                try:
                    return int(line.split(':', 1)[1])
                except ValueError:
                    return None
    return None


def fix_tcks_json(output_dir):
    tcks_dir = os.path.join(output_dir, 'tcks')
    json_path = os.path.join(output_dir, 'tcks.json')
    extra = {}
    if os.path.exists(json_path):
        with open(json_path) as f:
            old = json.load(f)
        if isinstance(old, dict):  # jsonlab writes a single tract as an object
            old = [old]
        extra = {e['name']: e for e in old if isinstance(e, dict) and 'name' in e}

    entries = []
    for filename in sorted(os.listdir(tcks_dir)):
        if not filename.endswith('.tck'):
            continue
        name = filename[:-len('.tck')]
        entry = dict(extra.get(name, {}))
        entry.update({'name': name, 'filename': filename,
                      'nfibers': tck_count(os.path.join(tcks_dir, filename))})
        entries.append(entry)

    if not entries:
        sys.exit('no .tck files in ' + tcks_dir)

    with open(json_path, 'w') as f:
        json.dump(entries, f, indent=4)


if __name__ == '__main__':
    fix_tcks_json(sys.argv[1] if len(sys.argv) > 1 else 'output')
