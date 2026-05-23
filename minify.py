"""Minify single-file HTML (with inline CSS and JS)."""
import re

import sys
target = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
src = open(target, 'r', encoding='utf-8').read()

def extract_blocks(text, tag):
    pattern = re.compile(r'(<' + tag + r'[^>]*>)(.*?)(</' + tag + r'>)', re.DOTALL)
    blocks = []
    def repl(m):
        blocks.append((m.group(1), m.group(2), m.group(3)))
        return f'__{tag.upper()}_PLACEHOLDER_{len(blocks) - 1}__'
    return pattern.sub(repl, text), blocks

src, scripts = extract_blocks(src, 'script')
src, styles = extract_blocks(src, 'style')

def mini_js(js):
    js = re.sub(r'/\*[\s\S]*?\*/', '', js)
    out_lines = []
    for line in js.split('\n'):
        in_str = False
        quote = None
        for i, ch in enumerate(line):
            if in_str:
                if ch == quote and line[i - 1] != '\\':
                    in_str = False
            else:
                if ch in ('"', "'", '`'):
                    in_str = True
                    quote = ch
                elif ch == '/' and i + 1 < len(line) and line[i + 1] == '/':
                    line = line[:i]
                    break
        out_lines.append(line.strip())
    js = ' '.join(l for l in out_lines if l)
    js = re.sub(r'\s+', ' ', js)
    js = re.sub(r'\s*([{}:;,()=<>+\-*/%&|!?\[\]])\s*', r'\1', js)
    return js

def mini_css(css):
    css = re.sub(r'/\*[\s\S]*?\*/', '', css)
    css = re.sub(r'\s+', ' ', css)
    css = re.sub(r'\s*([{}:;,>+~])\s*', r'\1', css)
    css = re.sub(r';}', '}', css)
    return css.strip()

def mini_html(html):
    html = re.sub(r'<!--[\s\S]*?-->', '', html)
    html = re.sub(r'>\s+<', '><', html)
    html = re.sub(r'\s+', ' ', html)
    return html.strip()

src = mini_html(src)
for i, (open_tag, body, close_tag) in enumerate(styles):
    src = src.replace(f'__STYLE_PLACEHOLDER_{i}__', open_tag + mini_css(body) + close_tag)
for i, (open_tag, body, close_tag) in enumerate(scripts):
    src = src.replace(f'__SCRIPT_PLACEHOLDER_{i}__', open_tag + mini_js(body) + close_tag)

out_name = target.replace('.html', '.min.html')
with open(out_name, 'w', encoding='utf-8') as f:
    f.write(src)

orig = len(open(target, 'rb').read())
mini = len(src.encode('utf-8'))
print(f'Original: {orig} bytes ({orig/1024:.1f} KB)')
print(f'Minified: {mini} bytes ({mini/1024:.1f} KB)')
print(f'Savings:  {orig - mini} bytes ({(1 - mini/orig)*100:.1f}%)')
