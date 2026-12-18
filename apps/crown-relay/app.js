// CROWN RELAY - original PocketOS RAITH web v1 game.
// Crown pixels rasterized from the pinned original artwork by Vincent Teuben.
const crownRuns = "28140701026150a01025160c0102417040102817050112d17050102718070112e1804010241803020271908011231a03030261a09031271d080112f1903050231d04020271e070112e1e04010241f05010291f040112d1f0401024200c0105b200601025210a01058210c01025220901057220e0105523110102523070205424130105425070105b250601261250101162250601024250702053260601059260a01263260601052270601058270c01264270101157280e012652705020232708030522805020222a09010562a0101157290f022662905020212b0a020562b10022662b01021562d11012202d0b020662e01011672b040401f2f0c010512a05060562e100221f300d01057300f012662f050201e310e01051300602057310e01265310101166310401050320801058320d0126532050101d32100204e330b01059330b0126433050101c34120104d340d0105a34010115b34070126234010116334060101b35140104a35130105d35030116035080101b361501048361f0101a371701045372101019381a01041382401019394b010183a4a010173b43010163c43010153d44010143e44010143f4301015404201016414001017423f01018433e01019443c0101a453b0101b463a0101c47380101d48370101e49360101f4a35010204b33010224c31010234d30010244e2f010254f2e01026502d01027512c01028522b01029532a0102a54290102b55280102c56270102d57260102e58250102f5925010305a240106d5a08010315b240106c5b0a010325c240106b5c0c010335d240106a5d040106e5d05013735d05010345e24010695e040106d5e07013745e04010355f25010695f030103660260106760050103761350103862340106c5f09043755f030403963330106c63080137463040103a64330106d64070137464030103b65340106f65030137265050103c663a0103d672a0106b670a0103e68270106d68050103f6923010406a21010406b1f010416c1c010426d19010436e17010446f1401045701201046710f01047720d01048730a0104974080104a75060104b76040104c7702010";
const jewel = [0xdb5050,0xe8b04e,0x52cf83,0x9caec0];
const names = ["RUBY","GOLD","EMERALD","GLITCH"];
const choice = ["RUBY","GOLD","EMERALD","DROP"];
const py = [130,205,280,323];
let score=0,best=0,level=1,hits=0,lives=3,combo=0,focus=0,route=-1;
let mode="ready",phase=0,queue=[],seed=1337,elapsed=0,flight=2.8,flash=0;
let message="ROUTE SPARKS TO THE MATCHING JEWEL",good=false,lastKeys=0,held=[];
let total=0,bonus=false;
function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
function generate(){const r=random();return r<(level===1?.13:.22)?3:Math.floor(random()*3)}
function start(){
  score=0;level=1;hits=0;lives=3;combo=0;focus=0;route=-1;queue=[0,1,2,3];
  seed=1337;elapsed=0;flight=2.8;flash=0;total=0;bonus=false;phase=0;mode="play";
  message="SELECT A CHANNEL BEFORE THE SPARK ARRIVES";
}
function next(){
  queue.shift();queue.push(generate());route=-1;elapsed=0;phase=0;
  flight=Math.max(1.05,2.8-(level-1)*.19);flash=0;
  message=bonus?"BONUS WAVE - DOUBLE POINTS":"SELECT A CHANNEL BEFORE THE SPARK ARRIVES";
}
function resolve(){
  const target=queue[0];good=route===target;total++;phase=1;flash=0;
  if(good){combo++;const gain=(100+25*Math.min(12,combo-1))*(bonus?2:1);score+=gain;
    best=Math.max(score,best);hits++;message="+"+gain+"  "+(target===3?"GLITCH FILTERED":"SPARK DELIVERED");
    if(hits>=8){level++;hits=0;bonus=level%3===0;message=bonus?"BONUS WAVE UNLOCKED!":"LEVEL "+level+" - SIGNAL BOOST";}
  }else{combo=0;if(!bonus)lives--;message=route<0?"MISSED SIGNAL":bonus?"BONUS MISS - NO LIFE LOST":"WRONG CHANNEL";}
}
function rgb(g,n){return g.rgb(n>>16&255,n>>8&255,n&255)}
function box(g,x,y,w,h,n){g.rect(Math.round(x),Math.round(y),Math.round(w),Math.round(h),rgb(g,n))}
function round(g,x,y,w,h,r,n){
  box(g,x+r,y,w-2*r,h,n);box(g,x,y+r,r,h-2*r,n);box(g,x+w-r,y+r,r,h-2*r,n);
  for(let i=0;i<r;i++){const a=Math.ceil(r-Math.sqrt(r*r-(r-i-.5)*(r-i-.5)));
    box(g,x+a,y+i,w-2*a,1,n);box(g,x+a,y+h-1-i,w-2*a,1,n);}
}
function dot(g,x,y,r,n){x=Math.round(x);y=Math.round(y);for(let i=-r;i<=r;i++){
  const w=Math.floor(Math.sqrt(r*r-i*i));box(g,x-w,y+i,2*w+1,1,n);
}}
function text(g,x,y,s,size=2,n=0xf5f9ff){g.bitmapText(x,y,s,size,(n*256+255)>>>0)}
function center(g,x,y,s,size=2,n=0xf5f9ff){text(g,Math.round(x-s.length*3*size),y,s,size,n)}
function wire(g,x1,y1,x2,y2,n,w=5){for(let i=-(w>>1);i<=w>>1;i++)g.line(x1,y1+i,x2,y2+i,(n*256+255)>>>0)}
function crown(g,x,y){
  const palette=[0x000000,0x931616,0x996329,0x388522];
  for(let i=0;i<crownRuns.length;i+=9){
    const p=parseInt(crownRuns.slice(i,i+2),16),q=parseInt(crownRuns.slice(i+2,i+4),16);
    const w=parseInt(crownRuns.slice(i+4,i+6),16),h=parseInt(crownRuns.slice(i+6,i+8),16);
    box(g,x+p,y+q,w,h,palette[Number(crownRuns[i+8])]);
  }
}
function select(i){focus=i;route=i}
function input(g){
  const keys=g.keys(),press=keys&~lastKeys;lastKeys=keys;
  const taps=g.contacts(), fresh=taps.filter(t=>!held.includes(t.id));held=taps.map(t=>t.id);
  if(mode!=="play"){
    if((press&48)||fresh.some(t=>t.x>=85&&t.x<=487&&t.y>=342&&t.y<=418))start();
    return;
  }
  if(press&1)focus=(focus+3)%4;if(press&2)focus=(focus+1)%4;
  if(press&4)focus=(focus+3)%4;if(press&8)focus=3;
  if(phase===0){
    if(press&48)select(focus);
    for(const t of fresh){if(t.y>=382&&t.y<=454&&t.x>=20&&t.x<780){const i=Math.floor((t.x-20)/192);if(i<4)select(i)}}
  }
}
function render(g){
  g.clear(rgb(g,0x091727));
  round(g,16,14,768,62,12,0x142a43);
  text(g,32,25,"CROWN RELAY",3);
  text(g,32,53,"LEVEL "+String(level).padStart(2,"0")+(bonus?"  BONUS":""),1,0x99b9d8);
  text(g,338,25,"SCORE",1,0x99b9d8);text(g,338,41,String(score).padStart(6,"0"),3);
  text(g,500,25,"BEST",1,0x99b9d8);text(g,500,41,String(best).padStart(6,"0"),2);
  text(g,656,25,"LIVES",1,0x99b9d8);
  for(let i=0;i<3;i++)round(g,659+i*36,40,27,22,6,i<lives?0x159ced:0x34445b);
  for(let x=28;x<550;x+=24)for(let y=98;y<330;y+=24)dot(g,x,y,1,0x1d3249);
  text(g,32,98,"NEXT",1,0x99b9d8);
  for(let i=1;i<4;i++){const c=queue[i];if(c!==undefined){round(g,30+(i-1)*61,115,55,23,5,0x243b53);dot(g,40+(i-1)*61,126,5,jewel[c]);text(g,50+(i-1)*61,122,["R","G","E","X"][c],1,jewel[c]);}}
  const gate=400;
  round(g,24,181,383,48,23,0x263e59);
  wire(g,42,205,gate,205,0x527293,3);
  for(let i=0;i<4;i++){
    const c=route===i?jewel[i]:0x31475c;
    wire(g,gate,205,465,py[i],c,route===i?9:5);
    wire(g,465,py[i],548,py[i],c,route===i?9:5);
    dot(g,548,py[i],8,jewel[i]);
    if(i===3)text(g,471,py[i]+12,"FILTER",1,0x9caec0);
  }
  dot(g,gate,205,25,0x103860);dot(g,gate,205,19,route>=0?jewel[route]:0x1b91ec);
  if(route>=0){center(g,gate,197,["R","G","E","X"][route],2,0x081a27)}
  else{wire(g,gate-9,205,gate+9,205,0xffffff,3);}
  round(g,566,88,214,254,15,0xf5f9ff);
  crown(g,603,102);
  center(g,673,253,"CROWN POWER",2,0x15344f);
  round(g,590,276,166,15,6,0xcbd6e4);
  if(hits>0)round(g,590,276,Math.max(14,Math.floor(166*hits/8)),15,5,0x178be5);
  center(g,673,305,Math.floor(hits*100/8)+"%   x"+combo,2,0x15344f);
  if(mode==="play"){
    const c=queue[0];let xx=44+356*Math.min(1,elapsed/flight),yy=205;
    if(phase===1&&route>=0){const t=Math.min(1,flash/.38);xx=gate+148*t;yy=205+(py[route]-205)*Math.min(1,t*2);}
    if(phase===0||flash<.38){dot(g,xx,yy,17,0xe0f3ff);dot(g,xx,yy,13,jewel[c]);center(g,Math.round(xx),Math.round(yy)-7,["R","G","E","X"][c],2,0x081727);}
    text(g,30,245,"INCOMING: "+names[c],2,jewel[c]);
    round(g,30,276,348,9,3,0x263e59);
    const width=Math.max(0,348-Math.floor(348*elapsed/flight));if(width>8)round(g,30,276,width,9,3,elapsed/flight>.75?0xf08c53:0x249cea);
    text(g,30,302,"COMBO "+combo+"   DELIVERED "+total,2,0xb7d2ef);
  }
  center(g,400,351,message,2,phase===1?(good?0x8ce9a8:0xff9f94):0xeaf5ff);
  for(let i=0;i<4;i++){
    const x=20+i*192;
    round(g,x,382,184,72,13,focus===i?0x8ec9ff:0x293d53);
    round(g,x+3,385,178,66,11,route===i?jewel[i]:[0x8d292d,0x77551e,0x236d40,0x435770][i]);
    center(g,x+92,408,choice[i],2,route===i?0x081727:0xffffff);
    if(route===i)center(g,x+92,433,"LOCKED",1,0x081727);
  }
  center(g,400,466,"TOUCH CHANNELS  |  ARROWS + SPACE TO ROUTE",1,0x91aec9);
  if(mode!=="play"){
    round(g,22,121,528,310,20,0x0b1c2f);round(g,26,125,520,302,18,0x162f4b);
    center(g,286,145,mode==="ready"?"CROWN RELAY":"SIGNAL LOST",3);
    if(mode==="ready"){
      center(g,286,190,"MATCH EACH INCOMING SPARK",2);
      center(g,286,219,"RUBY / GOLD / EMERALD",2,0x96dcff);
      center(g,286,249,"DROP GREY GLITCHES",2,0x96dcff);
      center(g,286,284,"3 LIVES  -  BONUS EVERY 3 LEVELS",1,0xc2def7);
      center(g,286,304,"8 CORRECT SPARKS PER LEVEL",1,0xc2def7);
    }else{
      center(g,286,198,"FINAL SCORE",2,0xa9d2fa);center(g,286,225,String(score),4);
      center(g,286,277,"BEST THIS SESSION  "+best,2,0xa9d2fa);
    }
    round(g,85,342,402,76,15,0x118be5);
    center(g,286,366,mode==="ready"?"START GAME":"PLAY AGAIN",3);
    center(g,286,395,"TOUCH OR PRESS SPACE",1);
  }
}
const app={
  frame(g,dt,seconds){
    input(g);
    if(mode==="play"){
      if(phase===0){elapsed+=dt;if(elapsed>=flight){elapsed=flight;resolve();}}
      else {flash+=dt;if(flash>=.65){if(lives===0){mode="over";message="CROWN POWER DEPLETED";}else next();}}
    }
    render(g);
  },
  status(){return "CROWN RELAY | "+mode+" | LEVEL "+level+" | SCORE "+score+" | LIVES "+lives+" | HITS "+hits+" | PHASE "+phase+" | ROUTE "+route+" | NEXT "+(queue[0]??"-")+" | BONUS "+bonus;}
};
