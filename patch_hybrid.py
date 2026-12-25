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
