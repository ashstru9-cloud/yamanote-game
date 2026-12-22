import sys,shutil,os
ver=sys.argv[1];src='/tmp/csr/cold-smoke/dist';dst='/home/claude/yamanote-game/snow'
s=open(src+'/index.html',encoding='utf-8').read()
head='''<script>self.COLD_SMOKE=Object.assign(self.COLD_SMOKE||{},{lang:'zh'});</script>
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="雪迹"><link rel="manifest" href="manifest.json"><link rel="apple-touch-icon" href="icon.png">
<!-- 本页基于开源游戏《雪迹 Cold Smoke》（https://github.com/huiskylabs/cold-smoke），MIT 许可证，Copyright (c) 2026 Huisky。许可证全文见同目录 LICENSE.txt。改动：竖屏单手操作等。 -->
'''
i=s.index('<title>');s=s[:i]+head+s[i:]
s=s.rstrip()+'''
<div id="snowVer" style="position:fixed;z-index:99999;right:12px;bottom:calc(env(safe-area-inset-bottom) + 8px);color:#fff;opacity:.8;font:700 13px -apple-system,sans-serif;pointer-events:none;text-shadow:0 1px 2px #000">%s</div>
<script>/* (yamanote 竖屏) 滑行时，标题页上看不见的按钮不再挡住手指 */setInterval(function(){try{var u=__ski.m.UI,t=document.getElementById('title');if(!t)return;var run=u.state==='run';var bs=t.querySelectorAll('button,a,input');for(var i=0;i<bs.length;i++)bs[i].style.pointerEvents=run?'none':'';}catch(e){}},200);</script>
<script>if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});</script>
'''%ver
open(dst+'/index.html','w',encoding='utf-8').write(s)
for f in os.listdir(src+'/assets'):shutil.copy(src+'/assets/'+f,dst+'/assets/'+f)
sw=open(dst+'/sw.js').read()
import re
sw=re.sub(r"snowfield-v\d+","snowfield-"+ver,sw);open(dst+'/sw.js','w').write(sw)
print('injected',ver)
