"""Pack docs/ into one HTML file that opens by double-clicking."""
import sys
t=open('docs/index.html',encoding='utf-8').read()
for f in ('maps.js','plan.js','lessons.js','actor.js'):
    a=f'<script src="{f}"></script>';assert t.count(a)==1
    s=open('docs/'+f,encoding='utf-8').read();assert '</script' not in s;t=t.replace(a,'<script>'+s+'</script>')
open(sys.argv[1],'w',encoding='utf-8').write(t)
