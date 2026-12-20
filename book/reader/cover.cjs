// Draw one technical plate at two aspect ratios. Text and paths stay vector in print.
module.exports = function cover(wide = false) {
  const w = wide ? 1500 : 900, h = wide ? 664 : 1272;
  const white='#f5f8ff', ice='#a4cff9', blue='#70bafd', amber='#ffa15f', line='#385776';
  let svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="从零构建现代 AI 系统，社区共建中文实践教程">
  <defs><linearGradient id="deep" x1="0" y1="0" x2=".8" y2="1"><stop stop-color="#07172e"/><stop offset=".6" stop-color="#0f2c50"/><stop offset="1" stop-color="#081930"/></linearGradient>
  <pattern id="dots" patternUnits="userSpaceOnUse" width="26" height="26"><circle fill="#8fbbec" opacity=".23" cx="1" cy="1" r=".95"/></pattern></defs>
  <rect width="100%" height="100%" fill="url(#deep)"/>`;
  const text = (x,y,value,size,color=white,weight=400,spacing=0,anchor='start',font='Microsoft YaHei, Noto Sans CJK SC, sans-serif') => {
    svg += `<text x="${x}" y="${y}" fill="${color}" font-family="${font}" font-size="${size}" font-weight="${weight}" letter-spacing="${spacing}" text-anchor="${anchor}">${value}</text>`;
  };
  const path = (d,stroke,width=1,fill='none',opacity=1,extra='') => {
    svg += `<path d="${d}" fill="${fill}" stroke="${stroke}" stroke-width="${width}" opacity="${opacity}" ${extra}/>`;
  };
  const circle = (x,y,r,c) => {svg+=`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`};
  const poly = (points,fill,stroke=fill,width=1,opacity=1) =>
    path('M'+points.map(p=>p.join(',')).join('L')+'Z', stroke, width, fill,opacity);
  const mono='Consolas, DejaVu Sans Mono, monospace';
  const ox=wide?74:70;
  for(let i=0;i<3;i++) {
    const y=wide?94-i*10:89-i*10;
    poly([[ox,y],[ox+19,y-9],[ox+38,y],[ox+19,y+9]],i===2?amber:blue,'#0a1e37',1.8);
  }
  text(ox+54,wide?95:90,'CS2680',28,white,700,1.5,'start',mono);
  if(!wide){
    text(830,86,'中文实践教程',20,ice,500,3,'end');
    path('M70 124H830',line,1.5);
    text(66,244,'从零构建现代 AI 系统',75,white,700,.5);
    text(71,310,'从智能体到大模型推理优化',33,ice,400,2);
    path('M72 350h69',amber,5);
  }else{
    text(70,230,'从零构建现代 AI 系统',68,white,700);
    text(76,296,'从智能体到大模型推理优化',30,ice,400,2);
    path('M76 345h65',amber,5);
    text(74,516,'基于哈佛 CS2680 的中文实践教程',26,white);
    text(74,576,'社区共建     /     v0.1.1',21,ice,500,1);
  }
  svg += `<g transform="${wide?'translate(792 0) scale(.795)':'translate(0 346)'}">
    <rect x="0" y="38" width="900" height="703" fill="url(#dots)"/>`;
  // Orthographic projection. A continuous signal crosses three planes.
  const P=(x,y,z)=>[450+32*(x-y),560+15*(x+y)-z];
  const seg=(a,b,c,width=1,alpha=1,dash='')=>path('M'+a.join(',')+'L'+b.join(','),c,width,'none',alpha,dash);
  const plate=(s,z,thick,face,rim) => {
    const v=(a,b,h=0)=>P(a*s,b*s,z+h);
    poly([v(-1,1),v(1,1),v(1,1,-thick),v(-1,1,-thick)],'#1a4774',rim);
    poly([v(1,1),v(1,-1),v(1,-1,-thick),v(1,1,-thick)],'#0a203e',rim);
    poly([v(-1,-1),v(-1,1),v(1,1),v(1,-1)],face,rim,1.8,.97);
  };
  for(const d of [-1,1])for(let i=0;i<10;i++){
    const x=450+d*(152+i*22),y=560+15*(10-(152+i*22)/32)+17;
    const end=x+d*(35+i*7);
    path(`M${x} ${y}v${18+i*3}l${end-x} ${(35+i*7)*.48}h${d*53}`,blue,1.25,'none',.54);
    circle(end+d*53,y+18+i*3+(35+i*7)*.48,2.5,ice);
  }
  plate(5,0,24,'#143c68',blue);
  for(let i=-4.75;i<5;i+=.5)for(const side of [0,1]){
    const q=side?P(i,5,-4):P(5,i,-4);
    seg(q,[q[0],q[1]+13],i===.25?amber:ice,4);
  }
  plate(4.3,12,12,'#20558b',ice);
  for(let i=-4;i<=4;i++){
    seg(P(-4,i,13),P(4,i,13),blue,1,.58);
    seg(P(i,-4,13),P(i,4,13),blue,1,.58);
  }
  for(let i=-3;i<=3;i++)for(let j=-3;j<=3;j++){
    const [x,y]=P(i,j,15);
    circle(x,y,3.6,(i===2||j===1)?amber:ice);
    if((i+j)%2===0)seg([x,y],P(i,j,182),blue,1,.6,'stroke-dasharray="4 6"');
  }
  plate(5,182,6,'#123457',ice);
  for(let i=-5;i<=5;i++){
    seg(P(-5,i,182),P(5,i,182),blue,.9,.58);
    seg(P(i,-5,182),P(i,5,182),blue,.9,.58);
  }
  for(let i=-4;i<=4;i++){
    const j=(i*3+13)%8-4;
    for(const k of [j,j+1]) {
      const v=(a,b)=>P(i+a,k+b,183);
      poly([v(0,0),v(.94,0),v(.94,.94),v(0,.94)],i===1?amber:'#3979b3');
    }
  }
  const colors=[['#d4ecff','#5795cf','#306696'],['#83c2fa','#3475ad','#1b4d80'],['#ffba7b','#ef8843','#bb552a']];
  function cube(i,j,k,h,tone){
    const v=(a,b,z=0)=>P(i+a,j+b,k+z);
    const [top,left,right]=colors[tone];
    poly([v(0,.87),v(.87,.87),v(.87,.87,h),v(0,.87,h)],left,'#112f51',1);
    poly([v(.87,0),v(.87,.87),v(.87,.87,h),v(.87,0,h)],right,'#112f51',1);
    poly([v(0,0,h),v(.87,0,h),v(.87,.87,h),v(0,.87,h)],top,'#112f51',1);
  }
  for(const [i,j] of [[-4,3],[0,3],[3,-4],[3,0],[-2,0],[2,1]]){
    seg(P(i,j,185),P(i,j,341),i===2?amber:ice,i===2?2.7:1.25,.82);
    circle(...P(i,j,185),4,i===2?amber:white);
  }
  plate(4,340,5,'#24517e',ice);
  for(let i=-4;i<4;i++)for(let j=-4;j<4;j++){
    const value=Math.exp(-((i+1.4)**2+(j-.2)**2)/5);
    const height=12+Math.round(value*100+11*(Math.cos(i*2+j*3)+1));
    cube(i+.06,j+.06,341,height,i===j||i===-2&&j===0?2:height>44?0:1);
  }
  if(!wide){
    for(const [x,y,a,b,label,num,anchor] of [[70,127,229,175,'智能体','01','start'],[829,330,736,371,'推理引擎','02','end'],[70,506,145,554,'计算设备','03','start']]){
      const d=anchor==='end'?-1:1;
      text(x,y-14,num,15,amber,700,1,anchor,mono);
      text(x,y+14,label,19,white,500,1,anchor);
      path(`M${x} ${y+29}h${d*85}L${a} ${b}`,ice,1.2,'none',.76);
      circle(a,b,3.2,amber);
    }
  }
  svg+='</g>';
  if(!wide){
    path('M70 1150H830',line,1.5);
    text(70,1210,'基于哈佛 CS2680 的中文实践教程',22,white,500);
    text(830,1210,'社区共建   /   v0.1.1',21,ice,500,.5,'end');
  }
  return svg+'</svg>';
};
