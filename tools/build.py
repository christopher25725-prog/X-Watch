"""Turn the claude.ai watch pages (src.html) into GitHub Pages wallpapers (index.html).

- always on in wallpaper mode (no #wall needed)
- reads briefings, events, map data (and markets for Gulf) from data.json next to the page,
  which the "X-Watch wallpaper sync" scheduled task writes; re-checks every 10 minutes
Run: python3 tools/build.py
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

LOADER = r'''(async()=>{
  const KO=Object.keys(KIND);let last="";
  const load=async()=>{
    try{
      const r=await fetch("data.json?t="+Date.now(),{cache:"no-store"});if(!r.ok)throw new Error(r.status);
      const raw=await r.text();if(raw===last)return;last=raw;const d=JSON.parse(raw);
      briefs=(Array.isArray(d.briefings)?d.briefings:[]).map(b=>({id:b.id||(b.type+"-"+b.date),...b})).sort((a,b)=>String(b.date).localeCompare(String(a.date))||(KO.indexOf(a.type)-KO.indexOf(b.type)));
      events=Array.isArray(d.events)?d.events:[];
      MAPD=d.mapdata&&typeof d.mapdata==="object"?d.mapdata:null;
      /*MARKETS*/
      refresh();drawMap();setTimeout(()=>dispatchEvent(new Event("resize")),50);
      if(d.syncedAt)$("updated").textContent+=" · SYNCED "+fmtTime(d.syncedAt);
    }catch(e){if(!last)$("updated").textContent="WAITING FOR DATA"}
  };
  load();setInterval(load,10*60*1000);
})();
}
</script>'''

MARKETS = 'markets=Array.isArray(d.markets)?d.markets:[];renderMarket();'

for name in ("gulf", "ukraine", "china"):
    src = (ROOT / name / "src.html").read_text(encoding="utf-8")
    out, n1 = re.subn(r'if\(location\.hash==="#wall"\)\{', 'if(true){', src, count=1)
    start = out.index('(async()=>{\n  const db=await claude.use("db");')
    end = out.index('</script>', start) + len('</script>')
    loader = LOADER.replace('/*MARKETS*/', MARKETS if 'let markets=' in out else '')
    out = out[:start] + loader + out[end:]
    # pages outside claude.ai have no `claude` runtime: stub it so nothing throws
    out = out.replace('<script>\n{', '<script>\nwindow.claude=window.claude||{use:async()=>null};\n{', 1)
    if n1 != 1 or 'claude.use("db")' in out:
        sys.exit(f"{name}: transform failed")
    (ROOT / name / "index.html").write_text(out, encoding="utf-8")
    print(name, "ok", len(out))
