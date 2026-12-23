import os,re,sys,json,html
root,heading,more,n=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
posts=[]
for slug in os.listdir(os.path.join(root,'blog')):
    f=os.path.join(root,'blog',slug,'index.html')
    if not os.path.isfile(f): continue
    h=open(f,encoding='utf-8').read()
    m=re.search(r'"datePublished"\s*:\s*"([^"]+)"',h) or re.search(r'article:published_time" content="([^"]+)',h)
    t=re.search(r'<h1[^>]*>(.*?)</h1>',h,re.S); d=re.search(r'name="description" content="([^"]*)',h)
    if not (m and t): continue
    posts.append((m.group(1)[:10],slug,' '.join(re.sub('<[^>]+>',' ',t.group(1)).split()),html.unescape(d.group(1)) if d else ''))
posts.sort(reverse=True)
p=os.path.join(root,'index.html'); s=open(p,encoding='utf-8').read()
s=re.sub(r'<!--home-blog-->.*?<!--/home-blog-->','',s,flags=re.S)
items=''.join(f'<a href="/blog/{sl}/" style="display:grid;gap:8px;padding:20px;border:1px solid currentColor;border-color:rgba(127,127,127,.35);border-radius:10px;color:inherit;text-decoration:none"><span style="opacity:.7;font-size:.85em">{dt[8:10]}.{dt[5:7]}.{dt[:4]}</span><b style="line-height:1.3">{html.escape(t)}</b><span style="opacity:.8">{html.escape(ds)}</span></a>' for dt,sl,t,ds in posts[:n])
block=(f'<!--home-blog--><section class="section" id="blog-home" style="padding-block:48px"><div class="wrap"><h2>{heading}</h2>'
       f'<div style="display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));margin-top:20px">{items}</div>'
       f'<p style="margin-top:20px"><a href="/blog/">{more} →</a></p></div></section><!--/home-blog-->')
i=s.find('</main>'); assert i>0
s=s[:i]+block+s[i:]; open(p,'w',encoding='utf-8').write(s)
print(len(posts),'posts; inserted',[x[1] for x in posts[:n]])
