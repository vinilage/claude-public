#!/usr/bin/env python3
"""Build web-app/index.html from yaml-samples/*/vars.json + YAML templates."""

import json
import os
import re
import sys
from pathlib import Path

SCRIPT_DIR  = Path(__file__).parent
YAML_SAMPLES = SCRIPT_DIR.parent / 'yaml-samples'
TEMPLATE    = SCRIPT_DIR / 'index.template.html'
OUTPUT      = SCRIPT_DIR / 'index.html'
PLACEHOLDER = '/*__VARIANTS_DATA__*/'


def extract_vars(yaml_content):
    return set(re.findall(r'\$\{([^}]+)\}', yaml_content))


def load_variant(folder):
    vars_path = folder / 'vars.json'
    if not vars_path.exists():
        return None

    with open(vars_path) as f:
        meta = json.load(f)

    snippets_dir = folder / 'code_snippets'
    templates = []
    all_yaml_vars = set()

    if snippets_dir.is_dir():
        for yaml_file in sorted(snippets_dir.glob('*.yaml')):
            content = yaml_file.read_text()
            templates.append({'file': yaml_file.name, 'raw': content})
            all_yaml_vars |= extract_vars(content)

    # Collect declared variable IDs
    declared_vars = set()
    for sec in meta.get('sections', []):
        for field in sec.get('fields', []):
            declared_vars.add(field['id'])

    undeclared = all_yaml_vars - declared_vars
    if undeclared:
        print(f'  WARNING [{meta["id"]}]: undeclared vars in YAMLs: {sorted(undeclared)}',
              file=sys.stderr)

    return {
        'id':        meta['id'],
        'label':     meta['label'],
        'docs_url':  meta.get('docs_url', ''),
        'sections':  meta['sections'],
        'templates': templates,
    }


def main():
    if not TEMPLATE.exists():
        print(f'ERROR: template not found: {TEMPLATE}', file=sys.stderr)
        sys.exit(1)

    variants = {}
    for folder in sorted(YAML_SAMPLES.iterdir()):
        if not folder.is_dir():
            continue
        variant = load_variant(folder)
        if variant is None:
            continue
        print(f'  Loaded: {variant["id"]}  ({len(variant["templates"])} templates)')
        variants[variant['id']] = variant

    if not variants:
        print('ERROR: no variants found!', file=sys.stderr)
        sys.exit(1)

    template_content = TEMPLATE.read_text()
    if PLACEHOLDER not in template_content:
        print(f'ERROR: placeholder {PLACEHOLDER!r} not found in template', file=sys.stderr)
        sys.exit(1)

    data_json = json.dumps(variants, indent=2, ensure_ascii=False)
    output_content = template_content.replace(PLACEHOLDER, data_json, 1)
    OUTPUT.write_text(output_content)
    print(f'\n  Wrote {OUTPUT.name}  ({len(output_content):,} bytes, {len(variants)} variants)')


if __name__ == '__main__':
    main()
