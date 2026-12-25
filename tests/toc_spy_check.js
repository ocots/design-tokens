const fs=require('fs');
const src=fs.readFileSync(process.argv[2],'utf8').replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,'');
function run(scrollY, innerH, scrollH, tops){
  const cls=[new Set(['active']),new Set(),new Set()];
  const links=tops.map((t,i)=>({getAttribute:k=>k==='href'?'http://x/p.html#h'+i:'#old',setAttribute(){},classList:{toggle:(c,on)=>on?cls[i].add(c):cls[i].delete(c)},addEventListener(){}}));
  const heads=tops.map(t=>({getBoundingClientRect:()=>({top:t-scrollY}),getClientRects:()=>[1]}));
  const listeners={};
  global.window={innerHeight:innerH,pageYOffset:scrollY,addEventListener:(e,f)=>{listeners[e]=f}};
  global.requestAnimationFrame=f=>f();
  global.document={documentElement:{scrollHeight:scrollH},
    querySelector:q=>q==='#quarto-header'?{getBoundingClientRect:()=>({bottom:64})}:{querySelectorAll:()=>links},
    getElementById:id=>heads[+id.slice(1)]};
  eval(src);
  return cls.map(s=>s.has('active'));
}
const out={top:run(0,700,2000,[400,900,1500]),mid:run(850,700,2000,[400,900,1500]),
  bottom:run(1300,700,2000,[400,900,1500]),fits:run(0,700,600,[400,900,1500])};
console.log(JSON.stringify(out));
