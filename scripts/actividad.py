"""Tarjeta de actividad: el calendario de contribuciones de GitHub en verde terminal.

Lee la página pública de contribuciones y escribe assets/actividad.svg.
La corre cada día el flujo .github/workflows/actividad.yml.
Uso:  python scripts/actividad.py [usuario] [salida]
"""
import datetime as dt, random, re, sys, urllib.request

USUARIO = sys.argv[1] if len(sys.argv) > 1 else 'JosuePacheco05'
SALIDA = sys.argv[2] if len(sys.argv) > 2 else 'assets/actividad.svg'
DESFASE = 0.3            # segundos que espera la tarjeta antes de arrancar

W = 840
FONDO, BORDE, CELDA = '#0d1117', '#21262d', '#0f1d14'
TXT, TENUE2, ACENTO = '#e6edf3', '#2ea043', '#3fb950'
NIVELES = [CELDA, '#196c2e', '#2ea043', '#56d364', '#aff5b4']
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
X0, Y0, PASO, LADO = 78, 100, 13, 10
celdas, brillo, meses, mes_ant = [], [], [], None
rnd = random.Random(7)
ultimo = max((f for f, _, n in dias if n > 0), default=None)
for f, nivel, n in dias:
    col = (f - inicio).days // 7
    fila = (f.weekday() + 1) % 7
    x, y = X0 + col * PASO, Y0 + fila * PASO
    d = DESFASE + 0.2 + rnd.random() ** 1.3 * 1.3          # cada celda se prende al azar
    titulo = f'{n} contribuci{"ón" if n == 1 else "ones"} · {f.day} {MESES[f.month-1].lower()} {f.year}'
    rect = (f'<rect x="{x}" y="{y}" width="{LADO}" height="{LADO}" rx="2.5" fill="{NIVELES[nivel]}" '
            f'style="animation-delay:{d:.2f}s"><title>{titulo}</title></rect>')
    if n > 0:
        d = DESFASE + 1.7 + rnd.random() * 0.3              # los días con commits llegan al final y brillan
        brillo.append(rect.replace(rect[rect.index('animation-delay:'):rect.index('s"><title>')], f'animation-delay:{d:.2f}'))
        if f == ultimo:
            brillo.append(f'<rect x="{x - 3}" y="{y - 3}" width="{LADO + 6}" height="{LADO + 6}" rx="4" fill="none" '
                          f'stroke="{ACENTO}" class="pulso" style="animation-delay:{d + 0.4:.2f}s"/>')
    else:
        celdas.append(rect)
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
                   f'<text x="{x}" y="{y_dat+20}" font-size="11" class="t2">{et}</text>'
                   f'<rect x="{x}" y="{y_dat+30}" width="{150 if k < 3 else 100}" height="2" rx="1" fill="{ACENTO}" opacity=".35" class="linea" style="animation-delay:{DESFASE + 1.6 + k*0.15:.2f}s"/></g>')

leyenda_x = X0 + ncols * PASO - 5 * 13 - 72
leyenda = (f'<text x="{leyenda_x}" y="{Y0 + 7*PASO + 7}" font-size="10" class="t2">menos</text>'
           + ''.join(f'<rect x="{leyenda_x + 38 + i*13}" y="{Y0 + 7*PASO - 2}" width="10" height="10" rx="2" fill="{c}"/>'
                     for i, c in enumerate(NIVELES))
           + f'<text x="{leyenda_x + 38 + 5*13 + 4}" y="{Y0 + 7*PASO + 7}" font-size="10" class="t2">más</text>')

alto = y_dat + 56
hoy = dias[-1][0]
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{alto}" viewBox="0 0 {W} {alto}">
<defs>
<filter id="luz" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="barrido" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3fb950" stop-opacity="0"/><stop offset=".85" stop-color="#3fb950" stop-opacity=".12"/><stop offset="1" stop-color="#aff5b4" stop-opacity=".45"/></linearGradient>
<pattern id="rejilla" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" fill="none" stroke="#3fb950" stroke-opacity=".04"/></pattern>
<clipPath id="zona"><rect x="{X0 - 4}" y="{Y0 - 4}" width="{ncols * PASO + 6}" height="{7 * PASO + 6}"/></clipPath>
</defs>
<style>
text{{font-family:{MONO};fill:{TXT}}} .t2{{fill:{TENUE2}}} .a{{fill:{ACENTO}}} .k2{{fill:#2ea043}}
.cursor{{animation:parpadea 1.05s steps(1) infinite}}
@keyframes parpadea{{50%{{opacity:0}}}}
.pulso{{opacity:0;transform-box:fill-box;transform-origin:center;animation:pulso 2.2s ease-out infinite}}
@keyframes pulso{{0%{{opacity:.9;transform:scale(.7)}}100%{{opacity:0;transform:scale(1.9)}}}}
.scan{{opacity:0;animation:scan 5s cubic-bezier(.45,0,.55,1) {DESFASE + 2.3:.2f}s infinite}}
@keyframes scan{{0%{{opacity:0;transform:translateX(0)}}10%{{opacity:1}}80%{{opacity:1}}100%{{opacity:0;transform:translateX({ncols * PASO}px)}}}}
.linea{{transform-box:fill-box;transform:scaleX(0);animation:crece .7s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes crece{{to{{transform:scaleX(1)}}}}
.c rect{{opacity:0;animation:prende .35s ease-out forwards}}
.sube,.in{{opacity:0;animation:sube .6s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes prende{{from{{opacity:0;transform:scale(.4)}}to{{opacity:1;transform:none}}}}
.c rect{{transform-box:fill-box;transform-origin:center}}
@keyframes sube{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important;transform:none!important}}.scan,.pulso{{opacity:0!important}}}}
</style>
<rect x="0.5" y="0.5" width="{W-1}" height="{alto-1}" rx="10" fill="{FONDO}" stroke="{BORDE}"/>
<rect x="{X0 - 4}" y="{Y0 - 4}" width="{ncols * PASO + 6}" height="{7 * PASO + 6}" fill="url(#rejilla)"/>
<g stroke="{ACENTO}" stroke-width="2" fill="none" class="in" style="animation-delay:{DESFASE:.2f}s"><path d="M20 34V20H34"/><path d="M{W - 34} 20H{W - 20}V34"/><path d="M20 {alto - 34}V{alto - 20}H34"/><path d="M{W - 34} {alto - 20}H{W - 20}V{alto - 34}"/></g>
<text x="32" y="44" font-size="14" font-weight="700" class="a in" style="animation-delay:{DESFASE:.2f}s">~/actividad <tspan class="k2">$</tspan> <tspan fill="{TXT}">git log --since="1 year ago"</tspan><tspan class="cursor"> ▌</tspan></text>
<text x="{W - 32}" y="44" font-size="11" text-anchor="end" class="t2 in" style="animation-delay:{DESFASE + 0.2:.2f}s">actualizado {hoy.day} {MESES[hoy.month-1].lower()} {hoy.year}</text>
<g class="in" style="animation-delay:{DESFASE + 0.1:.2f}s">{''.join(meses)}{dias_sem}{leyenda}</g>
<g class="c">{''.join(celdas)}</g>
<g class="c" filter="url(#luz)">{''.join(brillo)}</g>
<g clip-path="url(#zona)"><rect class="scan" x="{X0 - 50}" y="{Y0 - 4}" width="50" height="{7 * PASO + 6}" fill="url(#barrido)"/></g>
{''.join(bloques)}
</svg>
'''
open(SALIDA, 'w', encoding='utf-8').write(svg)
print(SALIDA, f'{total} contribuciones, {activos} días, racha {mejor}/{actual}')
