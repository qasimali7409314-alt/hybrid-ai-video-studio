import pathlib, re, sys
root = pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'app-src')
changed=[]
for p in root.rglob('*'):
    if p.suffix.lower() not in ('.html','.js') or 'node_modules' in p.parts or 'platforms' in p.parts:
        continue
    s=p.read_text(errors='ignore'); o=s
    s=s.replace('(max 20)','(max 50)').replace('max 20','max 50')
    s=re.sub(r'\.slice\(0,\s*20\)', '.slice(0,50)', s)
    if p.name=='index.html' and 'qa-batch-cap' not in s:
        script="<script id='qa-batch-cap'>document.addEventListener('input',function(e){var t=e.target;if(t&&t.tagName=='TEXTAREA'&&t.placeholder.indexOf('futuristic')>-1){var lines=t.value.split('\\n');var n=0,out=[];for(var i=0;i<lines.length;i++){if(lines[i].trim()){n++;if(n>50)continue;}out.push(lines[i]);}var v=out.join('\\n');if(v!==t.value){t.value=v;}}},true);</script>"
        s=s.replace('</body>', script+'</body>') if '</body>' in s else s+script
    if s!=o:
        p.write_text(s); changed.append(str(p))
print('Patched:', changed)

# Free AI video services directory - free limits verified 25 Dec 2026 (limits change; check each site)
SERVICES=[
('AI Video Generation','Google Flow (Veo)','https://flow.google.com','50 free credits/day'),
('AI Video Generation','Dreamina (CapCut)','https://dreamina.capcut.com','120 credits/day (US free accounts; region varies)'),
('AI Video Generation','PixVerse','https://app.pixverse.ai','30 credits/day + 60 signup credits'),
('AI Video Generation','Kling AI','https://kling.ai','Free tier available; credits shown in app'),
('AI Video Generation','Runway','https://runwayml.com','125 one-time free credits'),
('AI Video Generation','Hailuo AI (MiniMax)','https://hailuoai.video','One-time free trial credits; no monthly refill'),
('AI Video Generation','Adobe Firefly','https://www.adobe.com/products/firefly.html','25 generative credits/month on free plan'),
('AI Video Generation','Leonardo AI (Motion)','https://leonardo.ai','150 fast tokens/day on free plan'),
('AI Video Generation','Krea AI','https://www.krea.ai','Free plan with limited daily generations'),
('AI Video Generation','Viggle AI','https://viggle.ai','Free plan with limited monthly credits'),
('AI Video Generation','LTX Studio','https://ltx.studio','Free plan with limited generations'),
('AI Video Generation','Meta AI / Vibes','https://www.meta.ai','Free; region varies'),
('AI Video Generation','Grok Imagine','https://grok.com','Free tier with limited generations'),
('AI Video Generation','Hugging Face Spaces (Wan etc.)','https://huggingface.co/spaces','Free shared GPU; queues apply'),
('AI Video Generation','Freepik AI','https://www.freepik.com','Free plan with limited AI generations'),
('Avatar and Text-to-Video','HeyGen','https://www.heygen.com','Free: 3 videos/month, 1 min, 720p, watermark'),
('Avatar and Text-to-Video','Synthesia','https://www.synthesia.io','Free: 10 min/month, watermark'),
('Avatar and Text-to-Video','D-ID','https://www.d-id.com','Free trial credits (about 5 min video)'),
('Avatar and Text-to-Video','Hedra','https://www.hedra.com','Free trial credits'),
('Avatar and Text-to-Video','Fliki','https://fliki.ai','Free: 3 min/month, 720p, watermark'),
('Avatar and Text-to-Video','Lumen5','https://lumen5.com','Free plan, watermark'),
('Avatar and Text-to-Video','Pictory','https://pictory.ai','Free trial'),
('Avatar and Text-to-Video','inVideo','https://invideo.io','Free plan, watermark'),
('Avatar and Text-to-Video','FlexClip','https://www.flexclip.com','Free plan with limited exports'),
('AI Video Editing','CapCut','https://www.capcut.com','Free editor; limited monthly AI credits'),
('AI Video Editing','Canva Video','https://www.canva.com','Free plan video editor'),
('AI Video Editing','Microsoft Clipchamp','https://clipchamp.com','Free editor with AI captions/voice'),
('AI Video Editing','VEED','https://www.veed.io','Free: 10 min/month, 720p, watermark'),
('AI Video Editing','Kapwing','https://www.kapwing.com','Free plan with limited exports, watermark'),
('AI Video Editing','Descript','https://www.descript.com','Free: 60 media min/month'),
('No Longer Free (verified)','Pika','https://pika.art','Free plan now 0 credits - paid only'),
('No Longer Free (verified)','Luma Dream Machine','https://lumalabs.ai','No free plan - paid only'),
]
import html as _h
_parts=['<section id="qa-free-services" style="font-family:sans-serif;padding:16px;max-width:900px;margin:auto"><h2>Free AI Video Services</h2><p>Free limits verified 25 Dec 2026. Limits change often - confirm on each site before use.</p>']
_cat=None
for _c,_n,_u,_l in SERVICES:
    if _c!=_cat:
        _cat=_c; _parts.append('<h3>'+_h.escape(_c)+'</h3>')
    _parts.append('<p><a href="'+_u+'" target="_blank" rel="noopener">'+_h.escape(_n)+'</a> - '+_h.escape(_l)+'</p>')
_parts.append('</section>')
_block=''.join(_parts)
for _p in root.rglob('index.html'):
    if 'node_modules' in _p.parts or 'platforms' in _p.parts:
        continue
    _s=_p.read_text(errors='ignore')
    if 'qa-free-services' not in _s:
        _s=_s.replace('</body>',_block+'</body>') if '</body>' in _s else _s+_block
        _p.write_text(_s); print('Services added:',_p)
