#!/usr/bin/env python3
"""AICookie 创作者仓库 · 仓库规则检查。

用法：
    python3 tools/check_repo.py links   # 检查 Markdown 内部相对链接是否存在
    python3 tools/check_repo.py shell   # 检查 Shell 脚本是否出现紧邻非 ASCII 字符的未加花括号变量
    python3 tools/check_repo.py tree    # 打印仓库结构摘要
退出码：0 = 通过；1 = 有失效链接或风险写法。
"""
import os
import re
import sys
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Markdown 相对链接/图片：[text](path) 或 ![alt](path)
LINK_RE = re.compile(r'!?\[[^\]]*\]\(([^)]+)\)')
HTML_LINK_RE = re.compile(r'<(?:a|img)\s[^>]*?(?:href|src)="([^"]+)"', re.I)
HEADING_RE = re.compile(r'^#{1,6}[ \t]+(.+?)$', re.M)
CODE_PATH_RE = re.compile(r'`((?:tools|main|templates|docs|skills|examples|create)/[^ `<>{}*]+\.(?:sh|py|c|h|md|json|yml))`')
SHELL_UNBRACED_RE = re.compile(r'\$([A-Za-z_][A-Za-z0-9_]*)([^\x00-\x7f])')
SKIP_DIRS = {'.git', 'build', 'managed_components', 'node_modules', '__pycache__', 'ideas', '.venv', 'private', '.run', 'dist'}


def iter_md():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith('build-')]
        for f in files:
            if f.endswith('.md'):
                yield os.path.join(base, f)


def has_heading(path, anchor):
    # The creator routes use plain headings in both English and Chinese.
    with open(path, encoding="utf-8") as f:
        headings = HEADING_RE.findall(f.read())
    return unquote(anchor) in {
        re.sub(r"[^\w -]", "", title.strip().lower()).replace(" ", "-") for title in headings
    }


def check_links():
    bad = 0
    for path in iter_md():
        rel_dir = os.path.dirname(path)
        try:
            text = open(path, encoding='utf-8').read()
        except Exception as e:
            print(f'  读取失败 {path}: {e}')
            bad += 1
            continue
        for m in [*LINK_RE.finditer(text), *HTML_LINK_RE.finditer(text)]:
            target = m.group(1).strip()
            # 跳过外链与绝对路径，核对仓库内的普通标题锚点
            if target.startswith(('http://', 'https://', 'mailto:', '/')):
                continue
            filename, _, anchor = target.partition('#')
            resolved = os.path.normpath(os.path.join(rel_dir, unquote(filename))) if filename else path
            if not os.path.exists(resolved):
                print(f'  [失效] {os.path.relpath(path, ROOT)} -> {target}')
                bad += 1
            elif anchor and resolved.endswith('.md') and not has_heading(resolved, anchor):
                print(f'  [失效章节] {os.path.relpath(path, ROOT)} -> {target}')
                bad += 1
        for match in CODE_PATH_RE.finditer(text):
            target = match.group(1)
            if not os.path.exists(os.path.join(ROOT, target)) and not os.path.exists(os.path.join(rel_dir, target)):
                print(f'  [失效代码路径] {os.path.relpath(path, ROOT)} -> {target}')
                bad += 1
    if bad == 0:
        print('  所有内部链接有效')
    return 1 if bad else 0


def check_shell():
    bad = 0
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith('build-'))
        for f in sorted(files):
            if not f.endswith('.sh'):
                continue
            path = os.path.join(base, f)
            rel = os.path.relpath(path, ROOT)
            for lineno, line in enumerate(open(path, encoding='utf-8'), 1):
                if line.lstrip().startswith('#'):
                    continue
                for var, ch in SHELL_UNBRACED_RE.findall(line):
                    print(f'  [Shell 风险] {rel}:{lineno}: ${var}{ch} 应改为 ${{{var}}}{ch}（兼容 macOS Bash 3.2）')
                    bad += 1
    if bad == 0:
        print('  所有 Shell 脚本变量边界安全')
    return 1 if bad else 0


def print_tree():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith('build-'))
        level = os.path.relpath(base, ROOT).count(os.sep)
        if base != ROOT:
            print('  ' * level + os.path.basename(base) + '/')
        for f in sorted(files):
            print('  ' * (level + 1) + f)
    return 0


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'links'
    if cmd == 'links':
        sys.exit(check_links())
    elif cmd == 'shell':
        sys.exit(check_shell())
    elif cmd == 'tree':
        sys.exit(print_tree())
    else:
        print(f'未知命令: {cmd}')
        sys.exit(2)
