"""Turn the claude.ai watch pages (src.html) into GitHub Pages wallpapers (index.html).

- always on in wallpaper mode (no #wall needed)
- reads briefings, events, map data and each page's extras (see EXTRA) from data.json next to the page,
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
      synced=d.syncedAt||null;stamp();
    }catch(e){if(!last)$("updated").textContent="WAITING FOR DATA";stamp()}
  };
  /* freshness stamp in the header: age of the last sync, amber after 14 h, red after 26 h */
  let synced=null;
  const st=document.createElement("span");st.className="wsync";document.querySelector("header").appendChild(st);
  const css=document.createElement("style");css.textContent=".wsync{display:inline-flex;align-items:center;gap:8px;font-family:var(--mono);font-size:15px;letter-spacing:1px;color:var(--ink2)}.wsync i{width:10px;height:10px;border-radius:50%;background:var(--green)}.wsync.stale{color:var(--amber)}.wsync.stale i{background:var(--amber)}.wsync.old{color:var(--red);font-weight:700}.wsync.old i{background:var(--red)}";document.head.appendChild(css);
  const stamp=()=>{
    if(!synced){st.className="wsync old";st.innerHTML="<i></i>NO DATA YET";return}
    const t=new Date(synced),h=(Date.now()-t)/36e5;
    const age=h<1?Math.max(0,Math.round(h*60))+" MIN AGO":Math.round(h)+" H AGO";
    const day=t.toLocaleDateString("en-GB",{day:"numeric",month:"short",timeZone:"Europe/Berlin"}).toUpperCase();
    st.className="wsync"+(h>26?" old":h>14?" stale":"");
    st.innerHTML="<i></i>"+(h>26?"OUT OF DATE · ":"")+"DATA "+day+" "+fmtTime(synced).replace(" CET","")+" · "+age;
  };
  load();setInterval(load,10*60*1000);setInterval(stamp,60*1000);
})();
}
</script>'''

# extra data each page reads, beyond briefings/events/mapdata (keys written by the sync task)
EXTRA = {
    "gulf": 'markets=Array.isArray(d.markets)?d.markets:[];renderMarket();DATES=d.dates||null;renderDates();',
    "ukraine": 'TRK=d.trackers||null;renderTrackers();',
    "china": 'STATS=d.stats&&typeof d.stats==="object"?d.stats:{};renderStats();',
}

for name in ("gulf", "ukraine", "china"):
    src = (ROOT / name / "src.html").read_text(encoding="utf-8")
    out = src.replace('const WALL=location.hash==="#wall";', 'const WALL=true;')
    out, n1 = re.subn(r'if\(location\.hash==="#wall"\)\{', 'if(true){', out, count=1)
    start = out.index('(async()=>{\n  const db=await claude.use("db");')
    end = out.index('</script>', start) + len('</script>')
    loader = LOADER.replace('/*MARKETS*/', EXTRA[name])
    out = out[:start] + loader + out[end:]
    # pages outside claude.ai have no `claude` runtime: stub it so nothing throws
    out = out.replace('<script>\n{', '<script>\nwindow.claude=window.claude||{use:async()=>null};\n{', 1)
    for fn in re.findall(r'(render\w+)\(\)', EXTRA[name]):
        if f'function {fn}(' not in out and f'{fn}=' not in out:
            sys.exit(f"{name}: {fn} missing")
    if n1 != 1 or 'claude.use("db")' in out:
        sys.exit(f"{name}: transform failed")
    (ROOT / name / "index.html").write_text(out, encoding="utf-8")
    print(name, "ok", len(out))
