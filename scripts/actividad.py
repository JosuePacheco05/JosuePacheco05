"""Tarjeta de actividad: el calendario de contribuciones de GitHub en verde terminal.

Lee la página pública de contribuciones y escribe assets/actividad.svg.
La corre cada día el flujo .github/workflows/actividad.yml.
Uso:  python scripts/actividad.py [usuario] [salida]
"""
import datetime as dt, re, sys, urllib.request

USUARIO = sys.argv[1] if len(sys.argv) > 1 else 'JosuePacheco05'
SALIDA = sys.argv[2] if len(sys.argv) > 2 else 'assets/actividad.svg'
DESFASE = 2.4            # segundos que espera la tarjeta antes de arrancar

W = 840
FONDO, BORDE, CELDA = '#0d1117', '#21262d', '#161b22'
TXT, TENUE2, ACENTO = '#e6edf3', '#6e7681', '#3fb950'
NIVELES = [CELDA, '#0e4429', '#006d32', '#26a641', '#39d353']
MONO = "ui-monospace,'JetBrains Mono','Cascadia Code',Consolas,'Courier New',monospace"
MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']

req = urllib.request.Request(f'https://github.com/users/{USUARIO}/contributions',
                             headers={'User-Agent': 'perfil-actividad'})
html = urllib.request.urlopen(req, timeout=30).read().decode('utf-8')

# cada día: fecha, nivel (0-4) y número de contribuciones (sale del tooltip)
dias = {}
for m in re.finditer(r'<td[^>]*data-date="(\d{4}-\d\d-\d\d)"[^>]*id="([^"]+)"[^>]*data-level="(\d)"', html):
    dias[m.group(2)] = [dt.date.fromisoformat(m.group(1)), int(m.group(3)), 0]
for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*(\d+) contributions?', html):
    if m.group(1) in dias:
        dias[m.group(1)][2] = int(m.group(2))
dias = sorted(dias.values())
if len(dias) < 300:
    sys.exit('No se pudo leer el calendario de contribuciones')

total = sum(d[2] for d in dias)
activos = sum(1 for d in dias if d[2] > 0)
racha = mejor = 0
for d in dias:
    racha = racha + 1 if d[2] > 0 else 0
    mejor = max(mejor, racha)
actual = 0
for d in reversed(dias):
    if d[2] > 0:
        actual += 1
    elif d[0] != dias[-1][0]:      # hoy sin contribuciones todavía no rompe la racha
        break

# cuadrícula: columnas por semana (domingo arriba), igual que GitHub
inicio = dias[0][0] - dt.timedelta(days=(dias[0][0].weekday() + 1) % 7)
X0, Y0, PASO, LADO = 78, 92, 13, 10
celdas, meses, mes_ant = [], [], None
for f, nivel, n in dias:
    col = (f - inicio).days // 7
    fila = (f.weekday() + 1) % 7
    x, y = X0 + col * PASO, Y0 + fila * PASO
    d = DESFASE + 0.25 + col * 0.022 + fila * 0.01
    titulo = f'{n} contribuci{"ón" if n == 1 else "ones"} · {f.day} {MESES[f.month-1].lower()} {f.year}'
    celdas.append(f'<rect x="{x}" y="{y}" width="{LADO}" height="{LADO}" rx="2" fill="{NIVELES[nivel]}" '
                  f'style="animation-delay:{d:.2f}s"><title>{titulo}</title></rect>')
    if f.day <= 7 and f.month != mes_ant and col < 52:
        meses.append(f'<text x="{x}" y="{Y0-10}" font-size="11" class="t2">{MESES[f.month-1]}</text>')
        mes_ant = f.month
ncols = (dias[-1][0] - inicio).days // 7 + 1

dias_sem = ''.join(f'<text x="32" y="{Y0 + r*PASO + 9}" font-size="10" class="t2">{t}</text>'
                   for r, t in ((1, 'Lun'), (3, 'Mié'), (5, 'Vie')))

y_dat = Y0 + 7 * PASO + 40
datos = [(f'{total}', 'contribuciones'), (f'{activos}', 'días con commits'),
         (f'{mejor}', 'racha más larga'), (f'{actual}', 'racha actual')]
bloques = []
for k, (v, et) in enumerate(datos):
    x = 32 + k * 200
    bloques.append(f'<g class="sube" style="animation-delay:{DESFASE + 1.4 + k*0.15:.2f}s">'
                   f'<text x="{x}" y="{y_dat}" font-size="22" font-weight="700" class="a">{v}</text>'
                   f'<text x="{x}" y="{y_dat+20}" font-size="11" class="t2">{et}</text></g>')

leyenda_x = X0 + ncols * PASO - 5 * 13 - 72
leyenda = (f'<text x="{leyenda_x}" y="{Y0 + 7*PASO + 7}" font-size="10" class="t2">menos</text>'
           + ''.join(f'<rect x="{leyenda_x + 38 + i*13}" y="{Y0 + 7*PASO - 2}" width="10" height="10" rx="2" fill="{c}"/>'
                     for i, c in enumerate(NIVELES))
           + f'<text x="{leyenda_x + 38 + 5*13 + 4}" y="{Y0 + 7*PASO + 7}" font-size="10" class="t2">más</text>')

alto = y_dat + 46
hoy = dias[-1][0]
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{alto}" viewBox="0 0 {W} {alto}">
<style>
text{{font-family:{MONO};fill:{TXT}}} .t2{{fill:{TENUE2}}} .a{{fill:{ACENTO}}}
.c rect{{opacity:0;animation:prende .35s ease-out forwards}}
.sube,.in{{opacity:0;animation:sube .6s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes prende{{from{{opacity:0;transform:scale(.4)}}to{{opacity:1;transform:none}}}}
.c rect{{transform-box:fill-box;transform-origin:center}}
@keyframes sube{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important}}}}
</style>
<rect x="0.5" y="0.5" width="{W-1}" height="{alto-1}" rx="10" fill="{FONDO}" stroke="{BORDE}"/>
<rect x="32" y="30" width="9" height="9" rx="1.5" fill="{ACENTO}"/>
<text x="50" y="40" font-size="14" font-weight="700">actividad</text>
<text x="146" y="40" font-size="12" class="t2">git log --since="1 year ago" · actualizado {hoy.day} {MESES[hoy.month-1].lower()} {hoy.year}</text>
<g class="in" style="animation-delay:{DESFASE:.2f}s">{''.join(meses)}{dias_sem}{leyenda}</g>
<g class="c">{''.join(celdas)}</g>
{''.join(bloques)}
</svg>
'''
open(SALIDA, 'w', encoding='utf-8').write(svg)
print(SALIDA, f'{total} contribuciones, {activos} días, racha {mejor}/{actual}')
