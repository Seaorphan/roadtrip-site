#!/usr/bin/env python3
"""DEMO ONLY (2026-12-01, v2 side-by-side): opening map -> click Chapter 1 -> route map draws -> Watch the film -> dummy video.
Wide screens: map left, five chapters stacked right. Phones: map, buttons, cards two across; clicking a card scrolls back up to the map.
Writes web/overview_flow.html (used by build_road_trip_demo.py only; the live site does not use it)."""
import os,base64,re,json,sys
LIVE=len(sys.argv)>1 and sys.argv[1]=='live'
W=os.path.expanduser('~/Documents/roadtrip-site/cinematic-render/web/')
t=open(W+'overview_template.html',encoding='utf-8').read()
css=re.search(r'<style>(.*?)</style>',t,re.S).group(1)
img=base64.b64encode(open(W+'overview.jpg','rb').read()).decode()
m=open(W+'index.html',encoding='utf-8').read()
m=m.replace('</style>','.top,.head,.chapters,.hint,.note{display:none!important}html,body{overflow:hidden;margin:0}.stage{aspect-ratio:2000/1493!important;width:100%!important;max-width:none!important}.stage img{object-fit:cover;object-position:left center}</style>',1)
m=m.replace('preserveAspectRatio="xMidYMid slice"','preserveAspectRatio="xMinYMid slice"')
vid='' if LIVE else base64.b64encode(open('/private/tmp/claude-501/dummy_film.mp4','rb').read()).decode()
extra='''
.shell{margin:0 auto}.shell .head,.shell .note{max-width:none}.wide{display:block;max-width:none}
.left{position:relative;width:100%}
.stage{position:relative;width:100%;margin:0;background:#000;overflow:hidden}
.stage>img{display:block;width:100%;height:auto}.stage.ch1>img{visibility:hidden}
.stage iframe{position:absolute;inset:0;width:100%;height:100%;border:0;display:none;background:#000}.stage.ch1 iframe{display:block}
.stage video{position:absolute;inset:0;width:100%;height:100%;background:#000;object-fit:contain;display:none;z-index:4}.stage.watching video{display:block}
.vnote{position:absolute;left:0;right:0;bottom:8px;text-align:center;font-size:12px;color:var(--muted);z-index:5;display:none}.stage.watching .vnote{display:block}
.ov{display:none;gap:10px;justify-content:center;flex-wrap:wrap;margin:14px 24px 0}.left.ch1 .ov{display:flex}
.ov button{font:600 15px Inter,sans-serif;border-radius:10px;padding:13px 18px;cursor:pointer;border:1px solid rgba(232,199,119,.55);background:transparent;color:var(--cream)}
.ov .gold{background:var(--gold);color:#1a1408;border-color:var(--gold)}
.ch.open{cursor:pointer;border-color:var(--gold);background:rgba(232,199,119,.09)}.ch.open:hover{background:rgba(232,199,119,.18)}.ch.sel{box-shadow:0 0 0 2px var(--gold) inset}
.chapters{grid-template-columns:1fr 1fr;gap:12px;margin-top:18px}
.ch{min-height:170px;padding:16px 12px;display:flex;flex-direction:column;align-items:center;text-align:center}
.ch .big{font:600 56px/0.9 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums;font-feature-settings:'lnum' 1;color:rgba(232,199,119,.9);margin:0 0 auto}.ch.tba .big{color:rgba(232,199,119,.4)}
.ch .n{margin-top:14px;font-size:11px}.ch h3{font-size:21px;margin:.4em 0 .2em}.ch p{font-size:12px}
@media(min-width:900px){
 .shell{--cap:max(380px,calc(var(--vh,900px) - 80px));width:min(100%,calc(var(--cap)*1.34 + 22px + 340px + 48px))}
 .wide{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:22px;max-width:none;padding:0 24px;align-items:stretch}
 .ov{position:absolute;top:14px;left:14px;margin:0;z-index:6;justify-content:flex-start}.ov button{background:rgba(8,10,8,.72);backdrop-filter:blur(4px);font-size:14px;padding:11px 16px}.ov .gold{background:var(--gold)}
 .side{position:relative}.chapters{position:absolute;inset:0;display:flex;flex-direction:column;gap:12px;margin:0;padding:0;max-width:none}
 .ch{flex:1;min-height:0;padding:0 12px;justify-content:center;container-type:size;overflow:hidden}
 .ch .big{font-size:max(22px,30cqh);line-height:.85;margin:0}.ch .n{margin-top:3cqh;font-size:max(9px,8.5cqh);line-height:1}.ch h3{margin:.15em 0 0;font-size:max(15px,17cqh);line-height:1.05}.ch p{margin:1.5cqh 0 0;font-size:max(9px,8.5cqh);line-height:1.1}
 @container (max-height:120px){.ch p{display:none}.ch .big{font-size:max(20px,26cqh)}}
}
'''
body='''<div class="top"><span><b>RTR</b> / THE ROAD TRIP REPORT</span><span>DEMO · NOT LIVE</span></div>
<div class="shell">
<div class="head"><small>THE JOURNEY</small><h1>Across Ukraine, one film at a time</h1><p>The whole ground the road trip covered, from the Danube delta to the northern border. Each chapter opens its own map when its film is released.</p></div>
<div class="wide" id="wide">
 <div class="left" id="left">
  <div class="stage" id="stage"><img alt="Painted aerial map of Ukraine, with the front line in gold and the border with Russia and Belarus in red" src="data:image/jpeg;base64,%s"><iframe id="mapframe" title="Chapter 1 map" scrolling="no"></iframe><video id="vid" controls playsinline preload="metadata" src="data:video/mp4;base64,%s"></video><div class="vnote">Demo video: a placeholder, not the real film.</div></div>
  <div class="ov" id="ov"><button id="back">&larr; Whole map</button><button class="gold" id="wbtn">&#9654; Watch the Chapter 1 film</button></div>
 </div>
 <div class="side"><div class="chapters">
  <div class="ch open" id="c1"><div class="big">1</div><div class="n">CHAPTER 1</div><h3>Vylkove to Kherson</h3><p>Click to open the map</p></div>
  <div class="ch tba"><div class="big">2</div><div class="n">CHAPTER 2</div><h3>To be announced</h3><p>&nbsp;</p></div>
  <div class="ch tba"><div class="big">3</div><div class="n">CHAPTER 3</div><h3>To be announced</h3><p>&nbsp;</p></div>
  <div class="ch tba"><div class="big">4</div><div class="n">CHAPTER 4</div><h3>To be announced</h3><p>&nbsp;</p></div>
  <div class="ch tba"><div class="big">5</div><div class="n">CHAPTER 5</div><h3>To be announced</h3><p>&nbsp;</p></div>
 </div></div>
</div>
<div class="note">Demo build. No cookies, no tracking, no adverts.</div>
</div>
'''%(img,vid)
if LIVE:
    body=body.replace('<div class="top"><span><b>RTR</b> / THE ROAD TRIP REPORT</span><span>DEMO · NOT LIVE</span></div>\n','').replace('Demo build. No cookies','No cookies')
    body=re.sub(r'<iframe id="mapframe".*?</div></div>\n  <div class="ov".*?</div>\n',  '</div>\n', body, flags=re.S)
    body=body.replace('<div class="ch open" id="c1"><div class="big">1</div><div class="n">CHAPTER 1</div><h3>Vylkove to Kherson</h3><p>Click to open the map</p></div>','<div class="ch soon" id="c1"><div class="big">1</div><div class="n">CHAPTER 1</div><h3>Coming soon</h3><p>Opens when the film is released.</p></div>')
js='''<script>
var MAP=%s;
function $(i){return document.getElementById(i)}
function vh(){var h=innerHeight;try{h=parent.innerHeight||h}catch(e){}document.documentElement.style.setProperty('--vh',h+'px')}vh();addEventListener('resize',vh);try{parent.addEventListener('resize',vh)}catch(e){}
function toMap(){setTimeout(function(){$('left').scrollIntoView({block:'start'})},250)}
var WATCH='&#9654; Watch the Chapter 1 film';
function stopFilm(){$('vid').pause();$('stage').classList.remove('watching');$('wbtn').innerHTML=WATCH}
function openCh(){$('mapframe').srcdoc=MAP;stopFilm();$('stage').classList.add('ch1');$('left').classList.add('ch1');$('wide').classList.add('ch1');$('c1').classList.add('sel');postH();toMap()}
function closeCh(){stopFilm();$('stage').classList.remove('ch1');$('left').classList.remove('ch1');$('wide').classList.remove('ch1');$('mapframe').srcdoc='';$('c1').classList.remove('sel');postH();toMap()}
$('c1').addEventListener('click',openCh);$('back').addEventListener('click',closeCh);
$('wbtn').addEventListener('click',function(){var s=$('stage');if(s.classList.contains('watching')){stopFilm()}else{s.classList.add('watching');$('wbtn').innerHTML='&#9664; Back to the map';var v=$('vid');v.currentTime=0;v.play().catch(function(){})}postH();toMap()});
</script>'''%json.dumps(m).replace('</','<\\/')
if LIVE:
    js=js[:js.index('var MAP=')]+js[js.index('function $(i)'):js.index('function toMap')]+'</script>'
post=t[t.index('<script>\nfunction postH'):]
out='<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<meta name="color-scheme" content="dark"><title>The Road Trip Report — demo</title>\n<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500;1,600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">\n<style>'+css+extra+'</style></head><body>\n'+body+js+'\n'+post
open(W+('overview.html' if LIVE else 'overview_flow.html'),'w',encoding='utf-8').write(out)
print(len(out))
