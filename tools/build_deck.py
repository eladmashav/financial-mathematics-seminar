import json, re, sys, html, pathlib
src = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
deck = json.loads((src/'deck.json').read_text())
css = (src/'deck.css').read_text()
A='fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
ICONS = {
 'Search':'<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
 'Check':'<path d="M20 6 9 17l-5-5"/>',
 'CheckCircle':'<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
 'Clock':'<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
 'Lock':'<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
 'Star':'<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26"/>',
 'Activity':'<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>',
 'Warning':'<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
 'Lightbulb':'<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
 'Settings':'<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/>',
 'GraduationCap':'<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/><path d="M22 10v6"/>',
}
CLIP = {'arrow-right':'polygon(0 30%,65% 30%,65% 0,100% 50%,65% 100%,65% 70%,0 70%)',
        'arrow-left':'polygon(100% 30%,35% 30%,35% 0,0 50%,35% 100%,35% 70%,100% 70%)',
        'arrow-up':'polygon(30% 100%,30% 35%,0 35%,50% 0,100% 35%,70% 35%,70% 100%)',
        'arrow-down':'polygon(30% 0,30% 65%,0 65%,50% 100%,100% 65%,70% 65%,70% 0)'}
def icon(m):
    name, style = m.group(1), m.group(2)
    if name not in ICONS: sys.exit('missing icon '+name)
    return f'<svg viewBox="0 0 24 24" {A} style="{style};flex:none">{ICONS[name]}</svg>'
def shape(m):
    kind, style = m.group(1), m.group(2)
    return f'<div style="{style};clip-path:{CLIP[kind]};flex:none"></div>'
slides, notes = [], []
for i, sid in enumerate(deck['order'], 1):
    h = (src/'slides'/f'{sid}.html').read_text()
    h = re.sub(r'<x-icon name="([^"]+)" style="([^"]*)"></x-icon>', icon, h)
    h = re.sub(r'<x-shape kind="([^"]+)" style="([^"]*)"></x-shape>', shape, h)
    assert '<x-' not in h, sid
    a = re.search(r'<aside>(.*?)</aside>', h, re.S)
    notes.append((i, sid, a.group(1).strip() if a else ''))
    slides.append(h)
fonts = ''.join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck['faces'].values())
page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(deck["title"])}</title>{fonts}
<style>{css}
@page{{size:1920px 1080px;margin:0}}
html,body{{margin:0;padding:0;background:#555}}
section{{width:1920px;height:1080px;box-sizing:border-box;position:relative;overflow:hidden;page-break-after:always;break-after:page;margin:0 auto}}
aside{{display:none}}
.fade-in{{animation:none!important}}
table{{border-collapse:collapse}} th,td{{text-align:left;padding:14px 18px;border-bottom:2px solid #C9D6E3}} th{{font-family:Rubik,Arial,sans-serif}}
@media screen{{section{{margin:24px auto;box-shadow:0 4px 20px rgba(0,0,0,.4)}}}}
</style></head><body>
{chr(10).join(slides)}
</body></html>'''
(out/'deck.html').write_text(page)
md = [f'# Speaker notes: {deck["title"]}\n']
for i, sid, n in notes:
    md.append(f'## Slide {i} ({sid})\n\n{n}\n')
(out/'speaker_notes.md').write_text('\n'.join(md))
print(len(slides), 'slides')
