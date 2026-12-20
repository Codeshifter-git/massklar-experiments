#!/usr/bin/env python3
"""Admin site-map tree graph: generate admin/graph.json (pages + related
in-content links) and inject the graph overlay UI into admin/index.html.
Idempotent. Run after adding/removing pages or changing internal links."""
import json, re
from pathlib import Path
from urllib.parse import urljoin, urlparse

root = Path(__file__).resolve().parents[2]
pages = json.loads((root / 'admin/pages.json').read_text(encoding='utf-8'))
paths = {p['path'] for p in pages}

def resolve(src, href):
    if not href or href.startswith(('#', 'mailto:', 'tel:', 'javascript:')):
        return None
    if href.startswith('http'):
        u = urlparse(href)
        if 'massklar-rechner.de' not in u.netloc:
            return None
        rel = u.path.lstrip('/')
    else:
        rel = urljoin('/' + src, href).lstrip('/')
    rel = rel.split('#')[0].split('?')[0]
    if rel == '' :
        rel = 'index.html'
    if rel.endswith('/'):
        rel += 'index.html'
    return rel if rel in paths and rel != src else None

nodes = []
for p in pages:
    s = (root / p['path']).read_text(encoding='utf-8', errors='ignore')
    m = re.search(r'<main.*?</main>', s, re.S)
    body = m.group(0) if m else ''
    rel = []
    for href in re.findall(r'href="([^"]+)"', body):
        r = resolve(p['path'], href)
        if r and r not in rel:
            rel.append(r)
    nodes.append({**p, 'related': rel})

(root / 'admin/graph.json').write_text(
    json.dumps(nodes, ensure_ascii=False, indent=1), encoding='utf-8')
edges = sum(len(n['related']) for n in nodes)
print(len(nodes), 'nodes,', edges, 'related edges -> admin/graph.json')

CSS = """
/* site map graph */
#graphOverlay{position:fixed;inset:0;background:#eef1f6;z-index:80;display:none;flex-direction:column}
#graphOverlay.open{display:flex}
#graphBar{background:#17202b;color:#fff;padding:8px 14px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
#graphBar b{font-size:17px}#graphBar input[type=search]{padding:8px 11px;border-radius:8px;border:1px solid #43536a;font:inherit;min-width:210px}
#graphBar .sp{flex:1}.gLegend{display:flex;gap:10px;flex-wrap:wrap;font-size:13px;color:#c8d3e2}
.gLegend i{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:4px;vertical-align:-1px}
#graphBody{flex:1;display:grid;grid-template-columns:1fr 300px;min-height:0}
#graphCanvas{overflow:hidden;cursor:grab;touch-action:none}
#graphCanvas:active{cursor:grabbing}
#graphSvg{width:100%;height:100%;display:block}
.gNode{cursor:pointer}.gNode rect{fill:#fff;stroke:#c3ccd9;stroke-width:1.5}
.gNode:hover rect{stroke:#1457c8;stroke-width:2.5}
.gNode.sel rect{stroke:#1457c8;stroke-width:3.5;fill:#e3edfd}
.gNode.dim{opacity:.18}.gEdge{stroke:#1457c8;stroke-width:2;opacity:.75;fill:none}
.gEdgeIn{stroke:#14713c}.gSpoke{stroke:#b9c6d6;stroke-width:1.5;stroke-dasharray:5 6;fill:none}
.gCluster{font-weight:800;font-size:21px;fill:#33465e}
.gLabel{font-size:13px;font-weight:600;fill:#17202b}.gKind{font-size:11px;fill:#5b6a7a}
#graphInfo{background:#fff;border-left:1px solid var(--line);padding:16px;overflow:auto}
#graphInfo h3{margin:0 0 4px;font-size:17px}#graphInfo .p{color:var(--muted);font-size:13px;word-break:break-all}
#graphInfo h4{margin:16px 0 6px;font-size:14px}
#graphInfo button.rel{display:block;width:100%;text-align:left;border:0;border-bottom:1px solid var(--line);border-radius:0;padding:7px 4px;background:none;font-size:14px}
#graphInfo button.rel:hover{background:#eef3fc}
#graphList{display:none;overflow:auto;padding:14px}
#graphList h3{margin:18px 0 6px}
#graphList button{display:block;width:100%;text-align:left;margin:0 0 6px;padding:10px 12px}
#graphList .p{color:var(--muted);font-size:12.5px;display:block}
@media(max-width:760px){#graphBody{grid-template-columns:1fr}#graphInfo{display:none}}
"""

HTML = """
<section id="graphOverlay" aria-label="Site map graph">
  <div id="graphBar">
    <b>🌐 Site map</b>
    <input type="search" id="graphQ" placeholder="Search page... (Enter = first match)">
    <div class="seg" role="group" aria-label="Graph or list">
      <button id="gModeGraph" class="on">Graph</button>
      <button id="gModeList">List</button>
    </div>
    <button id="gZoomOut" title="Zoom out">−</button>
    <button id="gZoomIn" title="Zoom in">+</button>
    <button id="gReset">Reset view</button>
    <span class="gLegend" id="gLegend"></span>
    <span class="sp"></span>
    <button id="gClose">✕ Close</button>
  </div>
  <div id="graphBody">
    <div id="graphCanvas"><svg id="graphSvg" viewBox="0 0 2400 1650" preserveAspectRatio="xMidYMid meet"></svg></div>
    <div id="graphList"></div>
    <aside id="graphInfo"><p class="muted">Click a page node. Lines show its related pages (links inside the content). Double-click a node, or use Open, to edit it.</p></aside>
  </div>
</section>
"""

JS = """
/* ===== site map tree graph ===== */
const G_COLORS={"Home":"#17202b","Tool":"#1457c8","Guide":"#7a3ea1","Scale page":"#14713c","Legal / info":"#8a6d1a","Page":"#5b6a7a"};
let gNodes=[],gByPath={},gSel=null,gView={x:0,y:0,w:2400,h:1650};
function gShort(p){
  let s=p.path.replace(/\\/index\\.html$/,"").replace(/\\.html$/,"");
  let m=s.match(/1-zu-(\\d+)/); if(m)return "1:"+m[1];
  if(s==="index")return "Home";
  s=s.split("/").pop().replace(/-/g," ");
  return s.charAt(0).toUpperCase()+s.slice(1);
}
function gLayout(){
  const clusters=[
    ["Tool",430,360,4,158,92],["Guide",1970,360,5,158,92],
    ["Scale page",1200,1300,7,158,80],["Legal / info",2080,1120,2,158,92],["Page",330,1120,2,158,92]];
  const pos={};
  for(const p of gNodes) if(p.kind==="Home") pos[p.path]={x:1200,y:790};
  for(const [kind,cx,cy,cols,dx,dy] of clusters){
    const items=gNodes.filter(p=>p.kind===kind);
    const rows=Math.ceil(items.length/cols);
    items.forEach((p,i)=>{
      pos[p.path]={x:cx+((i%cols)-(cols-1)/2)*dx, y:cy+(Math.floor(i/cols)-(rows-1)/2)*dy};
    });
    pos["cluster:"+kind]={x:cx,y:cy-(rows/2)*dy-58,label:kind+" ("+items.length+")"};
  }
  return pos;
}
async function openGraph(){
  $("#graphOverlay").classList.add("open");
  if(!gNodes.length){
    try{gNodes=await (await fetch(new URL("graph.json",location.href))).json();}
    catch(e){$("#graphInfo").innerHTML='<p style="color:var(--red)">graph.json not loaded. Run assets/work/build_admin_graph.py and serve over http.</p>';return;}
    gByPath={}; gNodes.forEach(p=>gByPath[p.path]=p);
    $("#gLegend").innerHTML=Object.entries(G_COLORS).map(([k,c])=>`<span><i style="background:${c}"></i>${esc(k)}</span>`).join("");
    renderGraph(); renderGraphList();
    if(innerWidth<760) gSetMode("list");
  }
  if(cur&&gByPath[cur.path]) gSelect(cur.path,false);
}
function gSetMode(m){
  $("#gModeGraph").classList.toggle("on",m==="graph");
  $("#gModeList").classList.toggle("on",m==="list");
  $("#graphCanvas").style.display=m==="graph"?"block":"none";
  $("#graphList").style.display=m==="list"?"block":"none";
  $("#graphInfo").style.display=(m==="graph"&&innerWidth>760)?"block":"none";
}
function renderGraph(){
  const pos=gLayout(),svg=$("#graphSvg");
  const q=($("#graphQ").value||"").toLowerCase();
  let h="";
  for(const k of Object.keys(pos)) if(k.startsWith("cluster:"))
    h+=`<path class="gSpoke" d="M1200,790 L${pos[k].x},${pos[k].y+30}"/><text class="gCluster" x="${pos[k].x}" y="${pos[k].y}" text-anchor="middle">${esc(pos[k].label)}</text>`;
  if(gSel&&gByPath[gSel]){
    const a=pos[gSel];
    for(const r of gByPath[gSel].related){const b=pos[r];if(b)h+=`<path class="gEdge" d="M${a.x},${a.y} Q${(a.x+b.x)/2},${(a.y+b.y)/2-40} ${b.x},${b.y}"/>`;}
    for(const p of gNodes) if(p.related.includes(gSel)){const b=pos[p.path];if(b)h+=`<path class="gEdge gEdgeIn" d="M${b.x},${b.y} Q${(a.x+b.x)/2},${(a.y+b.y)/2+40} ${a.x},${a.y}"/>`;}
  }
  for(const p of gNodes){
    const a=pos[p.path]; if(!a)continue;
    const label=gShort(p),lines=[];
    let words=label.split(" "),line="";
    for(const w of words){if((line+" "+w).trim().length>19&&line){lines.push(line);line=w;}else line=(line+" "+w).trim();}
    if(line)lines.push(line);
    const shown=lines.slice(0,2); if(lines.length>2)shown[1]=shown[1].slice(0,17)+"…";
    const dim=q&&!(p.title+" "+p.path).toLowerCase().includes(q);
    const w=p.kind==="Home"?190:146,hh=p.kind==="Home"?76:58;
    h+=`<g class="gNode${gSel===p.path?" sel":""}${dim?" dim":""}" data-path="${esc(p.path)}" transform="translate(${a.x-w/2},${a.y-hh/2})">
      <rect width="${w}" height="${hh}" rx="12"></rect>
      <circle cx="15" cy="16" r="6" fill="${G_COLORS[p.kind]||"#999"}"></circle>
      ${shown.map((l,i)=>`<text class="gLabel" x="${w/2+6}" y="${24+i*17}" text-anchor="middle">${esc(l)}</text>`).join("")}
      <text class="gKind" x="${w/2}" y="${hh-7}" text-anchor="middle">${esc(p.kind)} · ${p.related.length} links</text></g>`;
  }
  svg.innerHTML=h;
  svg.setAttribute("viewBox",`${gView.x} ${gView.y} ${gView.w} ${gView.h}`);
  svg.querySelectorAll(".gNode").forEach(n=>{
    n.addEventListener("click",e=>{e.stopPropagation();gSelect(n.dataset.path,false);});
    n.addEventListener("dblclick",e=>{e.stopPropagation();gOpen(n.dataset.path);});
  });
}
function gSelect(path,center){
  gSel=path; renderGraph();
  const p=gByPath[path]; if(!p)return;
  const incoming=gNodes.filter(x=>x.related.includes(path));
  const relBtn=r=>`<button class="rel" data-rel="${esc(r)}">${esc(gShort(gByPath[r]))} <span class="p">${esc(r)}</span></button>`;
  $("#graphInfo").innerHTML=`<h3>${esc(p.title.replace(/ \\| maßklar$/,""))}</h3>
    <div class="p">${esc(p.path)} · ${esc(p.kind)}</div>
    <p><button class="primary" id="gOpenBtn">✎ Open in editor</button></p>
    <h4>Related pages it links to (${p.related.length})</h4>
    ${p.related.length?p.related.map(relBtn).join(""):'<p class="muted">None in content.</p>'}
    <h4>Pages linking here (${incoming.length})</h4>
    ${incoming.length?incoming.map(x=>relBtn(x.path)).join(""):'<p class="muted">None in content.</p>'}`;
  $("#gOpenBtn").onclick=()=>gOpen(path);
  document.querySelectorAll("#graphInfo [data-rel]").forEach(b=>b.onclick=()=>gSelect(b.dataset.rel,true));
  if(center){
    const pos=gLayout()[path];
    if(pos){gView.w=1100;gView.h=756;gView.x=pos.x-550;gView.y=pos.y-378;renderGraph();}
  }
}
function gOpen(path){$("#graphOverlay").classList.remove("open");closeOverlays();openPage(path);}
function renderGraphList(){
  const q=($("#graphQ").value||"").toLowerCase();
  const kinds=["Home","Tool","Guide","Scale page","Legal / info","Page"];
  $("#graphList").innerHTML=kinds.map(k=>{
    const items=gNodes.filter(p=>p.kind===k&&(!q||(p.title+" "+p.path).toLowerCase().includes(q)));
    if(!items.length)return "";
    return `<h3><span style="color:${G_COLORS[k]}">●</span> ${esc(k)} (${items.length})</h3>`+
      items.map(p=>`<button data-open="${esc(p.path)}"><b>${esc(gShort(p))}</b> · ${p.related.length} related<span class="p">${esc(p.path)}</span></button>`).join("");
  }).join("")||'<p class="muted">No pages match.</p>';
  document.querySelectorAll("#graphList [data-open]").forEach(b=>b.onclick=()=>gOpen(b.dataset.open));
}
function gZoom(f,cx,cy){
  const nw=Math.min(3200,Math.max(420,gView.w*f)),nh=nw*1650/2400;
  const px=cx==null?gView.x+gView.w/2:cx,py=cy==null?gView.y+gView.h/2:cy;
  gView.x=px-(px-gView.x)*(nw/gView.w);gView.y=py-(py-gView.y)*(nh/gView.h);
  gView.w=nw;gView.h=nh;renderGraph();
}
function initGraph(){
  const btn=document.createElement("button");btn.id="btnGraph";btn.textContent="🌐 Site map";
  $("#btnWrite").before(btn);btn.onclick=openGraph;
  $("#gClose").onclick=()=>$("#graphOverlay").classList.remove("open");
  $("#gModeGraph").onclick=()=>gSetMode("graph");
  $("#gModeList").onclick=()=>gSetMode("list");
  $("#gZoomIn").onclick=()=>gZoom(0.75);
  $("#gZoomOut").onclick=()=>gZoom(1.33);
  $("#gReset").onclick=()=>{gView={x:0,y:0,w:2400,h:1650};renderGraph();};
  $("#graphQ").addEventListener("input",()=>{renderGraph();renderGraphList();});
  $("#graphQ").addEventListener("keydown",e=>{
    if(e.key!=="Enter")return;
    const q=e.target.value.toLowerCase();
    const hit=gNodes.find(p=>(p.title+" "+p.path).toLowerCase().includes(q));
    if(hit){gSetMode("graph");gSelect(hit.path,true);}
  });
  const cv=$("#graphCanvas");let drag=null;
  cv.addEventListener("wheel",e=>{e.preventDefault();gZoom(e.deltaY>0?1.15:0.87);},{passive:false});
  cv.addEventListener("pointerdown",e=>{if(e.target.closest&&e.target.closest(".gNode"))return;drag={x:e.clientX,y:e.clientY,vx:gView.x,vy:gView.y};cv.setPointerCapture(e.pointerId);});
  cv.addEventListener("pointermove",e=>{
    if(!drag)return;
    const scale=gView.w/cv.clientWidth;
    gView.x=drag.vx-(e.clientX-drag.x)*scale;gView.y=drag.vy-(e.clientY-drag.y)*scale;
    $("#graphSvg").setAttribute("viewBox",`${gView.x} ${gView.y} ${gView.w} ${gView.h}`);
  });
  cv.addEventListener("pointerup",()=>drag=null);
  cv.addEventListener("pointercancel",()=>drag=null);
}
"""

admin = root / 'admin/index.html'
s = admin.read_text(encoding='utf-8')

def inject(s, marker, content, anchor, before=True):
    block = f"/*{marker}-START*/{content}/*{marker}-END*/" if marker == 'GRAPH-CSS' else \
            f"<!--{marker}-START-->{content}<!--{marker}-END-->" if marker == 'GRAPH-HTML' else \
            f"/*{marker}-START*/{content}/*{marker}-END*/"
    pat = re.compile(re.escape(block.split(content)[0]) + r'.*?' +
                     re.escape(block.split(content)[-1]), re.S)
    if pat.search(s):
        return pat.sub(lambda _: block, s, count=1)
    assert anchor in s, anchor
    return s.replace(anchor, (block + anchor) if before else (anchor + block), 1)

s = inject(s, 'GRAPH-CSS', CSS, '</style>')
s = inject(s, 'GRAPH-HTML', HTML, '<script>')
s = inject(s, 'GRAPH-JS', JS, 'async function init(){')
if 'initGraph();' not in s.split('GRAPH-JS-END')[-1]:
    s = s.replace('  initWritePanel();', '  initWritePanel();\n  initGraph();', 1)
admin.write_text(s, encoding='utf-8')
print('admin/index.html graph UI injected,', len(s), 'bytes')
