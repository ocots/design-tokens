const fs=require('fs');
const src=fs.readFileSync(process.argv[2],'utf8').replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,'');
const tops=[400,900,1500];
// three links; the second is in a list under the first, the third has an empty list under it
function page(scrollY, innerH, scrollH, opts){
  opts=opts||{};
  const cls=[new Set(['active']),new Set(),new Set()];
  const clicks=[], scrolls=[];
  const links=tops.map((t,i)=>({getAttribute:k=>k==='href'?'http://x/p.html#h'+i:'#old',setAttribute(){},
    classList:{toggle:(c,on)=>on?cls[i].add(c):cls[i].delete(c),contains:c=>cls[i].has(c)},
    addEventListener:(e,f)=>{ if(e==='click') clicks[i]=f; }}));
  const lists=[{prev:links[0],holds:[1]},{prev:links[2],holds:[]}].map(l=>{
    const set=new Set(['collapse']);
    return {previousElementSibling:l.prev,classList:{toggle:(c,on)=>on?set.add(c):set.delete(c)},_set:set,
      querySelector:()=>l.holds.some(i=>cls[i].has('active'))?{}:null};
  });
  const heads=tops.map(t=>({getBoundingClientRect:()=>({top:t-scrollY}),getClientRects:()=>[1]}));
  const listeners={};
  const nav={querySelectorAll:q=>q==='ul ul'?lists:links};
  global.window={innerHeight:innerH,pageYOffset:scrollY,pageXOffset:0,addEventListener:(e,f)=>{listeners[e]=f},
    scrollTo:o=>scrolls.push(o.top)};
  global.getComputedStyle=e=>e===heads[opts.target||0]||e===heads[1]||e===heads[2]?{scrollMarginTop:'0px'}:{scrollPaddingTop:'63px'};
  global.requestAnimationFrame=f=>f();
  global.document={documentElement:{scrollHeight:scrollH,dataset:opts.pinned?{ocotsNavbar:'pinned'}:{}},
    querySelector:q=>q==='#quarto-header'?{getBoundingClientRect:()=>({bottom:64,height:64})}:nav,
    getElementById:id=>heads[+id.slice(1)]};
  eval(src);
  return {active:cls.map(s=>s.has('active')),open:lists.map(l=>!l._set.has('collapse')),
    click(i){ let prevented=false;
      clicks[i]({button:0,preventDefault(){prevented=true;},currentTarget:links[i]});
      return {prevented,top:scrolls[scrolls.length-1]}; }};
}
const run=(y,h,s)=>page(y,h,s);
const out={top:run(0,700,2000).active,mid:run(850,700,2000).active,bottom:run(1300,700,2000).active,fits:run(0,700,600).active,
  open:{top:run(0,700,2000).open,mid:run(850,700,2000).open},
  // 900 is the section; the room above it is 63px; the bar that hides adds its 64px
  down:page(0,700,2000).click(1).top,
  downPinned:page(0,700,2000,{pinned:true}).click(1).top,
  up:page(1000,700,2000).click(1).top,
  nearTop:page(0,700,2000).click(0).top,
  bottomEnd:page(0,700,2000).click(2).top,
  highest:page(1000,700,3000).click(0).top};
console.log(JSON.stringify(out));
