#!/usr/bin/env python3
"""Builds the static site (./public) from the Version D design pages in ./source.
Usage: python3 tools/build.py
"""
import re, os, shutil, json, hashlib, glob, sys, html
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
 '/work/':'Book, catalogue, brochure, packaging and brand identity projects by Timilehin Olaitan, for publishers, manufacturers and brands in the US, UK, Europe, Africa and the UAE.',
 '/about/':'About Timilehin Olaitan, a Lagos-based book and editorial designer with 12+ years in print and digital design, 2,000+ projects delivered and a Top 1% rating on Fiverr.',
 '/services/':'Book cover and interior design, magazines, catalogues, packaging, brand identity and pitch decks, delivered as press-ready files for print and KDP.',
 '/contact/':'Send a project brief or book a free 15-minute call on Zoom or Google Meet with Timilehin Olaitan, book, editorial and print designer.',
}
TITLES={
 '/':'Timilehin Olaitan — Book, Editorial & Print Designer',
 '/work/':'Portfolio: Books, Catalogues & Packaging — Timilehin Olaitan',
 '/about/':'About Timilehin Olaitan — Book & Editorial Designer',
 '/services/':'Book Design, Catalogue & Packaging Services — Timilehin Olaitan',
 '/contact/':'Contact & Book a Free Call — Timilehin Olaitan',
}
assets=json.load(open(os.path.join(SRC,'assets.json')))  # id -> filename
_ss=os.path.join(SRC,'srcset.json'); SRCSET=json.load(open(_ss)) if os.path.exists(_ss) else {}  # from tools/make_variants.py

def responsive(h):
    """srcset from high-quality variants (original stays the largest), lazy-load all but the first two images, async decode."""
    n=[0]
    def img(m):
        tag=m.group(0); n[0]+=1
        src=re.search(r'src="/assets/([^"]+)"',tag)
        if src and src.group(1) in SRCSET and 'srcset=' not in tag:
            r=SRCSET[src.group(1)]
            ss=', '.join(f'/assets/v/{f} {w}w' for w,f in r['v'])+f', /assets/{src.group(1)} {r["w"]}w'
            tag=tag.replace('<img ',f'<img srcset="{ss}" sizes="(max-width: 760px) 100vw, 1400px" ',1)
        if 'decoding=' not in tag: tag=tag.replace('<img ','<img decoding="async" ',1)
        if 'loading=' not in tag and n[0]>2: tag=tag.replace('<img ','<img loading="lazy" ',1)
        return tag
    return re.sub(r'<img\b[^>]*>',img,h)

def fix_links(h):
    def link(m):
        name,frag=m.group(1),m.group(2) or ''
        return 'href="'+ROUTES.get(name,'/')+frag+'"'
    h=re.sub(r'href="(?:\./)?([\w-]+)\.dc\.html(#[\w-]*)?"',link,h)
    h=re.sub(r'/_blob/([a-f0-9]{32})',lambda m:'/assets/'+assets[m.group(1)],h)
    return h

DCLOGIC='''class DCLogic{constructor(){this.state={}}
setState(p){Object.assign(this.state,typeof p==='function'?p(this.state):p);if(this._render)this._render()}}'''

def convert(name,route):
    s=open(os.path.join(SRC,name+'.dc.html'),encoding='utf-8').read()
    title=re.search(r'<title>(.*?)</title>',s).group(1)
    title=re.sub(r'^D · ','',title)
    helmet=re.search(r'<helmet>(.*?)</helmet>',s,re.S).group(1)
    body=re.search(r'</helmet>(.*?)</x-dc>',s,re.S).group(1)
    js=re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>',s,re.S).group(1)
    assert '{{' not in body, (name, re.findall(r'\{\{[^}]*\}\}',body))
    body=responsive(fix_links(body)); helmet=fix_links(helmet)
    canon=SITE+route
    desc=DESC.get(route) or ''
    clean=lambda h:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',h))).strip()
    ld=[]
    if route.startswith('/work/') and route!='/work/':
        m=re.search(r'<h1[^>]*>(.*?)</h1>',body,re.S)
        name_=clean(m.group(1)) if m else title
        tag=re.search(r'<span class="hd-avail"[^>]*>(.*?)</span>',body,re.S)
        tag=clean(tag.group(1)).replace(' · ',' & ') if tag else 'Design'
        intro=re.search(r'<p class="hd-in d1"[^>]*>(.*?)</p>',body,re.S)
        desc=clean(intro.group(1)) if intro else name_
        if len(desc)<120: desc+=' Designed by Timilehin Olaitan, book and print designer.'
        base=tag.split(' & ')[0].split(' + ')[0].strip()
        base=base[:1].upper()+base[1:].replace('book','Book').replace('identity','Identity')
        if base.lower() in name_.lower():   # e.g. "… Brochure" + "Brochure" -> "… Brochure Design"
            title=name_ if name_.lower().endswith(('identity','design')) else f'{name_} Design'
        else:
            title=f'{name_} — {base}' + ('' if base.endswith(('Identity','Design')) else ' Design')
        yr=re.search(r'<b>Year</b><span>(\d{4})',body)
        ld.append({'@context':'https://schema.org','@type':'CreativeWork','name':name_,'description':desc,'url':canon,
                   'genre':tag,'creator':{'@type':'Person','name':'Timilehin Olaitan','url':SITE+'/'},
                   **({'dateCreated':yr.group(1)} if yr else {})})
    else:
        title=TITLES.get(route,title)
    if route=='/':
        ld.append({'@context':'https://schema.org','@type':'Person','name':'Timilehin Olaitan','url':SITE+'/',
                   'jobTitle':'Book, editorial and print designer','image':SITE+'/assets/og.jpg',
                   'address':{'@type':'PostalAddress','addressLocality':'Lagos','addressCountry':'NG'},
                   'knowsAbout':['Book design','Editorial design','Catalogue design','Packaging design','Brand identity','Typesetting','Print production'],
                   'sameAs':['https://www.behance.net/timilehine','https://www.linkedin.com/in/timilehino','https://x.com/Timilehine_ft','https://www.instagram.com/dr.timilehin/']})
        ld.append({'@context':'https://schema.org','@type':'WebSite','name':'Timilehin Olaitan','url':SITE+'/'})
    # share image: first jpg/png on the page (some platforms reject WebP), else the portrait
    img=re.search(r'src="(/assets/[^"]+\.(?:jpg|jpeg|png))"',body)
    og=SITE+img.group(1) if (img and route.startswith('/work/') and route!='/work/') or (img and route in ('/work/','/services/')) else SITE+'/assets/og.jpg'
    for d in ld:
        if d.get('@type')=='CreativeWork': d['image']=og
        if d.get('image') is None: d.pop('image',None)
    t=title if 'Timilehin' in title else title+' | Timilehin Olaitan'
    desc=html.escape(desc,quote=True)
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
{''.join('<script type="application/ld+json">'+json.dumps(d,ensure_ascii=False)+'</script>' for d in ld)}
{helmet}'''
    vidjs=("<script>(function(){var v=[].slice.call(document.querySelectorAll('video[autoplay]'));if(!v.length||!('IntersectionObserver' in window))return;"
           "var io=new IntersectionObserver(function(es){es.forEach(function(e){var x=e.target;if(e.isIntersecting){var p=x.play();if(p&&p.catch)p.catch(function(){});}else x.pause();});},{rootMargin:'200px 0px'});"
           "v.forEach(function(x){io.observe(x);});})();</script>\n")
    script=vidjs+'<script>\n(function(){\n'+DCLOGIC+'\n'+js+'\nvar c=new Component();var go=function(){c.componentDidMount();if(c._render)c._render()};if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();})();\n</script>'
    return f'<!doctype html>\n<html lang="en">\n<head>\n{head}\n</head>\n<body>\n{body}\n{script}\n</body>\n</html>\n'

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT+'/assets')
    shutil.copytree(ASSETS_SRC,OUT+'/assets',dirs_exist_ok=True)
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
