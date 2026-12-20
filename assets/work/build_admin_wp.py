#!/usr/bin/env python3
"""Admin self-sustaining upgrade: publish/schedule/SEO/media/revisions.

Patches admin/index.html (idempotent), writes admin/media.json,
extends check_reports.py to [Admin publish], and applies Hasnan's
simpler hub intro idea in clean German (fact-checked: ratio wording,
1 cm at 1:25.000 = 250 m). His uploaded draft was pre-fix mixed
EN/DE; corrected hub text from c383aa9 stays.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def rep(s, old, new, name):
    if new in s:
        return s
    assert s.count(old) == 1, f"{name}: found {s.count(old)}"
    return s.replace(old, new)

# --- hub intro: his plain idea, clean German, facts unchanged ---
hub = ROOT / "massstabsrechner/index.html"
h = hub.read_text(encoding="utf-8")
old_intro = "Ein Maßstab ist das <strong>Verhältnis zwischen Zeichnung und Wirklichkeit</strong>. Meist ist das eine Verkleinerung: Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Echte Länge = Plan-Länge × Maßstabszahl."
new_intro = "Ein Maßstab sagt dir, wie groß etwas auf dem Papier ist und wie groß es in echt ist. Das ist das <strong>Verhältnis zwischen Zeichnung und Wirklichkeit</strong>, meist eine Verkleinerung: Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Echte Länge = Plan-Länge × Maßstabszahl."
h = rep(h, old_intro, new_intro, "hub intro")
old_sum = "Ein Maßstab ist das Verhältnis zwischen Zeichnung und Wirklichkeit. Meist ist das eine Verkleinerung: Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Echte Länge = Plan-Länge × Maßstabszahl."
new_sum = "Ein Maßstab sagt dir, wie groß etwas auf dem Papier ist und wie groß es in echt ist. Das ist das Verhältnis zwischen Zeichnung und Wirklichkeit, meist eine Verkleinerung: Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Echte Länge = Plan-Länge × Maßstabszahl."
h = rep(h, old_sum, new_sum, "hub summary")
hub.write_text(h, encoding="utf-8")

# EN dictionary for the new strings (audit must stay missing German: 0)
langp = ROOT / "assets/lang-en.json"
lang = json.loads(langp.read_text(encoding="utf-8"))
lang["Ein Maßstab sagt dir, wie groß etwas auf dem Papier ist und wie groß es in echt ist. Das ist das"] = \
    "A scale tells you how big something is on paper and how big it is in real life. That is the"
lang["Verhältnis zwischen Zeichnung und Wirklichkeit"] = "ratio between the drawing and reality"
lang[", meist eine Verkleinerung: Bei 1:25.000 ist 1 cm auf der Karte 250 m in echt. Echte Länge = Plan-Länge × Maßstabszahl."] = \
    ", usually a reduction: at 1:25,000, 1 cm on the map is 250 m in real life. Real length = plan length × scale number."
lang[new_sum] = ("A scale tells you how big something is on paper and how big it is in real life. "
                 "That is the ratio between the drawing and reality, usually a reduction: at 1:25,000, "
                 "1 cm on the map is 250 m in real life. Real length = plan length × scale number.")
langp.write_text(json.dumps(lang, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

# --- media library manifest ---
media = []
for p in sorted((ROOT / "assets").rglob("*")):
    if p.suffix.lower() in (".webp", ".jpg", ".jpeg", ".png") and "social" not in p.parts \
            and "profile" not in p.name and "og-image" not in p.name:
        media.append(str(p.relative_to(ROOT)))
(ROOT / "admin/media.json").write_text(json.dumps(media, indent=1) + "\n", encoding="utf-8")

# --- check_reports: publish issues too ---
cr = ROOT / "admin/check_reports.py"
c = cr.read_text(encoding="utf-8")
c = rep(c, 'PREFIX = "[Admin report]"',
        'PREFIXES = ("[Admin report]", "[Admin publish]")', "prefixes")
c = rep(c, 'if not issue.get("title", "").startswith(PREFIX):',
        'if not issue.get("title", "").startswith(PREFIXES):', "prefix check")
cr.write_text(c, encoding="utf-8")

# --- admin UI ---
ap = ROOT / "admin/index.html"
a = ap.read_text(encoding="utf-8")

a = rep(a, "#settings input[type=text],#settings textarea{width:100%;padding:9px;border:1px solid var(--line);border-radius:8px;font:inherit}",
"""#settings input[type=text],#settings textarea,#settings select,#settings input[type=datetime-local],#settings input[type=number]{width:100%;padding:9px;border:1px solid var(--line);border-radius:8px;font:inherit;background:#fff}
#settings .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:4px 16px}
#seoChecks{font-size:14px;margin-top:8px}#seoChecks li{margin:2px 0}
#mediaGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(110px,1fr));gap:8px;max-height:260px;overflow:auto;margin-top:8px}
#mediaGrid button{padding:4px;text-align:left}#mediaGrid img{width:100%;height:64px;object-fit:cover;border-radius:6px;display:block}
#mediaGrid .mn{font-size:11px;word-break:break-all;color:var(--muted)}
#mediaGrid button.on{outline:3px solid var(--blue)}
#revList{font-size:14px}#revList button{margin:2px 4px 2px 0}""", "css")

# wp state defaults + restore
a = rep(a, """    blocks:[...main.children].map(el=>({html:el.outerHTML,flag:false,note:""})),
    pageFlag:false,pageNote:""};""",
"""    blocks:[...main.children].map(el=>({html:el.outerHTML,flag:false,note:""})),
    pageFlag:false,pageNote:"",wp:defaultWp()};""", "wp default open")
a = rep(a, "Object.assign(cur,{title:j.title,meta:j.meta,blocks:j.blocks,pageFlag:j.pageFlag,pageNote:j.pageNote});",
        "Object.assign(cur,{title:j.title,meta:j.meta,blocks:j.blocks,pageFlag:j.pageFlag,pageNote:j.pageNote,wp:Object.assign(defaultWp(),j.wp||{})});", "wp restore")
a = rep(a, "localStorage.setItem(key,JSON.stringify({title:cur.title,meta:cur.meta,slug:cur.slug,blocks:cur.blocks,pageFlag:cur.pageFlag,pageNote:cur.pageNote,saved:new Date().toISOString()}));",
        "localStorage.setItem(key,JSON.stringify({title:cur.title,meta:cur.meta,slug:cur.slug,blocks:cur.blocks,pageFlag:cur.pageFlag,pageNote:cur.pageNote,wp:cur.wp,saved:new Date().toISOString()}));", "wp save")

# settings panel fields
a = rep(a, """    <label>Meta description</label><textarea id="fMeta" rows="2">${esc(cur.meta)}</textarea>
    <div class="row">""",
"""    <label>Meta description</label><textarea id="fMeta" rows="2">${esc(cur.meta)}</textarea>
    <div class="grid">
      <div><label>Status</label><select id="wpStatus">
        <option value="draft">Draft</option><option value="scheduled">Scheduled</option><option value="publish">Publish (experiments)</option></select></div>
      <div><label>Schedule date/time</label><input type="datetime-local" id="wpWhen"></div>
      <div><label>Category</label><select id="wpCat">
        <option>Maßstab</option><option>Rechner</option><option>Ratgeber</option><option>Finanzen</option><option>Gesundheit</option><option>Alltag</option></select></div>
      <div><label>Tags (comma separated)</label><input type="text" id="wpTags" placeholder="maßstab, karte, modellbau"></div>
      <div><label>Menu label</label><input type="text" id="wpMenu" placeholder="Label in nav / overview"></div>
      <div><label>Menu order</label><input type="number" id="wpOrder" min="0" step="1"></div>
      <div><label>Focus keyword (SEO)</label><input type="text" id="wpKw" placeholder="e.g. maßstabsrechner"></div>
      <div><label>Featured image</label><input type="text" id="wpFeat" placeholder="assets/... (pick below)"></div>
    </div>
    <label>Media library - click an image, then insert it</label>
    <input type="search" id="mediaQ" placeholder="Search images..." style="width:100%;padding:9px;border:1px solid var(--line);border-radius:8px;font:inherit">
    <div id="mediaGrid" class="muted">Loading media...</div>
    <label>Image alt text</label><input type="text" id="mediaAlt" placeholder="Describe the image in German">
    <div class="row">
      <button id="mediaInsert">Insert image as new section</button>
      <button id="mediaFeatured">Use as featured image</button>
    </div>
    <ul id="seoChecks"></ul>
    <label>Revisions (saved in this browser)</label>
    <div id="revList"></div>
    <div class="row">
      <button id="revSave">Save revision now</button>
      <button id="btnBundle">Export bundle (JSON)</button>
      <button id="btnPublish" class="primary">🚀 Publish / schedule via Turtle</button>
    </div>
    <p class="muted" style="font-size:14px">Publish sends your exact text + these settings to Turtle (GitHub issue, your login, one Submit click). Turtle fact-checks, fixes human flow + semantic/LSI keywords, applies to experiments and commits - no export, no upload from you. Scheduled = Turtle holds it until that date/time. A static page cannot write to GitHub itself and no token is stored here; that one Submit click is the secure login.</p>
    <div class="row">""", "settings fields")

a = rep(a, '$("#btnSettings").onclick=()=>set.classList.toggle("open");',
        '$("#btnSettings").onclick=()=>{set.classList.toggle("open");if(set.classList.contains("open"))initWpPanel();};', "settings open")
a = rep(a, "  updateFlagCount();\n  renderStage();\n}",
        "  updateFlagCount();\n  renderStage();\n  if(set.classList.contains(\"open\"))initWpPanel();\n}", "wp refill after rebuild")
a = rep(a, '<button id="btnSettings">Page settings</button>',
        '<button id="btnSettings">Publish / SEO / Media</button>', "settings label")

# feedback carries wp settings
a = rep(a, 'const lines=["# Feedback: "+(cur.isNew?"new article "+(cur.slug||""):cur.path),"","Title: "+cur.title,"Date: "+new Date().toISOString().slice(0,10),""];',
"""const lines=["# Feedback: "+(cur.isNew?"new article "+(cur.slug||""):cur.path),"","Title: "+cur.title,"Date: "+new Date().toISOString().slice(0,10),""];
  const wp=cur.wp||defaultWp();
  lines.push("## Publish settings","","Status: "+wp.status+(wp.status==="scheduled"&&wp.when?" for "+wp.when:""),
    "Category: "+wp.category,"Tags: "+(wp.tags||"-"),"Menu: "+(wp.menuLabel||"-")+" (order "+(wp.menuOrder||"-")+")",
    "Focus keyword: "+(wp.keyword||"-"),"Featured image: "+(wp.featured||"-"),"");""", "feedback wp")

# publish function + wp helpers, inserted before copyFeedback
helpers = r'''
/* ---------- WordPress-style publish / SEO / media / revisions ---------- */
function defaultWp(){return {status:"draft",when:"",category:"Maßstab",tags:"",menuLabel:"",menuOrder:"",keyword:"",featured:""};}
let mediaList=null,mediaPick="";
async function initWpPanel(){
  if(!cur)return;cur.wp=Object.assign(defaultWp(),cur.wp||{});
  const w=cur.wp,set=(id,v)=>{const e=$(id);if(e)e.value=v||"";};
  set("#wpStatus",w.status);set("#wpWhen",w.when);set("#wpCat",w.category);set("#wpTags",w.tags);
  set("#wpMenu",w.menuLabel);set("#wpOrder",w.menuOrder);set("#wpKw",w.keyword);set("#wpFeat",w.featured);
  const bind=(id,key)=>{const e=$(id);if(e)e.oninput=()=>{cur.wp[key]=e.value;saveDraft();seoChecks();};};
  bind("#wpStatus","status");bind("#wpWhen","when");bind("#wpCat","category");bind("#wpTags","tags");
  bind("#wpMenu","menuLabel");bind("#wpOrder","menuOrder");bind("#wpKw","keyword");bind("#wpFeat","featured");
  $("#btnPublish").onclick=publishViaTurtle;
  $("#btnBundle").onclick=exportBundle;
  $("#revSave").onclick=()=>{saveRevision();renderRevisions();};
  $("#mediaInsert").onclick=insertMedia;
  $("#mediaFeatured").onclick=()=>{if(!mediaPick){alert("Pick an image first.");return;}
    cur.wp.featured=mediaPick;$("#wpFeat").value=mediaPick;saveDraft();seoChecks();};
  $("#mediaQ").oninput=renderMedia;
  if(!mediaList){try{mediaList=await (await fetch(new URL("media.json",location.href))).json();}
    catch(e){mediaList=[];}}
  renderMedia();renderRevisions();seoChecks();
}
function renderMedia(){
  const g=$("#mediaGrid");if(!g||!mediaList)return;
  const q=($("#mediaQ")?.value||"").toLowerCase();
  const rows=mediaList.filter(m=>!q||m.toLowerCase().includes(q)).slice(0,120);
  g.innerHTML=rows.length?rows.map(m=>
    `<button data-media="${esc(m)}" class="${m===mediaPick?"on":""}"><img loading="lazy" src="${esc(new URL(m,ROOT).href)}" alt=""><span class="mn">${esc(m.split("/").pop())}</span></button>`).join("")
    :"No images match.";
  g.querySelectorAll("[data-media]").forEach(b=>b.onclick=()=>{mediaPick=b.dataset.media;renderMedia();});
}
function relAsset(p){
  const depth=cur.isNew?2:Math.max(0,(cur.path.match(/\//g)||[]).length);
  return "../".repeat(depth)+p;
}
function insertMedia(){
  if(!mediaPick){alert("Pick an image from the media library first.");return;}
  syncFromStage();pushUndo();
  const alt=$("#mediaAlt")?.value.trim()||mediaPick.split("/").pop().replace(/[-_]/g," ").replace(/\.\w+$/,"");
  const html=`<section class="section"><figure class="figure"><img src="${esc(relAsset(mediaPick))}" alt="${esc(alt)}" loading="lazy"><figcaption>${esc(alt)}</figcaption></figure></section>`;
  cur.blocks.push({html,flag:false,note:""});
  saveDraft(true);renderWork(false);
  alert("Image inserted as a new section at the end. Drag it where it belongs.");
}
function seoChecks(){
  const ul=$("#seoChecks");if(!ul||!cur)return;
  syncFromStage();
  const text=cur.blocks.map(b=>blockText(b.html)).join(" ");
  const words=text.split(/\s+/).filter(Boolean).length;
  const kw=(cur.wp?.keyword||"").trim().toLowerCase();
  const h1=(text.match(/^.*$/m)||[""])[0];
  const checks=[
    ["Title "+cur.title.length+" chars (aim 30-60)",cur.title.length>=30&&cur.title.length<=60],
    ["Meta "+cur.meta.length+" chars (aim 120-160)",cur.meta.length>=120&&cur.meta.length<=160],
    ["Words on page: "+words,words>=300],
    kw?["Focus keyword in title",cur.title.toLowerCase().includes(kw)]:["Set a focus keyword for keyword checks",false],
    kw?["Focus keyword in meta",cur.meta.toLowerCase().includes(kw)]:null,
    kw?["Focus keyword in text ("+(text.toLowerCase().split(kw).length-1)+"x)",text.toLowerCase().includes(kw)]:null,
    ["Featured image set",!!cur.wp?.featured],
    ["Category + tags set",!!(cur.wp?.category&&cur.wp?.tags)],
  ].filter(Boolean);
  ul.innerHTML=checks.map(c=>`<li>${c[1]?"✅":"⚠️"} ${esc(c[0])}</li>`).join("");
}
function revKey(){return "massklar-admin:rev:"+(cur.isNew?"new-article":cur.path);}
function getRevisions(){try{return JSON.parse(localStorage.getItem(revKey())||"[]");}catch(e){return[];}}
function saveRevision(){
  if(!cur)return;syncFromStage();
  const revs=getRevisions();
  revs.unshift({saved:new Date().toISOString(),title:cur.title,meta:cur.meta,blocks:cur.blocks,wp:cur.wp});
  localStorage.setItem(revKey(),JSON.stringify(revs.slice(0,10)));
  $("#saveState").textContent="Revision saved "+new Date().toLocaleTimeString();
}
function renderRevisions(){
  const el=$("#revList");if(!el||!cur)return;
  const revs=getRevisions();
  el.innerHTML=revs.length?revs.map((r,i)=>
    `<button data-rev="${i}">Restore ${esc(new Date(r.saved).toLocaleString())}</button>`).join("")
    :'<span class="muted">No revisions yet. Autosave keeps your draft; save a revision before big changes.</span>';
  el.querySelectorAll("[data-rev]").forEach(b=>b.onclick=()=>{
    const r=revs[+b.dataset.rev];if(!r)return;
    if(!confirm("Restore revision from "+new Date(r.saved).toLocaleString()+"? Current draft is replaced."))return;
    Object.assign(cur,{title:r.title,meta:r.meta,blocks:r.blocks,wp:Object.assign(defaultWp(),r.wp||{})});
    saveDraft(true);renderWork(false);
  });
}
function exportBundle(){
  if(!cur){alert("Open a page first.");return;}
  syncFromStage();
  const doc=buildDoc(true);doc.querySelector("base")?.remove();
  const bundle={path:cur.isNew?"ratgeber/"+(cur.slug||"")+"/index.html":cur.path,
    title:cur.title,meta:cur.meta,wp:cur.wp,feedback:feedbackText(),
    html:"<!DOCTYPE html>\n"+doc.documentElement.outerHTML+"\n"};
  download((cur.isNew?(cur.slug||"new-article"):cur.path.replace(/\//g,"__"))+"-bundle.json",
    JSON.stringify(bundle,null,1),"application/json");
}
function publishViaTurtle(){
  if(!cur){alert("Open a page first.");return;}
  syncFromStage();saveRevision();
  const w=cur.wp||defaultWp();
  if(w.status==="scheduled"&&!w.when){alert("Pick a schedule date/time first.");return;}
  if(cur.isNew&&!(cur.slug||"").match(/^[a-z0-9-]+$/)){alert("Give the new article a slug first.");return;}
  const where=cur.isNew?"new article "+(cur.slug||""):cur.path;
  const title="[Admin publish] "+where+" - "+w.status+(w.status==="scheduled"?" "+w.when:"");
  let body=feedbackText()+"\n---\nPublish request from the maßklar editor (experiments). Turtle: "+
    (w.status==="scheduled"?"hold until "+w.when+", then ":"")+
    "fact-check my exact text above, correct mistakes keeping human flow, cross-check semantic and LSI keywords, apply category/tags/menu/featured image, QA desktop+phone, commit to experiments only, report back in chat with links. Never main without my separate call.\n";
  if(body.length>6000)body=body.slice(0,5900)+"\n\n[Trimmed to fit the link. Full text is in my editor draft - ask me only if a changed section is missing.]\n";
  window.open("https://github.com/Codeshifter-git/massklar-experiments/issues/new?title="+
    encodeURIComponent(title)+"&body="+encodeURIComponent(body),"_blank","noopener");
}
'''
a = rep(a, "async function copyFeedback(){", helpers + "async function copyFeedback(){", "helpers")

a = rep(a, '    pageFlag:false,pageNote:"",\n    blocks:[',
        '    pageFlag:false,pageNote:"",wp:defaultWp(),\n    blocks:[', "new article wp")
a = rep(a, "Object.assign(cur,{title:j.title,meta:j.meta,slug:j.slug,blocks:j.blocks,pageFlag:j.pageFlag,pageNote:j.pageNote});",
        "Object.assign(cur,{title:j.title,meta:j.meta,slug:j.slug,blocks:j.blocks,pageFlag:j.pageFlag,pageNote:j.pageNote,wp:Object.assign(defaultWp(),j.wp||{})});", "new article wp restore")

ap.write_text(a, encoding="utf-8")
print("media", len(media), "admin patched")
