"""Kontrola rozvržení v různých velikostech okna (volitelný test, potřebuje prohlížeč).

Projde 7 šířek okna (1024–3840 px), 2 území, 5 roků a 3 záložky a hlásí:
vodorovný posuvník, text přetékající z karty, popisky mimo graf, nadpis zasahující do grafu.
Vypíše také výšky grafů: při změně roku se nemají měnit.

Příprava (jednou):  python -m pip install playwright  a  python -m playwright install chromium
Spuštění: v jednom terminálu  python app.py , ve druhém  python tests/kontrola_rozvrzeni.py
"""
import asyncio
import collections

from playwright.async_api import async_playwright

ADRESA = "http://127.0.0.1:8050"     # adresa běžícího dashboardu
VELIKOSTI = [(1024, 640), (1280, 720), (1366, 768), (1536, 730), (1920, 1080), (2560, 1440), (3840, 2160)]
JS = r"""() => {
 const out=[]; const W=window.innerWidth;
 if (document.documentElement.scrollWidth > W+1) out.push('vodorovný posuvník '+document.documentElement.scrollWidth);
 document.querySelectorAll('.akcni-nadpis,.akcni-podtitul,.kpi-nazev,.kpi-hodnota,.kpi-popis,.zalozka').forEach(e=>{
   if (e.offsetParent && e.scrollWidth>e.clientWidth+2) out.push('přetéká '+e.className+': '+e.innerText.slice(0,40));});
 document.querySelectorAll('.js-plotly-plot').forEach(p=>{
   const pid=(p.closest('[id]')||{}).id||'?'; const svg=p.querySelector('svg.main-svg'); if(!svg||!p.offsetParent) return;
   const sb=svg.getBoundingClientRect();
   p.querySelectorAll('.gtitle, .annotation-text, .xtick text, .ytick text, .legendtext').forEach(t=>{
     const b=t.getBoundingClientRect(); if(!b.width) return;
     if (b.right>sb.right+2 || b.left<sb.left-2 || b.top<sb.top-2 || b.bottom>sb.bottom+2)
       out.push(pid+': mimo graf "'+(t.textContent||'').slice(0,35)+'"');
   });
   // překryv nadpisu grafu s plochou grafu
   const tt=p.querySelector('.gtitle'), bg=p.querySelector('.bglayer rect, .nsewdrag');
   if (tt && bg){const a=tt.getBoundingClientRect(), c=bg.getBoundingClientRect(); if(a.bottom>c.top+2 && c.height>0) out.push(pid+': nadpis zasahuje do grafu');}
 });
 const vys={}; document.querySelectorAll('.js-plotly-plot').forEach(p=>{ if(p.offsetParent) vys[(p.closest('[id]')||{}).id||'?']=Math.round(p.getBoundingClientRect().height)});
 return {chyby:out, vys:vys};
}"""


async def vyber(pg, id_, t):
    await pg.click(id_)
    await pg.wait_for_timeout(250)
    await pg.locator('[role=option]', has_text=t).first.click()
    await pg.wait_for_timeout(1400)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h in VELIKOSTI:
            pg = await b.new_page(viewport={'width': w, 'height': h})
            await pg.goto(ADRESA)
            await pg.wait_for_timeout(6000)
            await pg.evaluate("document.querySelectorAll('[class*=dash-debug]').forEach(e=>e.style.display='none')")
            chyby = collections.Counter()
            vys = collections.defaultdict(set)
            for u in ["Česko celkem", "Hlavní město Praha"]:
                await vyber(pg, '#uzemi', u)
                for rok in ["2025", "2022", "2019", "2015", "2012"]:
                    await vyber(pg, '#cil', rok)
                    for tab in ['Kdy', 'Kde', 'Odkud']:
                        await pg.click(f'.zalozka:has-text("{tab}")')
                        await pg.wait_for_timeout(700)
                        r = await pg.evaluate(JS)
                        for c in r['chyby']:
                            chyby[(tab, c)] += 1
                        for k, v in r['vys'].items():
                            vys[k].add(v)
            print(f'== {w}x{h}: výšky', {k: sorted(v) for k, v in vys.items()})
            for (tab, c), n in sorted(chyby.items()):
                print('  ', tab, c, f'({n}×)')
            await pg.close()
        await b.close()


if __name__ == "__main__":
    asyncio.run(main())
