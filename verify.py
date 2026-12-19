#!/usr/bin/env python3
"""Compare two already decoded trees (original release and translated build)."""
from pathlib import Path
import ast
import sys
from collections import Counter
import xml.etree.ElementTree as ET
from localize import ORIGINAL, APP_ID, TEXT, SPECIAL, LITERAL, DATE_LANG, RES, VERSION

def require(ok, detail):
    if not ok:
        raise ValueError(detail)

def inspect(src, dst):
    classes = lambda root: {f.relative_to(root/'smali') for f in (root/'smali').rglob('*.smali')}
    require(classes(src) == classes(dst), 'DEX class set changed')
    orig = (src/'AndroidManifest.xml').read_text('utf8')
    edited = (dst/'AndroidManifest.xml').read_text('utf8')
    require(orig.replace(f'package="{ORIGINAL}"', f'package="{APP_ID}"') == edited, 'Manifest mismatch')
    version = (dst/'apktool.yml').read_text('utf8')
    for setting in ['minSdkVersion: 26','targetSdkVersion: 36','versionCode: 22','versionName: '+VERSION]:
        require(setting in version, setting)
    for path in ['values/public.xml','xml/network_security_config.xml','xml/data_extraction_rules.xml','xml/backup_rules.xml']:
        require((src/'res'/path).read_bytes() == (dst/'res'/path).read_bytes(), path)
    strings = {e.get('name'):e.text for e in ET.parse(dst/'res/values/strings.xml').getroot()}
    require(strings == RES, 'Resource translation mismatch')
    results = Counter()
    samples = set()
    for rel in classes(src):
        before, after = [(d/'smali'/rel).read_text('utf8').splitlines() for d in [src,dst]]
        require(len(before)==len(after),rel)
        for old,new in zip(before,after):
            if old == new:
                m = LITERAL.fullmatch(old)
                if m:
                    raw = ast.literal_eval(m[3])
                    if raw.startswith('https://'):
                        results['urls'] += 1
                    elif raw == 'reset':
                        results['machine_reset'] += 1
                    require(raw not in TEXT, (rel, raw))
                continue
            if DATE_LANG in old:
                require(old.replace(DATE_LANG,DATE_LANG.replace('ENGLISH','SIMPLIFIED_CHINESE')) == new, rel)
                results['dates'] += 1
                continue
            m,n = LITERAL.fullmatch(old), LITERAL.fullmatch(new)
            require(m and n and m[1] == n[1],(rel,old,new))
            english,chinese = ast.literal_eval(m[3]), ast.literal_eval(n[3])
            if english in {ORIGINAL+'.action.CONFIRM_RESET', ORIGINAL+'.action.REFRESH_WIDGET'}:
                require(chinese == english.replace(ORIGINAL,APP_ID),english)
                results['actions'] += 1
                continue
            key = rel.as_posix(), m[2], english
            require(SPECIAL.get(key, TEXT.get(english)) == chinese, (rel,old,new))
            results['ui_strings'] += 1
            samples.add(chinese)
    for key, target in dict(ui_strings=137,dates=4,actions=6,machine_reset=3).items():
        require(results[key] == target, (key, results[key]))
    for phrase in ['确认重置','重置额度','立即刷新','当前剩余额度','使用 ChatGPT 登录','重置时间  —','次可用',' 小时','每周剩余额度']:
        require(phrase in samples,phrase)
    print('Verified classes:',len(classes(dst)), 'resources:',len(strings))
    print('Checked:', dict(results))
    print('PASS: manifest, SDK levels, resource IDs, network rules, code changes and sample UI labels')

if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python3 verify.py original_dir translated_dir')
    inspect(Path(sys.argv[1]),Path(sys.argv[2]))
