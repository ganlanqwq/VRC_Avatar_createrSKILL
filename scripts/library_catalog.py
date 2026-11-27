"""VRChat 本地素材库：生成目录总览 + 检查每件素材是否齐全。

素材库结构：<根目录>\\<大类>\\<小类>\\<每件一个文件夹>（没有小类的大类，素材文件夹直接放在大类下面）。
每件的文件夹里应该有：本体（.zip / .unitypackage / .rar / .7z）、说明.txt、预览图（文件名以「预览图」开头）。

用法：
  python -I library_catalog.py <素材库根目录>                  # 只打印检查结果
  python -I library_catalog.py <素材库根目录> --write <输出文件> # 另外把目录总览写进文件（UTF-8 带 BOM）

不会改动、删除素材库里的任何文件；要覆盖库里的 _目录总览.txt，请先自己备份，再把 --write 指过去。
"""
import os
import sys
import datetime

PACKAGE_EXT = {'.zip', '.unitypackage', '.rar', '.7z'}
SKIP_PREFIX = ('_', '.')


def is_item_folder(path):
    """含有本体、说明.txt 或预览图的文件夹，视为一件素材。"""
    try:
        names = os.listdir(path)
    except OSError:
        return False
    for n in names:
        full = os.path.join(path, n)
        if os.path.isfile(full):
            if os.path.splitext(n)[1].lower() in PACKAGE_EXT or n == '说明.txt' or n.startswith('预览图'):
                return True
    return False


def scan(root):
    """返回 [(大类, 小类或 None, 素材文件夹名, 完整路径)]。"""
    items = []
    for big in sorted(os.listdir(root)):
        bp = os.path.join(root, big)
        if not os.path.isdir(bp) or big.startswith(SKIP_PREFIX):
            continue
        for mid in sorted(os.listdir(bp)):
            mp = os.path.join(bp, mid)
            if not os.path.isdir(mp) or mid.startswith(SKIP_PREFIX):
                continue
            if is_item_folder(mp):
                items.append((big, None, mid, mp))        # 没有小类
                continue
            for name in sorted(os.listdir(mp)):
                ip = os.path.join(mp, name)
                if os.path.isdir(ip) and not name.startswith(SKIP_PREFIX):
                    items.append((big, mid, name, ip))
    return items


def check(item_path):
    names = os.listdir(item_path)
    files = [n for n in names if os.path.isfile(os.path.join(item_path, n))]
    problems = []
    if not any(os.path.splitext(n)[1].lower() in PACKAGE_EXT for n in files):
        problems.append('没有本体压缩包')
    if '说明.txt' not in files:
        problems.append('没有说明.txt')
    if not any(n.startswith('预览图') for n in files):
        problems.append('没有预览图')
    return problems


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    root = sys.argv[1]
    out = None
    if '--write' in sys.argv:
        out = sys.argv[sys.argv.index('--write') + 1]
    items = scan(root)

    lines = ['VRChat 素材库 目录（%s 自动生成，共 %d 件）' % (datetime.date.today().isoformat(), len(items)), '']
    group = {}
    for big, mid, name, _ in items:
        group.setdefault((big, mid), []).append(name)
    for (big, mid), names in sorted(group.items(), key=lambda kv: (kv[0][0], kv[0][1] or '')):
        title = big if mid is None else '%s > %s' % (big, mid)
        lines.append('■ %s（%d 个）' % (title, len(names)))
        lines.extend('    ' + n for n in names)
        lines.append('')

    missing = []
    for big, mid, name, path in items:
        p = check(path)
        if p:
            missing.append('%s\\%s%s：%s' % (big, (mid + '\\') if mid else '', name, '、'.join(p)))

    print('共 %d 件，%d 件不齐全' % (len(items), len(missing)))
    for m in missing:
        print('  ' + m)
    if out:
        with open(out, 'w', encoding='utf-8-sig', newline='\r\n') as f:
            f.write('\n'.join(lines))
        print('目录总览已写到：' + out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
