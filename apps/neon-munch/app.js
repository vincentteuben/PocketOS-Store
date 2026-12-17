// NEON MUNCH - original RAITH ABI 1 maze-chase game.
// All drawing and input use the PocketOS Store GPU contract.
const W=19,H=15,T=27,OX=20,OY=57;
const D=[[-1,0],[1,0],[0,-1],[0,1]];
const START=1+W, EXIT=(H-2)*W+W-2;
let board=[],sparks=[],remaining=0,player=START,drones=[],level=1,score=0,lives=3,energy=0;
let state="ready",dir=-1,want=-1,previous=0,contacts=new Set();
let moveClock=0,enemyClock=0,shield=0,stun=0,elapsed=0,seed=1,high=0,notice="",noticeTime=0;
let color={};
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
function step(p,d){const x=p%W+D[d][0],y=Math.floor(p/W)+D[d][1];return x>=0&&x<W&&y>=0&&y<H?y*W+x:-1;}
function ways(p){return D.map((_,d)=>step(p,d)).filter(n=>n>=0&&!board[n]);}
function maze(n){
 seed=(0x1337+Math.imul(n,0x9e3779b9))>>>0;board=Array(W*H).fill(1);
 const stack=[START];board[START]=0;
 while(stack.length){
  const p=stack[stack.length-1],x=p%W,y=Math.floor(p/W);
  const a=D.map(([dx,dy])=>[x+2*dx,y+2*dy,dx,dy]).filter(([xx,yy])=>xx>0&&xx<W-1&&yy>0&&yy<H-1&&board[yy*W+xx]);
  if(!a.length){stack.pop();continue;}
  const [xx,yy,dx,dy]=a[Math.floor(rand()*a.length)];board[(y+dy)*W+x+dx]=0;board[yy*W+xx]=0;stack.push(yy*W+xx);
 }
 // Add cross-links for escape routes; avoid long dead-end passages.
 for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){
  const p=y*W+x;if(!board[p])continue;
  if((!board[p-1]&&!board[p+1]||!board[p-W]&&!board[p+W])&&rand()<.34)board[p]=0;
 }
 for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){
  const p=y*W+x;if(board[p]||ways(p).length!==1)continue;
  const a=D.map((_,d)=>step(p,d)).filter(q=>q>=0&&q%W>0&&q%W<W-1&&q>=W&&q<(H-1)*W&&board[q]&&ways(q).length>1);
  if(a.length)board[a[Math.floor(rand()*a.length)]]=0;
 }
 sparks=board.map((v,p)=>!v&&p!==START&&p!==EXIT);
 remaining=sparks.filter(Boolean).length;
}
function resetActors(){
 player=START;dir=want=-1;moveClock=enemyClock=0;shield=2.3;stun=0;
 drones=[{p:17+W,home:17+W,old:-1,type:0},{p:1+13*W,home:1+13*W,old:-1,type:1},{p:17+13*W,home:17+13*W,old:-1,type:2}];
}
function nextLevel(){maze(level);resetActors();state="ready";notice="Collect every spark";noticeTime=2;}
function newGame(){level=1;score=0;lives=3;energy=0;elapsed=0;nextLevel();}
function pulse(){
 if(state!=="play")return;
 if(energy<30){notice="Need 30 energy";noticeTime=1.5;return;}
 if(stun>0)return;
 energy-=30;stun=3.5;notice="EMP: drones stunned";noticeTime=2;
}
function action(){
 if(state==="over"){newGame();state="play";}
 else if(state==="ready")state="play";
 else if(state==="clear"){level++;nextLevel();state="play";}
 else if(state==="play")state="pause";
 else if(state==="pause")state="play";
}
function direction(d){
 if(state==="ready"){state="play";}
 if(state==="play"){want=d;}
}
function distance(target){
 const a=Array(W*H).fill(999),q=[target];a[target]=0;
 for(let i=0;i<q.length;i++)for(const p of ways(q[i]))if(a[p]===999){a[p]=a[q[i]]+1;q.push(p);}
 return a;
}
function collide(){
 if(shield>0||stun>0||!drones.some(e=>e.p===player))return false;
 lives--;energy=Math.max(0,energy-10);
 if(lives<=0){high=Math.max(high,score);state="over";}
 else{resetActors();state="ready";notice="Signal lost - try again";noticeTime=2;}
 return true;
}
function movePlayer(){
 const desired=want>=0?step(player,want):-1;
 if(desired>=0&&!board[desired])dir=want;
 const n=dir>=0?step(player,dir):-1;
 if(n>=0&&!board[n])player=n;
 if(sparks[player]){sparks[player]=false;remaining--;score+=10;energy=Math.min(100,energy+5);}
 if(collide())return;
 if(player===EXIT&&remaining===0){score+=250;high=Math.max(high,score);state="clear";notice="Gate secured!";noticeTime=3;}
}
function moveDrones(){
 for(const e of drones){
  const opts=ways(e.p);if(!opts.length)continue;
  let target=player;
  if(e.type===1&&dir>=0){for(let i=0;i<3;i++){const n=step(target,dir);if(n>=0&&!board[n])target=n;}}
  if(e.type===2&&rand()<.45)target=e.home;
  const dist=distance(target);let choices=opts.filter(n=>n!==e.old);if(!choices.length)choices=opts;
  const n=rand()<(e.type===2?.37:.16)?choices[Math.floor(rand()*choices.length)]:choices.reduce((a,b)=>dist[b]<dist[a]?b:a);
  e.old=e.p;e.p=n;
  if(collide())return;
 }
}
function handle(gpu){
 const k=gpu.keys(),edge=k&~previous;previous=k;
 // Prefer freshly pressed direction over another held key.
 for(let d=0;d<4;d++)if(edge&(1<<d)){direction(d);break;}
 if(edge&32)action();
 if(edge&16)pulse();
 const now=new Set();
 for(const t of gpu.contacts()){
  now.add(t.id);if(contacts.has(t.id))continue;
  const x=t.x,y=t.y;
  if(x>=573&&x<637&&y>=315&&y<379)direction(0);
  else if(x>=699&&x<763&&y>=315&&y<379)direction(1);
  else if(x>=636&&x<700&&y>=252&&y<315)direction(2);
  else if(x>=636&&x<700&&y>=315&&y<379)direction(3);
  else if(x>=567&&x<775&&y>=398&&y<452){if(state==="play")pulse();else action();}
  else if(x>=680&&x<775&&y>=72&&y<118)action();
 }
 contacts=now;
}
function rgb(g,r,g2,b){return g.rgb(r,g2,b);}
function palette(g){
 const r=(a,b,c)=>rgb(g,a,b,c);
 return {bg:r(8,13,27),panel:r(17,26,43),wall:r(19,53,72),edge:r(30,93,119),floor:r(10,19,32),
  chip:r(122,224,237),player:r(82,245,191),dark:r(7,51,60),white:r(236,245,255),
  dim:r(105,134,157),red:r(255,82,127),orange:r(255,172,77),purple:r(170,133,255),yellow:r(243,232,92),blue:r(46,102,151),stunned:r(99,165,207)};
}
function txt(g,x,y,s,size=2,c=0xeaf5ffff){g.bitmapText(x,y,String(s),size,c);}
function rect(g,x,y,w,h,c){g.rect(Math.round(x),Math.round(y),w,h,c);}
function center(p){return [OX+(p%W)*T+T/2,OY+Math.floor(p/W)*T+T/2];}
function diamond(g,x,y,r,c){for(let i=-r;i<=r;i++){const s=r-Math.abs(i);rect(g,x-s,y+i,s*2+1,1,c);}}
function button(g,x,y,w,h,label,active=false){
 rect(g,x,y,w,h,active?color.player:color.blue);rect(g,x+3,y+3,w-6,h-6,active?color.player:color.wall);
 txt(g,x+Math.floor((w-label.length*12)/2),y+Math.floor((h-16)/2),label,2,active?0x083b3cff:0xeaf5ffff);
}
function draw(g){
 g.clear(color.bg);
 txt(g,22,17,"PocketOS",2,0xaac0d5ff);txt(g,225,12,"NEON MUNCH",3,0x52f5bfff);
 txt(g,630,17,"STAGE "+level,2);
 rect(g,OX-4,OY-4,W*T+8,H*T+8,color.edge);
 for(let p=0;p<board.length;p++){
  const x=OX+(p%W)*T,y=OY+Math.floor(p/W)*T;
  rect(g,x,y,T,T,board[p]?color.wall:color.floor);
  if(board[p]){
   if(p>=W&&!board[p-W])rect(g,x,y,T,2,color.edge);
   if(p%W>0&&!board[p-1])rect(g,x,y,2,T,color.edge);
   if(p%W<W-1&&!board[p+1])rect(g,x+T-2,y,2,T,color.edge);
   if(p<W*(H-1)&&!board[p+W])rect(g,x,y+T-2,T,2,color.edge);
  }else if(sparks[p])rect(g,x+11,y+11,5,5,color.chip);
 }
 const [ex,ey]=center(EXIT);
 diamond(g,ex,ey,10,remaining===0?color.yellow:color.dim);
 diamond(g,ex,ey,5,color.bg);
 for(const e of drones){
  const [x,y]=center(e.p);
  diamond(g,x,y,10,stun>0?color.stunned:[color.red,color.orange,color.purple][e.type]);
  rect(g,x-4,y-4,8,8,color.bg);
  rect(g,x-2,y-2,4,4,stun>0?color.dim:color.white);
 }
 const [px,py]=center(player);
 if(shield>0||stun>0)diamond(g,px,py,12,stun>0?color.stunned:color.edge);
 rect(g,px-9,py-6,18,12,color.player);rect(g,px-6,py-9,12,18,color.player);
 rect(g,px-6,py-3,12,6,color.dark);rect(g,px-4,py-1,3,2,color.white);rect(g,px+2,py-1,3,2,color.white);
 rect(g,552,57,226,405,color.panel);
 txt(g,568,73,"SCORE",2,0x9baac5ff);txt(g,568,93,String(score).padStart(5,"0"),3);
 button(g,680,72,95,46,state==="pause"?"GO":"II");
 txt(g,568,127,"BEST "+Math.max(high,score),2,0x9baac5ff);
 txt(g,568,151,"ENERGY "+energy,2);rect(g,568,174,195,9,color.wall);if(energy)rect(g,568,174,Math.floor(energy*1.95),9,color.player);
 txt(g,568,195,"LIVES",2);for(let n=0;n<3;n++)diamond(g,650+25*n,203,8,n<lives?color.player:color.wall);
 txt(g,568,223,"SPARKS "+remaining,2,0x7ce7efff);
 button(g,636,252,64,63,"UP",want===2);button(g,573,315,64,64,"LT",want===0);
 button(g,636,315,64,64,"DN",want===3);button(g,699,315,64,64,"RT",want===1);
 let label=state==="ready"?"START":state==="pause"?"RESUME":state==="over"?"RETRY":state==="clear"?"NEXT":stun>0?"STUN "+Math.ceil(stun):"EMP 30";
 button(g,567,398,208,54,label,state!=="play"||energy>=30);
 if(state!=="play"||noticeTime>0||remaining===0){
  const title=state==="ready"?(lives===3?"GET READY":"TRY AGAIN"):state==="pause"?"PAUSED":state==="over"?"GAME OVER":state==="clear"?"STAGE CLEAR":remaining===0?"EXIT UNLOCKED":notice;
  rect(g,55,218,444,42,color.bg);rect(g,55,218,444,2,color.edge);rect(g,55,258,444,2,color.edge);
  txt(g,Math.max(58,277-Math.floor(title.length*12/2)),231,title,2,0xeaf5ffff);
 }
}
const app={
 init(gpu){color=palette(gpu);newGame();},
 frame(gpu,dt,seconds){
  handle(gpu);
  if(state==="play"&&dt>0){
   const t=Math.max(0,Math.min(.1,dt));elapsed+=t;shield=Math.max(0,shield-t);stun=Math.max(0,stun-t);noticeTime=Math.max(0,noticeTime-t);
   moveClock+=t;enemyClock+=t;
   if(moveClock>=.125){moveClock-=.125;movePlayer();}
   const period=Math.max(.16,.29-(level-1)*.018);
   if(enemyClock>=period){enemyClock-=period;if(state==="play"&&stun===0)moveDrones();}
  }
  draw(gpu);
 },
 status(){return "NEON MUNCH | "+state+" | stage "+level+" | score "+score+" | sparks "+remaining+" | lives "+lives;}
};
