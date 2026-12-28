const {createGame}=require('./site/engine.js');
const pick=a=>a[Math.floor(Math.random()*a.length)];
function bot(err){return async(req,G)=>{const o=req.opts.filter(x=>!x.off);if(!o.length)throw Error('no options: '+req.q);
 const ids=o.map(x=>x.id),has=i=>ids.includes(i);
 const A=G.people.filter(p=>p.alive);const total=G.cube.green+G.cube.red+G.cube.brown+G.bag.green+G.bag.red+G.bag.brown+G.used.green+G.used.red+G.used.brown+Object.keys(G.build).length;
 if(total>51||Object.values(G.cube).concat(Object.values(G.bag),Object.values(G.used)).some(x=>x<0)||G.S<0||G.So<0||G.S+G.So>4||A.some(p=>p.hp<1||p.hp>p.mx))throw Error('bad state');
 if(req.kind!=='plan'&&Math.random()<err)return pick(ids);
 if(req.kind==='plan'){
  const sk=ids.find(i=>i.startsWith('skill:'));if(sk&&Math.random()<.9)return sk;
  if(G.stage==='choose'){const n=G.So+A.filter(p=>p.out).length,w=G.month<10?2:1;if(n<w){if(has('s+')&&G.So<1)return's+';const c=A.filter(p=>has('out:'+p.id)&&!p.out).sort((a,b)=>b.hp-a.hp);if(c.length)return'out:'+c[0].id;}return has('go')?'go':pick(ids);}
  for(const p of A){const a=k=>has(`act:${p.id}:${k}`);if(p.hp<=1&&a('rest'))return`act:${p.id}:rest`;for(const k of['repair','build'])if(a(k))return`act:${p.id}:${k}`;if(p.low&&a('rest'))return`act:${p.id}:rest`;if(a('farm')&&G.cube.green<8)return`act:${p.id}:farm`;if(a('rest'))return`act:${p.id}:rest`;if(a('farm'))return`act:${p.id}:farm`;}
  return'end';}
 for(const i of['attack','ok','yes','pay','again'])if(has(i))return i;
 if(o.some(x=>x.who&&x.who.hp)){const s=x=>x.id==='s'?1.5:x.who&&x.who.hp?(x.who.hp===1?-1:x.who.hp):-2;return o.slice().sort((a,b)=>s(b)-s(a))[0].id;}
 if(req.kind==='buildings'&&!has('people')){if(!has('cancel'))return ids[0];for(const b of['lodgings','food','defences','infirmary','common','classroom'])if(has(b))return b;}
 if(has('people')){const n=+req.q[0];return n>=2&&ids.length>1?ids[ids.length-1]:'people';}
 return pick(ids.filter(i=>i!=='cancel').length?ids.filter(i=>i!=='cancel'):ids);}}
const C=['hunter','teacher','joker','healer','farmer','builder'];
(async()=>{for(const mode of['normal','hard'])for(const err of[.25,1]){let w=0,N=+process.argv[2]||3000,early=0,q=0;const its={},ev={},sup={};for(let g=0;g<N;g++){const t=C.slice().sort(()=>Math.random()-.5).slice(0,4);let k=0;const b=bot(err);
 const log=[];const seed=(Math.random()*2**32)>>>0;const game=createGame(seed,t,{ask:async(r,G)=>{if(++k>5000)throw Error('loop '+r.q+JSON.stringify(r.opts));const a=await b(r,G);log.push(a);return a;},fx:async(n,d)=>{if(n==='card')ev[d]=1;}},mode);
 let r;try{r=await game.run();}catch(e){console.log(seed,t,log.slice(-6));throw e;}
 q+=k;w+=r.win;if(!game.G.it)early++;else{const i=its[game.G.it]??=[0,0];i[0]++;i[1]+=r.win;}
 if(g<40){let i=0;const g2=createGame(seed,t,{ask:async()=>log[i++],fx:async()=>{}},mode);const r2=await g2.run();if(JSON.stringify(g2.G)!==JSON.stringify(game.G))throw Error('replay differs');}}
 console.log(mode,'err',err,'win',(100*w/N).toFixed(0)+'%','lost early',(100*early/N).toFixed(1)+'%','answers per game',(q/N).toFixed(0),Object.entries(its).map(([k,[n,x]])=>k+' '+(100*x/n).toFixed(0)).join(', '),'events seen',Object.keys(ev).length);}})();
