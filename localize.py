#!/usr/bin/env python3
"""Build the Simplified Chinese variant of Codex Usage v0.1.21 using the matching APK.
Supply your own signing identity. No network or account access is required.
"""
from pathlib import Path
import argparse
import ast
from collections import Counter
from hashlib import sha256
import json
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

UPSTREAM = 'https://github.com/guberm/Codex-Usage-Android/releases/tag/v0.1.21'
APK_HASH = '98aef35ead9fadc56fc6fe26d7367c88a3925f62cc3c8edee3678872feb6b8ad'
TOOL_HASH = 'dbf930b076c6b9be08d57c449cacefc3bdd6b71ebd59b3066fc0e1f5b14f9423'
ORIGINAL = 'com.guberdev.codexusage'
APP_ID = 'app.local.codexusage.zh'
APP_NAME = 'Codex 额度'
VERSION = '0.1.21-zh.1'
RES = {
    'app_name': APP_NAME, 'tile_name': APP_NAME, 'widget_name': APP_NAME,
    'widget_description': '查看 Codex 和 Spark 的剩余额度，支持手动重置',
    'widget_empty_percent': '—', 'widget_logo_description': 'OpenAI Codex',
    'widget_no_resets': '0 次可用', 'widget_refresh': '刷新额度',
    'widget_remaining_label': 'Codex 剩余', 'widget_sign_in': '点按登录',
    'widget_spark_label': 'Spark', 'widget_spark_unavailable': '暂无数据',
    'widget_use_reset': '重置',
}

# Full string matches only. API fields, endpoint names, data and tokens are never translated.
TEXT = {
    'Codex Usage': APP_NAME,
    'Unofficial companion for OpenAI Codex': '非官方 Codex 用量助手 · 简体中文版',
    'OpenAI Codex usage gauge': 'Codex 额度指示图',
    'Current balance': '当前剩余额度',
    'No current balance': '暂无额度数据',
    'Resets —': '重置时间  —',
    'Resets ': '重置时间  ',
    'Updated ': '更新于 ',
    'Not updated yet': '尚未更新',
    'Daily': '每日', 'Weekly': '每周', 'Monthly': '每月', 'Limit': '当前',
    'not specified': '未提供',
    ' balance': '剩余额度',
    '-hour': '时',
    'Weekly balance': '每周剩余额度',
    'Weekly balance, ': '每周剩余额度，',
    '% remaining': '%',
    '% left · resets ': '% · 重置时间 ',
    'Credits: ': '点数余额  ',
    'Manual resets': '手动重置',
    '0 available': '0 次可用',
    'available reset': '次可用', 'available resets': '次可用',
    'A banked reset immediately refreshes the usage windows reported by OpenAI.':
        '每次重置可立即恢复 OpenAI 指定周期内的额度。',
    'Use reset': '重置额度',
    'Use one manual reset?': '确认使用 1 次重置机会？',
    'This immediately resets the usage windows reported by OpenAI and uses one banked reset. It cannot be undone.':
        '将消耗 1 次重置机会，立即恢复适用周期内的额度。此操作无法撤销。',
    'Using reset…': '正在重置…',
    'Sign in before using a reset': '请先登录再重置额度',
    'No manual reset is available': '暂无可用的重置次数',
    'No manual resets are available': '暂无可用的重置次数',
    'No usage window needs a reset': '当前各周期的额度均无需重置',
    'Reset applied to ': '已重置 ',
    ' usage windows. Refreshing…': ' 个周期的额度，正在刷新…',
    'Reset already applied. Refreshing…': '已完成重置，正在刷新…',
    'Could not use reset (HTTP ': '重置失败 (HTTP ',
    'Reset result is unknown. Tap Use reset to retry safely.': '暂时无法确认重置结果。可点按「重置额度」重试。',
    'Could not persist the reset request': '无法保存重置请求',
    'Unknown reset response': '无法识别重置结果',
    'Notification settings': '通知设置',
    'Allow promoted notifications to keep the current percentage in the status bar.':
        '允许实时通知后，即可在状态栏查看剩余百分比。',
    'Status bar percentage settings are unavailable': '当前无法打开状态栏百分比设置',
    'Enable % in status bar': '在状态栏显示剩余百分比',
    'Status bar percentage: enabled': '已开启状态栏百分比',
    'Codex Usage monitor': 'Codex 额度监控',
    'Persistent Codex Usage status': '在通知栏持续显示 Codex 剩余额度',
    'Codex Usage changes': 'Codex 额度变动',
    'Changes to the remaining Codex usage limit': '在 Codex 剩余额度变化时通知你',
    '% remaining (': '% 可用（', '%)': ' 个百分点）',
    '% remaining • resets ': '% 可用 · 重置时间 ',
    'Codex ': 'Codex 剩余 ', '% left · ': '% · ',
    'Waiting for the first check': '等待首次查询',
    'Spark: ': 'Spark  ', 'Spark unavailable': '暂无 Spark 数据',
    'Sign in with ChatGPT': '使用 ChatGPT 登录',
    'Sign-in required': '请先登录',
    'Complete sign-in in your browser': '请在浏览器中完成登录',
    'Codex device code': 'Codex 设备登录码',
    'One-time code:': '一次性登录码',
    'Copy code and open ChatGPT': '复制登录码并打开 ChatGPT',
    'Code copied': '已复制登录码',
    'Requesting sign-in code…': '正在获取登录码…',
    'The code expired. Try again.': '登录码已过期，请重新获取。',
    'Signed in. Refreshing usage…': '登录成功，正在刷新额度…',
    'Signed in with ChatGPT': '已通过 ChatGPT 登录',
    'Signed in with ': '当前账号  ',
    'Could not sign in': '登录失败',
    'Waiting for network… Authorization will resume automatically.': '正在等待网络连接，恢复后将自动继续授权。',
    'Your ChatGPT session expired. Sign in again.': 'ChatGPT 登录已过期，请重新登录。',
    'Sign out of Codex Usage?': '确认退出登录？',
    'OAuth tokens will be removed only from this phone.': '仅清除这台手机上本应用的登录凭证，不影响其他设备。',
    'Sign out': '退出登录', 'Signed out': '已退出登录', 'Cancel': '取消',
    'Refresh now': '立即刷新',
    'Refreshing…': '正在刷新…',
    'A refresh is already in progress': '正在刷新，请稍候',
    'Add Quick Settings tile': '添加快捷开关',
    'Add Home screen widget': '添加桌面小组件',
    'Tap to sign in': '点按登录',
    'Reset: ': '重置 ',
    'Codex • refresh…': 'Codex · 刷新中…',
    'Choose where to place the widget': '请选择小组件的摆放位置',
    "Add Codex Usage from your launcher's widget picker": '请在桌面小组件列表中添加「Codex 额度」',
    'Tile request result: ': '快捷开关添加结果代码：',
    'Drag the Codex Usage tile into active tiles': '请将「Codex 额度」拖到已启用的快捷开关区域',
    '% left': '%',
    '% remaining, resets ': '% 可用，重置时间 ',
    'Too many requests. Try again later.': '请求过于频繁，请稍后再试。',
    'Codex Usage is unavailable (HTTP ': '额度服务暂不可用 (HTTP ',
    'Codex Usage timed out': '查询额度超时',
    'Could not connect to Codex Usage': '无法连接到额度服务',
    'Could not read the Codex response': '无法读取 Codex 返回的数据',
    'Could not refresh Codex Usage': '刷新额度失败',
    'The Codex response does not contain a limit window': 'Codex 未返回额度周期',
    'The Codex response does not contain a primary limit': 'Codex 未返回主要额度信息',
    'The limit window does not contain used_percent': '缺少本周期的已用百分比（used_percent）',
    'Invalid OAuth token': 'OAuth 登录凭证无效',
    'OAuth response does not contain a refresh token': '授权结果中缺少刷新令牌',
    'OAuth token does not contain a ChatGPT workspace id': '登录凭证中缺少 ChatGPT 工作区 ID',
    'Unreachable': '出现意外错误',
}

# Restrict ambiguous literals by class and register in the exact version identified by APK_HASH.
# In particular, "reset" also occurs as an API value and a persisted key.
SPECIAL = {
    ('com/guberdev/codexusage/MainActivity.smali', 'v2', 'Use reset'): '确认重置',
    ('a/b.smali', 'v10', 'reset'): '次可用', ('a/b.smali', 'v10', 'resets'): '次可用',
    ('a/e.smali', 'v7', 'reset'): '次重置机会', ('a/e.smali', 'v7', 'resets'): '次重置机会',
    ('a/b.smali', 'v0', 'h'): ' 小时',
    ('a/b.smali', 'v0', ' '): '剩余 ',
    ('a/b.smali', 'v8', 'Spark unavailable'): '暂无数据',
    ('com/guberdev/codexusage/MainActivity.smali', 'v4', 'h'): '时',
    ('com/guberdev/codexusage/MainActivity.smali', 'v4', ', '): '，',
    ('com/guberdev/codexusage/MainActivity.smali', 'v8', ': '): '剩余 ',
    ('com/guberdev/codexusage/CodexUsageTileService.smali', 'v5', ', '): '，',
    ('com/guberdev/codexusage/CodexUsageTileService.smali', 'v4', 'Resets '): '重置 ',
}
LITERAL = re.compile(r'(?m)^([ \t]*const-string(?:/jumbo)? ([vp]\d+), )(".*")$')
DATE_LANG = 'Ljava/util/Locale;->ENGLISH:Ljava/util/Locale;'
ANDROID = 'http://schemas.android.com/apk/res/android'
ET.register_namespace('android', ANDROID)

def replace_one(path, a, b):
    s = path.read_text(encoding='utf8')
    if s.count(a) != 1:
        raise RuntimeError(f'Unexpected match count for {a!r} in {path}')
    path.write_text(s.replace(a, b), encoding='utf8')

def translate_code(folder):
    hits = Counter()
    def rewrite(match):
        prefix, reg, quoted = match.groups()
        val = ast.literal_eval(quoted)
        key = path, reg, val
        if key in SPECIAL:
            new = SPECIAL[key]
            hits[key] += 1
        elif val in TEXT:
            new = TEXT[val]
            hits[val] += 1
        elif val in (ORIGINAL+'.action.REFRESH_WIDGET', ORIGINAL+'.action.CONFIRM_RESET'):
            new = APP_ID + val[len(ORIGINAL):]
            hits['actions'] += 1
        else:
            return match[0]
        return prefix + json.dumps(new, ensure_ascii=True)
    for f in sorted(folder.rglob('*.smali')):
        path = f.relative_to(folder).as_posix()
        if not path.startswith(('a/', 'com/')):
            continue
        s = f.read_text(encoding='utf8')
        t = LITERAL.sub(rewrite, s)
        hits['date'] += t.count(DATE_LANG)
        t = t.replace(DATE_LANG, DATE_LANG.replace('ENGLISH', 'SIMPLIFIED_CHINESE'))
        if t != s:
            f.write_text(t, encoding='utf8')
    missing = (set(TEXT) | set(SPECIAL)) - hits.keys()
    repeated = {k: hits[k] for k in SPECIAL if hits[k] != 1}
    if missing or repeated or hits['date'] != 4 or hits['actions'] != 6:
        raise RuntimeError(f'Version mismatch: {missing=}, {repeated=}, {hits["date"]=}, {hits["actions"]=}')
    print('Translated', sum(hits[k] for k in (*TEXT, *SPECIAL)), 'literals and', hits['date'], 'date call sites.')

def widget_layout(res):
    layout = res/'layout/codex_usage_widget.xml'
    tree = ET.parse(layout)
    def attr(k):
        return '{'+ANDROID+'}'+k
    ids = {x.get(attr('id'), '/').split('/')[-1]:x for x in tree.iter()}
    def set_android(element, **values):
        for k, v in values.items():
            element.set(attr(k),v)
    def autosize(name, lo, hi, lines='1', **values):
        set_android(ids[name], textSize=f'{hi}sp', autoSizeTextType='uniform',
                    autoSizeMinTextSize=f'{lo}sp', autoSizeMaxTextSize=f'{hi}sp',
                    autoSizeStepGranularity='1sp', maxLines=lines, ellipsize='end', **values)
    set_android(ids['widget_root'], padding='10dp')
    autosize('widget_label', 10, 13, lines='2', letterSpacing='0.0')
    autosize('widget_percent', 16, 32, gravity='center_vertical', layout_height='44dp')
    spark_group, = (v for v in tree.iter('LinearLayout') if ids['widget_spark'] in v)
    set_android(spark_group,layout_width='0dp',layout_weight='1.0')
    autosize('widget_spark', 10, 12, lines='2',layout_width='match_parent', includeFontPadding='false')
    autosize('widget_secondary_balance', 10, 14, layout_width='match_parent', layout_marginTop='5dp')
    autosize('widget_reset', 10, 12, layout_width='match_parent', layout_marginTop='4dp')
    autosize('widget_manual_resets', 10, 13, lines='2', includeFontPadding='false')
    set_android(ids['widget_use_reset'], minWidth='54dp', paddingHorizontal='8dp')
    bottom, = (v for v in tree.iter('LinearLayout') if ids['widget_use_reset'] in v)
    set_android(bottom,layout_marginTop='6dp')
    tree.write(layout, encoding='utf-8',xml_declaration=True)
    replace_one(res/'xml/codex_usage_widget_info.xml', 'android:minWidth="110.0dp"', 'android:minWidth="136.0dp"')

def patch(folder):
    replace_one(folder/'AndroidManifest.xml',f'package="{ORIGINAL}"',f'package="{APP_ID}"')
    replace_one(folder/'apktool.yml', 'versionName: 0.1.21\n', 'versionName: '+VERSION+'\n')
    res = folder/'res'
    path = res/'values/strings.xml'
    tree = ET.parse(path)
    if {el.get('name') for el in tree.getroot()} != set(RES):
        raise RuntimeError('Unexpected string resource set')
    for el in tree.getroot():
        el.text = RES[el.get('name')]
    tree.write(path, encoding='utf-8', xml_declaration=True)
    widget_layout(res)
    for theme in ('values','values-night'):
        replace_one(res/theme/'styles.xml', '    </style>', '        <item name="android:textAllCaps">false</item>\n    </style>')
    translate_code(folder/'smali')
    (folder/'assets').mkdir(exist_ok=True)
    license_text = Path(__file__).with_name('LICENSE').read_text(encoding='utf8')
    (folder/'assets/NOTICE.txt').write_text('Codex Usage v0.1.21 · 简体中文适配版\n非官方构建，使用独立包名和签名。\n上游项目 '+UPSTREAM+'\n\n'+license_text,encoding='utf8')

def build():
    p = argparse.ArgumentParser()
    p.add_argument('apk', type=Path)
    p.add_argument('apktool', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--work', type=Path, help='Keep the patched project in a new directory')
    a = p.parse_args()
    for f, expected in ((a.apk,APK_HASH),(a.apktool,TOOL_HASH)):
        if sha256(f.read_bytes()).hexdigest()!=expected:
            raise ValueError(f'Unexpected SHA-256: {f}')
    if a.out.exists() or (a.work and a.work.exists()):
        raise FileExistsError('Choose new output paths')
    with tempfile.TemporaryDirectory() as temp:
        folder = a.work or Path(temp)/'patched'
        tool = ['java','-jar', str(a.apktool)]
        subprocess.run([*tool,'d','-o',str(folder),str(a.apk)],check=True)
        patch(folder)
        subprocess.run([*tool,'b',str(folder),'-o',str(a.out)],check=True)
        print('Unsigned APK:', a.out, sha256(a.out.read_bytes()).hexdigest())

if __name__ == '__main__':
    build()
