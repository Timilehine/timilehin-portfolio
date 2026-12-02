#!/usr/bin/env python3
"""Builds the static site (./public) from the Version D design pages in ./source.
Usage: python3 tools/build.py
"""
import re, os, shutil, json, hashlib, glob, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=os.path.join(ROOT,'source'); OUT=os.path.join(ROOT,'public'); ASSETS_SRC=os.path.join(ROOT,'source','assets')
SITE='https://www.example.com'   # set real domain in vercel / below
cfg=json.load(open(os.path.join(ROOT,'site.config.json')))
SITE=cfg['siteUrl'].rstrip('/')
EXT={'image/jpeg':'jpg','image/png':'png','image/webp':'webp','video/mp4':'mp4'}

ROUTES={'Home-D':'/','D-Work':'/work/','D-About':'/about/','D-Services':'/services/','D-Contact':'/contact/'}
for f in glob.glob(SRC+'/D-Work-*.dc.html'):
    n=os.path.basename(f)[:-8]; ROUTES[n]='/work/'+n[len('D-Work-'):]+'/'
DESC={
 '/':'Timilehin Olaitan: book, editorial and print designer in Lagos, Nigeria. 12 years of books, catalogues, packaging and brand print for clients on five continents.',
 '/work/':'Selected book, catalogue, packaging and brand print projects by Timilehin Olaitan.',
 '/about/':'About Timilehin Olaitan, a Lagos-based book and editorial designer with 12 years of print experience.',
 '/services/':'Book design, editorial layout, catalogues, packaging and print-ready brand work.',
 '/contact/':'Start a project or book a free 15-minute call with Timilehin Olaitan.',
}
assets=json.load(open(os.path.join(SRC,'assets.json')))  # id -> filename

def fix_links(h):
    def link(m):
        name,frag=m.group(1),m.group(2) or ''
        return 'href="'+ROUTES.get(name,'/')+frag+'"'
    h=re.sub(r'href="(?:\./)?([\w-]+)\.dc\.html(#[\w-]*)?"',link,h)
    h=re.sub(r'/_blob/([a-f0-9]{32})',lambda m:'/assets/'+assets[m.group(1)],h)
    return h

DCLOGIC='''class DCLogic{constructor(){this.state={}}
setState(p){Object.assign(this.state,typeof p==='function'?p(this.state):p);if(this._render)this._render()}}'''

CAL_JS='''
  _render(){
    const v=this.renderVals(), $=(s)=>document.querySelector(s);
    const call=$('#call'); if(!call) return;
    call.setAttribute('data-when',v.calWhen||'');
    $('.cal-month').textContent=v.calMonthLabel;
    const navs=call.querySelectorAll('.cal-head .cal-nav');
    navs[0].disabled=v.calPrevDis; navs[1].disabled=v.calNextDis;
    navs[0].onclick=v.calPrev; navs[1].onclick=v.calNext;
    const grid=$('.cal-grid'); grid.textContent='';
    v.calDays.forEach(d=>{const b=document.createElement('button');b.type='button';b.className=d.cls;b.textContent=d.n;b.disabled=!!d.off;if(d.aria)b.setAttribute('aria-label',d.aria);b.onclick=d.pick;grid.appendChild(b)});
    call.querySelectorAll('.cal-month')[1].textContent=v.calDayLabel;
    $('.cal-tz-v').textContent=v.calTz;
    const times=$('.cal-times'); times.textContent=''; times.hidden=!v.calHasSlots;
    v.calSlots.forEach(t=>{const b=document.createElement('button');b.type='button';b.className=t.cls;b.textContent=t.label;b.onclick=t.pick;times.appendChild(b)});
    const em=$('.cal-empty'); em.hidden=!v.calNoSlots; em.textContent=v.calEmpty;
    $('.cal-sum').textContent=v.calSummary;
  }
'''

def convert(name,route):
    s=open(os.path.join(SRC,name+'.dc.html'),encoding='utf-8').read()
    title=re.search(r'<title>(.*?)</title>',s).group(1)
    title=re.sub(r'^D · ','',title)
    helmet=re.search(r'<helmet>(.*?)</helmet>',s,re.S).group(1)
    body=re.search(r'</helmet>(.*?)</x-dc>',s,re.S).group(1)
    js=re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>',s,re.S).group(1)
    is_contact=name=='D-Contact'
    if is_contact:
        # replace calendar template markup with static hooks
        a=body.index('<div class="cal-grid">'); 
        body=re.sub(r'<div class="cal-grid"><sc-for.*?</sc-for></div>','<div class="cal-grid"></div>',body,flags=re.S)
        body=re.sub(r'<sc-if value="\{\{calHasSlots\}\}".*?</sc-if>','<div class="cal-times" hidden></div>',body,flags=re.S)
        body=re.sub(r'<sc-if value="\{\{calNoSlots\}\}".*?</sc-if>','<div class="cal-empty"></div>',body,flags=re.S)
        body=body.replace('{{calTz}}','<span class="cal-tz-v"></span>')
        body=body.replace('data-when="{{calWhen}}"','data-when=""')
        body=body.replace(' onClick="{{calPrev}}" disabled="{{calPrevDis}}"','').replace(' onClick="{{calNext}}" disabled="{{calNextDis}}"','')
        body=body.replace('{{calMonthLabel}}','').replace('{{calDayLabel}}','').replace('{{calSummary}}','Pick a date, then a time that suits you.')
        assert '{{' not in body, re.findall(r'\{\{[^}]*\}\}',body)
        js=js.replace('  renderVals() {',CAL_JS+'\n  renderVals() {')
    body=fix_links(body); helmet=fix_links(helmet)
    canon=SITE+route
    desc=DESC.get(route) or ''
    if route.startswith('/work/') and route!='/work/':
        m=re.search(r'<h1[^>]*>(.*?)</h1>',body,re.S)
        desc=(re.sub(r'<[^>]+>',' ',m.group(1)) if m else title)
        desc=re.sub(r'\s+',' ',desc).strip()
        desc=desc+' — a project by Timilehin Olaitan, book and print designer.'
    img=re.search(r'src="(/assets/[^"]+\.(?:jpg|png|webp))"',body)
    og=SITE+img.group(1) if img else SITE+'/assets/og.jpg'
    t=title if 'Timilehin' in title else title+' | Timilehin Olaitan'
    head=f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#0A0A0A">
<meta property="og:type" content="website"><meta property="og:site_name" content="Timilehin Olaitan">
<meta property="og:title" content="{t}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<style>[hidden]{{display:none!important}}</style>
{helmet}'''
    script='<script>\n(function(){\n'+DCLOGIC+'\n'+js+'\nvar c=new Component();var go=function(){c.componentDidMount();if(c._render)c._render()};if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();})();\n</script>'
    return f'<!doctype html>\n<html lang="en">\n<head>\n{head}\n</head>\n<body>\n{body}\n{script}\n</body>\n</html>\n'

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT+'/assets')
    for f in os.listdir(ASSETS_SRC): shutil.copy(os.path.join(ASSETS_SRC,f),OUT+'/assets/'+f)
    shutil.copy(os.path.join(ROOT,'static','favicon.svg'),OUT)
    for n,route in ROUTES.items():
        html=convert(n,route)
        d=OUT+route; os.makedirs(d,exist_ok=True)
        open(d+'index.html','w',encoding='utf-8').write(html)
    urls=[SITE+r for r in ROUTES.values()]
    open(OUT+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc></url>\n' for u in urls)+'</urlset>\n')
    open(OUT+'/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    open(OUT+'/404.html','w').write(open(os.path.join(ROOT,'static','404.html')).read())
    print('built',len(ROUTES),'pages ->',OUT)
main()
