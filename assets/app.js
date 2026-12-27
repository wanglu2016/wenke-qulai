'use strict';
const $=(q,e=document)=>e.querySelector(q),$$=(q,e=document)=>[...e.querySelectorAll(q)],NSV='http://www.w3.org/2000/svg';
const C=['#a5382a','#24598c','#20272a'],BAI='#eef1f0',HUI='#5c6866',XIAN='#b9c3bf',GN=['文史哲','社会科学','理工农医'];
function E(t,a,p,s){const e=document.createElementNS(NSV,t);for(const k in a||{})if(a[k]!=null)e.setAttribute(k,a[k]);if(s!=null)e.textContent=s;if(p)p.appendChild(e);return e}
const nf=n=>n>=1e8?(n/1e8).toFixed(2)+' 亿':n>=1e4?(n/1e4>=100?Math.round(n/1e4):(n/1e4).toFixed(1))+' 万':String(Math.round(n)),yr=y=>y<0?'前 '+(-y):String(y);
const jn=n=>nf(n)+(n>=1e4?'件':' 件');
const lerp=(xs,ys,x)=>{let i=xs.findIndex(v=>v>=x);if(i<0)return ys[ys.length-1];if(!i)return ys[0];const t=(x-xs[i-1])/(xs[i]-xs[i-1]);return ys[i-1]+(ys[i]-ys[i-1])*t};
/* 页眉页脚 */
const PG=[['index','水位'],['fenliu','分流'],['liuliang','流量'],['guangai','灌溉'],['shuizhi','水质'],['tike','题刻'],['shuoming','说明']];
(()=>{const me=document.body.dataset.p,h=document.createElement('header');h.className='top';h.innerHTML=`<a class="ming" href="index.html">文科去来</a><nav aria-label="页面">${PG.map(([f,n])=>`<a href="${f}.html"${f===me?' aria-current="page"':''}>${n}</a>`).join('')}</nav><a class="src" href="https://github.com/wanglu2016/wenke-qulai">源码与数据</a>`;document.body.prepend(h);
const f=document.createElement('footer');f.className='wrap';f.innerHTML='<p>《文科去来》，2026 年 12 月。数字的来历、算法和毛病都写在<a href="shuoming.html">说明</a>里。姊妹篇：<a href="https://wanglu2016.github.io/zhishi-jiangyu/">人类知识疆域图</a>、<a href="https://wanglu2016.github.io/zhexue-jiangyu/">哲学疆域图</a>。</p>';document.body.append(f)})();
/* 提示 */
const tip=document.createElement('div');tip.className='tip';tip.hidden=true;document.body.append(tip);
function showTip(ev,html){tip.innerHTML=html;tip.hidden=false;const w=tip.offsetWidth,h=tip.offsetHeight,x=ev.clientX,y=ev.clientY;tip.style.left=Math.max(6,Math.min(innerWidth-w-6,x+16+w>innerWidth?x-w-14:x+16))+'px';tip.style.top=Math.max(6,Math.min(innerHeight-h-6,y-h-12<6?y+18:y-h-12))+'px'}
const hideTip=()=>{tip.hidden=true};addEventListener('scroll',hideTip,{passive:true});
/* 随宽度重画 */
function draw(host,f){host=typeof host==='string'?$(host):host;if(!host)return;let w=0;const go=()=>{const n=host.clientWidth;if(!n||n===w)return;w=n;$$('svg',host).forEach(e=>e.remove());f(host,n)};new ResizeObserver(go).observe(host);go();return()=>{w=0;go()}}
let pid=0;
function svg(host,w,h,label){const s=E('svg',{viewBox:`0 0 ${w} ${h}`,width:w,height:h,role:'img','aria-label':label||''});host.appendChild(s);return s}
/* 拓片的麻点，盖在色块上 */
function ta(s,x,y,w,h,o){const id='ta'+(++pid),d=E('defs',{},s),p=E('pattern',{id,width:1024,height:1024,patternUnits:'userSpaceOnUse',patternTransform:`translate(${(pid*331)%1024} ${(pid*197)%1024})`},d);E('image',{href:'assets/ta.webp',width:1024,height:1024},p);return E('rect',{x,y,width:w,height:h,fill:`url(#${id})`,opacity:o??1,'pointer-events':'none'},s)}
/* 竖排刻字 */
function ke(g,s,x,y,z,fill,o){const t=E('g',{fill:fill||BAI,class:'kz','font-size':z,'text-anchor':'middle',opacity:o,'pointer-events':'none'},g);[...s].forEach((c,i)=>E('text',{x,y:y+z*.88+i*z*1.13,class:'kz'},t,c));return t}
/* 水尺：白底，黑色 E 字，一格一成 */
function chi(g,x,y0,y1,w,o={}){const H=y1-y0,k=E('g',{'pointer-events':'none'},g),ink=o.ink||'#20272a';E('rect',{x:x-w/2,y:y0-6,width:w,height:H+12,fill:'#fbfcfb',stroke:ink,'stroke-width':1.2},k);
for(let i=0;i<10;i++){const b=y1-H*i/10,u=H/10/10,L=x-w/2+3,Rr=x+w/2-3,m=(Rr-L);for(let j=0;j<5;j+=2)E('rect',{x:i%2?x-1:L,y:b-(j+1)*u,width:m/2+1,height:u,fill:i%2?'#a5382a':ink},k);E('rect',{x:i%2?Rr-m*.2:L,y:b-5*u,width:m*.2,height:5*u,fill:i%2?'#a5382a':ink},k);if(i)E('text',{x:i%2?L+m*.24:Rr-m*.24,y:b+(H/10>34?4:3),'font-size':Math.min(12,H/10*.36),'text-anchor':'middle',fill:ink,'font-weight':600},k,i*10)}return k}
/* 石鱼 */
function yu(g,x,y,k,flip,c){const f=E('g',{transform:`translate(${x} ${y}) scale(${flip?-k:k} ${k})`,fill:'none',stroke:c||BAI,'stroke-width':1.5/k*1.1,'stroke-linecap':'round','stroke-linejoin':'round','pointer-events':'none'},g);
E('path',{d:'M0 0C10-15 34-22 58-17C74-14 86-7 97-2L118-15C114-6 114 5 119 14L97 3C85 9 72 15 56 16C33 18 11 12 0 0Z'},f);E('path',{d:'M21-13C28-5 28 6 22 12M44-19C52-29 66-29 74-14M40 17C46 26 55 26 60 16M3 2C7 3 10 3 13 1'},f);E('circle',{cx:13,cy:-3.5,r:2.6},f);
for(let r=0;r<4;r++)for(let q=0;q<6;q++){const a=33+q*10+(r%2)*5,b=-10+r*6.6;if(a>84-Math.abs(b)*.7||a<30)continue;E('path',{d:`M${a} ${b-3}q5 3 0 6.4`},f)}E('path',{d:'M103-4L112-9M103 0L113 0M103 3L112 8'},f);return f}
/* 折线图 */
function lines(host,o){return draw(host,(el,w)=>{const nar=w<520,h=typeof o.h==='function'?o.h(w):(o.h||260),mr=o.mr??(nar?62:96),ml=o.ml??34,mt=14,mb=26,x0=o.xs[0],x1=o.xs[o.xs.length-1],y0=o.y0||0,y1=o.y1,X=v=>ml+(w-ml-mr)*(v-x0)/(x1-x0),Y=v=>mt+(h-mt-mb)*(1-(v-y0)/(y1-y0)),s=svg(el,w,h,o.label),u=o.u??'%';
for(const t of o.yt){E('line',{x1:ml,x2:w-mr,y1:Y(t),y2:Y(t),stroke:t===y0?'#20272a':XIAN,'stroke-width':1},s);E('text',{x:ml-6,y:Y(t)+4,'text-anchor':'end','font-size':12,fill:HUI},s,t+(t===o.yt[o.yt.length-1]?u:''))}
let lx=-99;for(const t of o.xt)if(X(t)<=w-mr+1&&X(t)-lx>40&&(lx=X(t)))E('text',{x:X(t),y:h-6,'text-anchor':t===x0?'start':'middle','font-size':12,fill:HUI},s,yr(t));
const ends=[];o.s.forEach(q=>{let d='',on=0;q.v.forEach((v,i)=>{if(v==null){on=0;return}const xx=q.x?q.x[i]:o.xs[i];d+=(on?'L':'M')+X(xx).toFixed(1)+' '+Y(v).toFixed(1);on=1});E('path',{d,fill:'none',stroke:q.c,'stroke-width':q.w||2.4,'stroke-dasharray':q.dash,'stroke-linejoin':'round','stroke-linecap':'round'},s);if(q.dot)q.v.forEach((v,i)=>v!=null&&E('circle',{cx:X(q.x?q.x[i]:o.xs[i]),cy:Y(v),r:4,fill:q.c,stroke:'#e3e8e6','stroke-width':2},s));if(q.n){let i=q.v.length-1;while(q.v[i]==null)i--;ends.push({t:q.n,y:Y(q.v[i]),x:X(q.x?q.x[i]:o.xs[i]),c:q.c})}});
ends.sort((a,b)=>a.y-b.y);const ys=ends.map(e=>e.y);for(let k=0;k<40;k++)for(let i=1;i<ys.length;i++){const d=ys[i]-ys[i-1];if(d<17){ys[i-1]-=(17-d)/2;ys[i]+=(17-d)/2}}ends.forEach((e,i)=>{E('rect',{x:w-mr+9,y:ys[i]-4,width:8,height:8,fill:e.c},s);E('text',{x:w-mr+21,y:ys[i]+4.5,'font-size':13,fill:'#20272a'},s,e.t)});
(o.ann||[]).forEach(a=>{if(nar&&a.wide)return;const ax=X(a.x),ay=Y(a.y),g=E('g',{'font-size':12.5,fill:'#20272a'},s),dy=a.dy??-26,dx=a.dx||0;E('line',{x1:ax,y1:ay+(dy<0?-5:5),x2:ax+dx,y2:ay+dy+(dy<0?5:-13),stroke:'#20272a','stroke-width':1},g);a.t.split('\n').forEach((l,i,A)=>E('text',{x:ax+dx,y:ay+dy+(dy<0?-(A.length-1-i)*16:i*16),'text-anchor':a.a||'middle'},g,l))});
if(o.xs.length>3&&!o.still){const cur=E('line',{y1:mt,y2:h-mb,stroke:'#20272a','stroke-width':1,visibility:'hidden'},s),hit=E('rect',{x:ml,y:0,width:w-ml-mr,height:h,fill:'transparent'},s);
const mv=ev=>{const r=s.getBoundingClientRect(),px=(ev.clientX-r.left)*w/r.width,v=x0+(px-ml)/(w-ml-mr)*(x1-x0);let i=0;o.xs.forEach((q,j)=>{if(Math.abs(q-v)<Math.abs(o.xs[i]-v))i=j});cur.setAttribute('x1',X(o.xs[i]));cur.setAttribute('x2',X(o.xs[i]));cur.setAttribute('visibility','visible');showTip(ev,`<b>${yr(o.xs[i])}</b><br>`+o.s.filter(q=>q.n&&!q.x&&q.v[i]!=null).map(q=>`<i style="background:${q.c}"></i>${q.n} ${(+q.v[i]).toFixed(o.k??1)}${u}`).join('<br>'))};hit.addEventListener('pointermove',mv);hit.addEventListener('pointerdown',mv);hit.addEventListener('pointerleave',()=>{hideTip();cur.setAttribute('visibility','hidden')})}
o.after&&o.after(s,X,Y,w,h)})}
/* 拓片式的层叠图：三种墨 */
function slab(host,o){return draw(host,(el,w)=>{const h=typeof o.h==='function'?o.h(w):(o.h||340),mb=26,n=o.xs.length,x0=o.xs[0],x1=o.xs[n-1],X=v=>w*(v-x0)/(x1-x0),H=h-mb,Y=v=>H*(1-v/100),s=svg(el,w,h,o.label);
E('rect',{width:w,height:H,fill:C[2]},s);const P=[o.v.map(v=>v[0]),o.v.map(v=>v[0]+v[1])];const ar=(lo,hi,c)=>E('path',{d:'M'+o.xs.map((x,i)=>X(x).toFixed(1)+' '+Y(hi[i]).toFixed(1)).join('L')+'L'+o.xs.map((x,i)=>X(x).toFixed(1)+' '+Y(lo[i]).toFixed(1)).reverse().join('L')+'Z',fill:c},s);
ar(P[0].map(()=>0),P[0],C[0]);ar(P[0],P[1],C[1]);ta(s,0,0,w,H);for(const q of P)E('path',{d:'M'+o.xs.map((x,i)=>X(x).toFixed(1)+' '+Y(q[i]).toFixed(1)).join('L'),fill:'none',stroke:BAI,'stroke-width':q===P[1]?2.4:1.2},s);
for(const t of o.xt)E('text',{x:X(t),y:h-6,'font-size':12,fill:HUI,'text-anchor':t===x0?'start':t===x1?'end':'middle'},s,yr(t));
(o.lab||[]).forEach(l=>E('text',{x:w*l[0],y:Y(l[1]),'font-size':w<520?16:20,class:'kz',fill:BAI},s,l[2]));
const cur=E('line',{y1:0,y2:H,stroke:BAI,'stroke-width':1.4,visibility:'hidden'},s),hit=E('rect',{width:w,height:H,fill:'transparent'},s),mv=ev=>{const r=s.getBoundingClientRect(),v=x0+(ev.clientX-r.left)/r.width*(x1-x0);let i=0;o.xs.forEach((q,j)=>{if(Math.abs(q-v)<Math.abs(o.xs[i]-v))i=j});cur.setAttribute('x1',X(o.xs[i]));cur.setAttribute('x2',X(o.xs[i]));cur.setAttribute('visibility','visible');showTip(ev,`<b>${yr(o.xs[i])}${o.suf||''}</b><br>`+GN.map((g,j)=>`<i style="background:${C[j]}"></i>${g} ${(j<2?o.v[i][j]:100-o.v[i][0]-o.v[i][1]).toFixed(1)}%`).join('<br>')+(o.nn?`<br>${o.nn(i)}`:''))};hit.addEventListener('pointermove',mv);hit.addEventListener('pointerdown',mv);hit.addEventListener('pointerleave',()=>{hideTip();cur.setAttribute('visibility','hidden')})})}
/* 单选 */
function pick(host,items,cb,cur){host=typeof host==='string'?$(host):host;host.className='xz';host.setAttribute('role','group');items.forEach(([v,n])=>{const b=document.createElement('button');b.type='button';b.textContent=n;b.setAttribute('aria-pressed',v===cur);b.onclick=()=>{$$('button',host).forEach(q=>q.setAttribute('aria-pressed',q===b));cb(v)};host.append(b)})}
const hov=(e,f)=>{e.addEventListener('pointermove',ev=>showTip(ev,f()));e.addEventListener('pointerdown',ev=>showTip(ev,f()));e.addEventListener('pointerleave',hideTip)};
const JIE=me=>`<div class="wrap jie">${[['fenliu','分流','谁在什么时候从文科里分出去，自立门户'],['liuliang','流量','写了多少，哪些门类在涨，哪些在落'],['guangai','灌溉','谁在用文科，又从文科拿走了什么'],['shuizhi','水质','独著、外语、旧书、经费：文科自己变了没有'],['tike','题刻','从哪里来，往哪里去']].filter(x=>x[0]!==me).map(([f,n,t])=>`<a href="${f}.html"><b>${n}</b><span>${t}</span></a>`).join('')}</div>`;
