#!/usr/bin/env python3
"""Build explanatory architecture art; none of these figures is a UI screenshot."""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'static/images/projects'

DEFS = '''<defs><linearGradient id="surf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="oklch(19% .016 226)"/><stop offset="1" stop-color="oklch(16% .013 226)"/></linearGradient><radialGradient id="glow" cx="0.14" cy="0.1" r="0.8"><stop offset="0" stop-color="oklch(79% .10 173 / .11)"/><stop offset="1" stop-color="oklch(79% .10 173 / 0)"/></radialGradient><pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse"><path d="M36 0H0V36" fill="none" stroke="oklch(42% .02 225 / .16)" stroke-width="1"/></pattern></defs>'''

STYLE = '''<style>:root{--bg:oklch(13% .013 226);--ink:oklch(94% .009 215);--muted:oklch(76% .012 215);--rule:oklch(36% .017 225);--accent:oklch(79% .10 173)}text{fill:var(--ink);font-family:system-ui,sans-serif}.muted{fill:var(--muted)}.accent{fill:var(--accent)}.warn{fill:oklch(80% .09 95)}.flow{fill:none;stroke:var(--accent);stroke-width:2}.node{fill:var(--bg);stroke:var(--accent);stroke-width:2}.label{font-family:monospace;font-size:19px;letter-spacing:.08em}.foot{font-family:monospace;font-size:19px}.chip-text{font-family:monospace;font-size:15px;letter-spacing:.05em}</style>'''


def text(x, y, value, size=24, cls=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}">{escape(value)}</text>'


def box(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="url(#surf)"/>'


def tab(x, y, w=28):
    """Small accent tab sitting on a box's top edge — the shared motif."""
    return f'<rect x="{x}" y="{y}" width="{w}" height="3" fill="var(--accent)" stroke="none"/>'


def chips(x, y, widths, gap=16):
    """Abstract data rows: marker square + bar, for rack/texture detail."""
    rows = ''
    for i, w in enumerate(widths):
        yy = y + i * gap
        rows += f'<rect x="{x}" y="{yy - 7}" width="7" height="7" fill="var(--rule)" stroke="none"/>'
        rows += f'<rect x="{x + 16}" y="{yy - 6}" width="{w}" height="8" fill="oklch(30% .015 225 / .9)" stroke="none"/>'
    return rows


def node(x, y):
    return f'<circle cx="{x}" cy="{y}" r="4" class="node"/>'


def chip_label(cx, cy, label):
    """Bordered mono label used on connectors (e.g. 'match')."""
    w = len(label) * 10 + 22
    return (f'<rect x="{cx - w // 2}" y="{cy - 13}" width="{w}" height="26" rx="2" fill="var(--bg)" stroke="var(--rule)"/>'
            f'<text x="{cx}" y="{cy + 5}" font-size="15" class="chip-text accent" text-anchor="middle">{escape(label)}</text>')


def pill(x, y, label):
    """Status pill — warm hue reserved for 'unverified'-style states."""
    w = len(label) * 9 + 18
    return (f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="2" fill="oklch(21% .024 95 / .5)" stroke="oklch(76% .08 95 / .8)"/>'
            f'<text x="{x + w // 2}" y="{y + 15}" font-size="14" class="chip-text warn" text-anchor="middle">{escape(label)}</text>')


def header(label):
    return (f'<rect x="32" y="25" width="10" height="10" fill="var(--accent)" stroke="none"/>'
            + text(54, 36, label, 19, 'label muted')
            + '<line x1="32" y1="54" x2="688" y2="54" stroke="var(--rule)" stroke-width="1"/>')


def footer(note):
    return text(32, 374, note, 19, 'foot muted')


def save(name, title, body):
    OUT.mkdir(parents=True, exist_ok=True)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 400" role="img" aria-labelledby="title">'
           f'<title id="title">{escape(title)}</title>{DEFS}{STYLE}'
           f'<rect width="720" height="400" fill="var(--bg)" stroke="none"/>'
           f'<rect width="720" height="400" fill="url(#grid)" stroke="none"/>'
           f'<rect width="720" height="400" fill="url(#glow)" stroke="none"/>'
           f'{body}</svg>\n')
    (OUT / (name + '.svg')).write_text(svg)


def main():
    body = header('CLAIMCHECK / EVIDENCE FLOW')
    body += tab(32, 85) + box(32, 85, 264, 215) + text(52, 122, 'Transcript', 28)
    body += text(52, 169, 'Action claim', 23) + text(52, 205, 'Tool arguments', 23, 'muted') + text(52, 241, 'Tool result', 23, 'muted')
    body += chips(52, 272, [150, 110])
    body += node(296, 190) + '<path d="M296 190H408m-10-7 10 7-10 7" class="flow"/>'
    body += chip_label(352, 168, 'match')
    body += tab(424, 85) + box(424, 85, 264, 215) + text(444, 122, 'Report', 28)
    body += text(444, 169, 'Claim + status', 23) + pill(444, 182, 'unverified')
    body += text(444, 232, 'Evidence notes', 23, 'muted') + text(444, 264, 'Review needed', 23, 'muted')
    body += chips(444, 288, [140])
    body += footer('Heuristic matching, not a correctness proof.')
    save('claimcheck', 'Claimcheck architecture: transcript claims matched to tool evidence for review', body)

    body = header('FLEETCHECK / LOCAL AUDIT')
    for y, label in [(84, 'Jobs + outputs'), (152, 'Skills + usage'), (220, 'Snapshots')]:
        body += tab(32, y) + box(32, y, 260, 52) + text(48, y + 34, label, 24)
    body += '<path d="M292 110H345M292 178H345M292 246H345M345 110V246M345 178H412m-10-7 10 7-10 7" class="flow"/>'
    body += node(345, 178)
    body += tab(424, 84) + box(424, 84, 264, 188) + text(444, 122, 'Audit rules', 28)
    body += text(444, 170, 'Ranked findings', 23, 'muted') + text(444, 208, 'Drift comparison', 23, 'muted')
    body += chips(444, 240, [140, 96])
    body += footer('Inspect state; investigate the flagged behavior.')
    save('fleetcheck', 'Fleetcheck architecture: local jobs, skills, and snapshots feed audit rules and findings', body)

    body = header('HOMELAB / THREE ROLES')
    for x, name, role in [(32, 'Node A', 'Control'), (268, 'Node B', 'Compute'), (504, 'Pavilion', 'Services')]:
        body += tab(x, 100) + box(x, 100, 184, 170) + text(x + 18, 146, name, 27)
        body += text(x + 18, 184, role, 23, 'accent')
        body += chips(x + 18, 216, [88, 64, 76], gap=15)
    body += '<path d="M124 270V308H596V270M360 270V308" class="flow"/>'
    body += node(124, 270) + node(360, 270) + node(596, 270)
    body += footer('Architecture diagram / not live telemetry')
    save('homelab', 'Homelab architecture: control, compute, and durable services are separate roles', body)
    print('Built explanatory diagrams:', ', '.join(p.name for p in sorted(OUT.glob('*.svg'))))


if __name__ == '__main__':
    main()