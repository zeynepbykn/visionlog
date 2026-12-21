import {useEffect, useRef, useState} from 'react';

const demos = [
  {name:'Support Apps', text:'Create customer dashboards that supercharge agent productivity', src:'https://assets.21st.dev/42nd/studio/4420fdaa2d74403f3a12b26333a5217c8aa2d8582cc57b80f8c72023c9cdedb0/assets/support.mp4', href:'https://www.appsmith.com/solution/customer-support', height:1456},
  {name:'AI Apps', text:'Add AI interactions to internal apps using your data', src:'https://assets.21st.dev/42nd/studio/4420fdaa2d74403f3a12b26333a5217c8aa2d8582cc57b80f8c72023c9cdedb0/assets/ai.mp4', href:'https://www.appsmith.com/ai/low-code', height:1412},
  {name:'IT Apps', text:'Build UIs on top of workflow scripts for fast, secure execution', src:'https://assets.21st.dev/42nd/studio/4420fdaa2d74403f3a12b26333a5217c8aa2d8582cc57b80f8c72023c9cdedb0/assets/it.mp4', href:'https://www.appsmith.com/solution/it-automation', height:1412},
  {name:'Salesforce Apps', text:'Develop enterprise app extensions that reduce seat license costs', src:'https://assets.21st.dev/42nd/studio/4420fdaa2d74403f3a12b26333a5217c8aa2d8582cc57b80f8c72023c9cdedb0/assets/salesforce.mp4', href:'https://www.appsmith.com/solution/enterprise-app-extensions', height:1456},
];

export default function App(){
  const [active,setActive] = useState(0);
  const [drag,setDrag] = useState(0);
  const [settling,setSettling] = useState(false);
  const videos=useRef([]), track=useRef(null), start=useRef(null), previous=useRef(0);
  useEffect(()=>{
    const current=videos.current[active];
    current.loop=true;
    current.play().catch(()=>{});
    const old=previous.current;
    if(old!==active) videos.current[old].loop=false;
    previous.current=active;
    if(old!==active) setTimeout(()=>{if(previous.current!==old) videos.current[old]?.pause();},1500);
  },[active]);
  function choose(i){setSettling(false);setDrag(0);setActive(i);}
  function down(e){if(e.target.closest('a'))return;start.current={x:e.clientX,time:performance.now()}; e.currentTarget.setPointerCapture(e.pointerId);setSettling(false);}
  function move(e){if(start.current)setDrag(e.clientX-start.current.x);}
  function up(e){if(!start.current)return;const delta=e.clientX-start.current.x; const elapsed=performance.now()-start.current.time;start.current=null;setSettling(true);if(Math.abs(delta)>track.current.clientWidth*.18 || (Math.abs(delta)>35 && elapsed<500))setActive(a=>Math.max(0,Math.min(3,a+(delta<0?1:-1))));setDrag(0);}
  return <main><section id="showcase-ai" aria-label="Application use cases"><div className="container"><div className="showcase">
    <div className="tabs-wrap"><div className="tabs" role="tablist" aria-label="Application types">
      {demos.map((d,i)=><button key={d.name} type="button" id={'tab-'+i} role="tab" aria-selected={active===i} aria-controls={'demo-'+i} onClick={()=>choose(i)} onKeyDown={e=>{let n=e.key==='ArrowRight'?Math.min(3,i+1):e.key==='ArrowLeft'?Math.max(0,i-1):e.key==='Home'?0:e.key==='End'?3:null;if(n!==null){e.preventDefault();choose(n);e.currentTarget.parentElement.children[n].focus();}}} className={active===i?'selected':''}>{d.name}</button>)}
      <div className="underline" style={{transform:`translateX(${active*100}%)`}} />
    </div></div>
    <div className="carousel" onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up}>
      <div className={'track'+(settling?' settling':'')} ref={track} style={{transform:`translate3d(calc(${-active*100}% - ${active*24}px + ${drag}px),0,0)`}}>
        {demos.map((d,i)=><div key={d.name} id={'demo-'+i} role="tabpanel" aria-labelledby={'tab-'+i} aria-hidden={active!==i} className={'slide '+(active===i?'active':'')}>
          <div className="copy"><div className="description">{d.text}</div><div className="cta"><a href={d.href} target="_blank" rel="noopener noreferrer" tabIndex={active===i?0:-1}>Explore</a></div></div>
          <video ref={e=>videos.current[i]=e} src={d.src} width="2588" height={d.height} muted playsInline preload="metadata" autoPlay={i===0} loop={i===active} aria-label={d.name+' application demonstration'} />
        </div>)}
      </div>
    </div>
  </div></div></section></main>;
}
