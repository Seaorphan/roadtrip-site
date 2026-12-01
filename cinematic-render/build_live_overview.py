#!/usr/bin/env python3
"""Builds the live Road Trip page (dist/index.html) from the currently live page:
opens on the whole-area painted map + chapter cards, hides the old satellite map, field reports,
updates and safety notice (trip is over). 2026-12-01. Backup of the old page: backups/index-live-before-overview-2026-12-01.html"""
import os, html as H
R=os.path.expanduser('~/Documents/roadtrip-site/')
base=open(R+'backups/index-live-before-overview-2026-12-01.html',encoding='utf-8').read()
ov=open(R+'cinematic-render/web/overview.html',encoding='utf-8').read()
def swap(old,new):
    global base
    assert base.count(old)>=1, old[:60]
    base=base.replace(old,new,1)
frame=H.escape(ov,quote=True)
block=('<section class="cinematic" id="cinematic" aria-label="The journey, chapter by chapter" style="margin:0 0 28px">'
 '<iframe title="The journey" srcdoc="'+frame+'" style="display:block;width:100%;height:760px;border:0;background:#0b0f0d" scrolling="no" loading="eager"></iframe>'
 '<script>addEventListener("message",function(e){var h=e.data&&e.data.rtrH;if(h){var f=document.querySelector("#cinematic iframe");if(f&&e.source===f.contentWindow)f.style.height=h+"px"}})</script></section>')
swap('<section class="journey" id="journey">',block+'<section class="journey" id="journey">')
swap('</head>','<style>#journey,#reports,#updates,.story-panel,.security,a[href="#reports"]{display:none!important}</style></head>')
base=base.replace('href="#journey"','href="#cinematic"')
import base64
tc=open(R+'source/team-car.jpg','rb').read()
base=base.replace('src="team-car.jpg"','src="data:image/jpeg;base64,'+base64.b64encode(tc).decode()+'"') if False else base
open(R+'dist/index.html','w',encoding='utf-8').write(base)
print('built',len(base))
