#!/usr/bin/env python3
# Сборка интерактива в один html-файл: все медиа вшиваются как data URI.
# Запуск: python3 build_single.py <папка> <выходной файл>
import base64, mimetypes, os, re, sys

src = sys.argv[1].rstrip('/')
out = sys.argv[2]

SKIP = {'index.html', 'sw.js', 'files.json'}
mimetypes.add_type('font/woff2', '.woff2')

files = []
for root, dirs, names in os.walk(src):
    for n in names:
        p = os.path.join(root, n)
        rel = os.path.relpath(p, src).replace('\\', '/')
        if rel in SKIP:
            continue
        files.append(rel)

# длинные пути заменяем первыми, чтобы r3/k1.mp4 не пострадал от r3.png
files.sort(key=len, reverse=True)

def data_uri(rel):
    mt = mimetypes.guess_type(rel)[0] or 'application/octet-stream'
    with open(os.path.join(src, rel), 'rb') as f:
        return 'data:%s;base64,%s' % (mt, base64.b64encode(f.read()).decode('ascii'))

h = open(os.path.join(src, 'index.html'), encoding='utf-8').read()

# 1) шрифты: css внутрь, woff2 в data
css_rel = 'fonts/fonts.css'
if os.path.exists(os.path.join(src, css_rel)):
    css = open(os.path.join(src, css_rel), encoding='utf-8').read()
    for rel in files:
        if rel.startswith('fonts/') and rel.endswith('.woff2'):
            name = rel.split('/')[-1]
            css = css.replace(name, data_uri(rel))
    h = h.replace('<link href="fonts/fonts.css" rel="stylesheet">', '<style>' + css + '</style>')

# 2) внешние скрипты внутрь
for rel in [f for f in files if f.endswith('.js')]:
    tag = '<script src="%s"' % rel
    if tag in h:
        js = open(os.path.join(src, rel), encoding='utf-8').read()
        h = re.sub(r'<script src="%s"[^>]*>\s*</script>' % re.escape(rel),
                   '<script>' + js.replace('</script>', '<\\/script>') + '</script>', h)

# 3) медиа в data URI
done = 0
for rel in files:
    if rel.endswith(('.js', '.css')) or rel.startswith('fonts/'):
        continue
    if rel not in h:
        continue
    h = h.replace(rel, data_uri(rel))
    done += 1

# 4) офлайн-загрузчик и service worker в одном файле не нужны
h = h.replace("navigator.serviceWorker.register('sw.js')", "Promise.reject()")

open(out, 'w', encoding='utf-8').write(h)
print('вшито файлов:', done, '| размер:', round(os.path.getsize(out) / 1048576, 1), 'MB')
