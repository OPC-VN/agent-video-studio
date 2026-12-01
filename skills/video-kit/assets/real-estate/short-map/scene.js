window.createMapTimeline = () => {
  const job=window.MAP_JOB, track=window.MAP_TRACK;
  const by=id=>document.getElementById(id);
  const text=(el,value='')=>{if(el.textContent!==value)el.textContent=value;};
  const set=(id,value)=>text(by(id),value);
  const clamp=n=>Math.max(0,Math.min(1,n));
  const ramp=(t,a,b)=>clamp((t-a)/(b-a));
  const ease=n=>1-(1-n)**3;
  const visible=(el,n)=>{el.style.visibility=n>.001?'visible':'hidden';el.style.opacity=String(clamp(n));};
  const pos=(el,x,y)=>{el.style.left=Math.round(x)+'px';el.style.top=Math.round(y)+'px';};
  const band=(el,k)=>{visible(el,k);el.style.translate='0 '+Math.round((1-ease(k))*28)+'px';};
  const statNodes=job.stats.map(item=>{
    const card=document.createElement('div');
    card.className='stat';
    const parts=['strong','small','span'].map(tag=>card.appendChild(document.createElement(tag)));
    text(parts[1],item.unit);
    text(parts[2],item.label);
    by('stats').appendChild(card);
    return {card,value:parts[0],goal:item.value};
  });
  const names=['location','stats','source','routeCard','cta'];
  const [pin,siteLabel,origin,dest]=['pin','siteLabel','origin','dest'].map(by);
  const marker=pin.querySelector('.pin-icon'),pulse=pin.querySelector('.pulse');
  const status=job.branding;
  set('identity',status.project);
  set('hookUnit',job.hook.unit);
  set('hookLabel',job.hook.label);
  set('place',status.place);
  set('site',status.site);
  set('siteLabel',status.siteLabel);
  set('routeDistance',job.route?.distance);
  set('routeLabel',job.route ? job.route.label+' → '+job.route.destinationLabel : '');
  text(origin.querySelector('span'),job.route?.label);
  text(dest.querySelector('span'),job.route?.destinationLabel);
  set('question',job.cta.question);
  set('button',job.cta.button);
  const scale=[1080/track.width,1920/track.height];
  function positioned(el,point,visibility,dx=0,dy=0,maxLeft=Infinity){
    if(!point){visible(el,0);return;}
    const [x,y]=point.map((n,j)=>n*scale[j]);
    visible(el, x>=30&&x<=1050&&y>=60&&y<=1750?visibility:0);
    pos(el,Math.min(x+dx,maxLeft),y+dy);
  }
  function roll(value,k){
    if(k>=1)return value;
    return value.replace(/\d/g,(digit,i)=>String(Math.floor((Number(digit)+10+i)*k)%10));
  }
  function sourceCard(source,p){
    if(!source)return;
    set('sourceName',source.name);
    set('sourceTitle',source.title);
    set('sourceValue',source.value);
    set('sourceDetail',source.detail);
    by('sourceValue').style.backgroundSize=Math.round(ease(p)*100)+'% 100%';
    by('sourceValue').style.backgroundRepeat='no-repeat';
  }
  function paint(t){
    const beat=job.beats.find(b=>t<b.end) || job.beats.at(-1);
    const b=beat.kind, u=t-beat.start, len=beat.end-beat.start;
    const enter=ease(ramp(u,0,.48));
    const leave=1-ramp(u,len-.22,len);
    const gate=enter*leave;
    const hooks=b==='hook';
    visible(by('hook'),hooks ? 1-ramp(u,4.3,5.55) : 0);
    set('hookValue',job.hook.value);
    visible(by('headline'),hooks||b==='cta' ? 0 : gate);
    set('tag',beat.tag);
    set('title',beat.title);
    const displayLine=beat.swapLine&&u>=beat.swapAt ? beat.swapLine : beat.line;
    const count=Math.floor(Array.from(displayLine||'').length*ramp(u,beat.cue??.55,(beat.cue??.55)+.95));
    set('line',Array.from(displayLine||'').slice(0,count).join(''));
    by('line').style.textDecoration=beat.strike&&u>=beat.swapAt ? 'line-through 5px #ff646f' : 'none';
    by('line').style.color=beat.swapLine&&u>=beat.swapAt ? '#ffc83d':'#c4edff';
    visible(by('line'),(hooks?.88:gate));
    by('progress').style.width=(100*t/job.duration)+'%';
    const flashCenter=3.85, flash=Math.max(0,1-Math.abs(t-flashCenter)/.25);
    by('flash').style.opacity=String(flash*.45);
    by('satellite').style.filter=hooks&&t>2.55&&t<4.03?'blur('+Math.sin(ramp(t,2.55,4.03)*Math.PI)*5+'px)':'none';
    const frame=Math.min(track.positions.length-1,Math.max(0,Math.round(t*track.fps)));
    const [center,start,end,island1,island2]=track.positions[frame];
    const showPin=['location','orbit','numbers','evidence','cta'].includes(b) ? gate : b==='route' ? .62 : 0;
    positioned(pin,center,showPin);
    marker.style.translate='0 '+Math.round((b==='location' ? (1-ease(ramp(u,0,.65)))*-125 : 0))+'px';
    const ringPhase=u%1.6/1.6;
    pulse.style.scale=String(.5+ringPhase*1.4);
    pulse.style.opacity=String(u<.45||u>4.9?0:1-ringPhase);
    positioned(siteLabel,center,(b==='location'||b==='cta')?gate:0,42,16);
    positioned(by('island1'),island1,hooks?ramp(t,1.25,2)*(1-ramp(t,2.7,3.4)):0,14,-12,920);
    positioned(by('island2'),island2,hooks?ramp(t,1.25,2)*(1-ramp(t,2.7,3.4)):0,14,-12,920);
    positioned(origin,start,b==='route'&&job.route?ramp(u,1,1.4):0,-10,-10);
    positioned(dest,end,b==='route'&&job.route?ramp(u,beat.destinationCue??4.6,(beat.destinationCue??4.6)+.28):0,-10,-10);
    positioned(by('viewer'),start,b==='route'&&beat.viewer?ramp(u,1,1.4):0,-24,-80);
    set('mapNote',b==='route'?job.route?'Tuyến từ '+job.route.label+' · Ghim vàng là vị trí sân':'Vị trí hai điểm trên bản đồ':b==='cta'?status.siteLabel:'');
    const active={location:'location',orbit:'source',numbers:'stats',evidence:'source',route:'routeCard',cta:'cta'}[b];
    for(const id of names)band(by(id),id===active && (id!=='routeCard'||job.route) ? gate : 0);
    if(b==='numbers'){
      for(const [i,stat] of statNodes.entries()){
        text(stat.value,roll(stat.goal,ease(ramp(u,.25+i*.32,1.05+i*.32))));
        stat.card.style.borderColor=i===1&&u>(beat.highlightCue??1.05)?'#ffc83d':'#396175';
      }
    }
    if(b==='orbit')sourceCard(job.sources[0],ramp(u,beat.cue??.75,(beat.cue??.75)+.55));
    if(b==='evidence') {
      const split=beat.evidenceCue??Math.min(2.3,len*.4);
      const second=u>=split;
      sourceCard(job.sources[second?2:1],ramp(u,second?split+.10:.25,second?split+.73:.85));
    }
    by('button').style.scale=b==='cta'?String(1+.035*Math.sin(2*Math.PI*u/1.75)):'1';
  }
  const clock={t:0};
  const timeline=gsap.timeline({paused:true});
  timeline.to(clock,{t:job.duration,duration:job.duration,ease:'none',onUpdate:()=>paint(clock.t)});
  paint(0);
  return timeline;
};
