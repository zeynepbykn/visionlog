import { useEffect, useRef, useState } from 'react';
import lottie from 'lottie-web';
import connect from './animations/connect.json';
import build from './animations/build.json';
import customize from './animations/customize.json';
import deploy from './animations/deploy.json';
import assetPaths from './assetPaths';

const steps = [
 {title:'Connect', body:'Interact with any LLM, database, SaaS tool or REST/GraphQL API. Self host for secure access to internal data.', data:connect, ratio:1},
 {title:'Build', body:'Use drag-and-drop widgets to quickly assemble responsive UI. Prompt your own widgets in natural language, or code them in JS/HTML/CSS.', data:build, ratio:.8},
 {title:'Customize', body:'Automate workflows, manipulate appearance, and transform data with JS code or natural language prompts. Import your own JS libraries.', data:customize, ratio:1},
 {title:'Deploy and maintain', body:'Version control and merge updates with Git. Automatically deploy merged changes from designated environment branches.', data:deploy, ratio:1}
];
function Icon({index}){return <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinejoin="round" strokeLinecap="round" aria-hidden="true">{index===0?<><path d="M3 4v16c0 1.7 4 3 9 3s9-1.3 9-3V4M21 12c0 1.7-4 3-9 3s-9-1.3-9-3"/><ellipse cx="12" cy="4" rx="9" ry="3"/></>:index===1?<><rect x="1" y="2" width="22" height="20"/><path d="M1 9h22M8 9v13"/></>:<><rect x="2" y="2" width="20" height="20"/><path d="m7 8 4 4-4 4M13 8h4M13 16h4M15 12h2"/></>}</svg>}
function Animation({step,index}){
 const ref=useRef(null);
 useEffect(()=>{
  let data=JSON.parse(JSON.stringify(step.data));let n=0;
  data.assets.forEach(a=>{if(a.p){a.p=assetPaths[index][n++];a.u='';a.e=1;}});
  const anim=lottie.loadAnimation({container:ref.current,renderer:'svg',loop:index===3,autoplay:false,animationData:data,rendererSettings:{preserveAspectRatio:'xMidYMid meet'}});
  let ready=false,visible=false;
  const play=()=>{if(ready&&visible)anim.play()};
  anim.addEventListener('DOMLoaded',()=>{ready=true;play()});
  const observer=new IntersectionObserver(entries=>{for(const e of entries){if(e.isIntersecting&&e.intersectionRatio>=step.ratio){visible=true;play()}else if(!e.isIntersecting){visible=false;anim.goToAndStop(0,true)}}},{threshold:[0,step.ratio]});
  observer.observe(ref.current.parentElement);
  return()=>{observer.disconnect();anim.destroy()};
 },[step,index]);
 return <div ref={ref} className="animation" aria-label={`${step.title} animated illustration`}/>;
}
function Step({step,index}){
 const ref=useRef(null);const [shown,setShown]=useState(false);
 useEffect(()=>{const obs=new IntersectionObserver(entries=>{for(const e of entries){if(e.isIntersecting)setShown(true);else if(e.boundingClientRect.top>0)setShown(false)}},{rootMargin:'0px 0px -25% 0px'});obs.observe(ref.current);return()=>obs.disconnect()},[]);
 return <article id={`workflow-pane-${index}`} className={`pane pane-${index}`}>
  <div ref={ref} className={`step-heading ${shown?'shown':''}`}><div className="connector"/><div className="icon"><Icon index={index}/></div><div className="heading-copy"><h2>{step.title}</h2><p>{step.body}</p></div></div>
  <div className={`visual visual-${index}`}><Animation step={step} index={index}/></div>
 </article>
}
export default function App(){
 const track=useRef(null);const [nav,setNav]=useState({show:false,progress:0});
 useEffect(()=>{const update=()=>{const rect=track.current.getBoundingClientRect();const end=rect.bottom-(innerHeight-900);const length=end-rect.top;setNav({show:rect.top<=0&&end>0,progress:Math.min(1,Math.max(0,Math.round(-rect.top/length*1000)/1000))})};update();addEventListener('scroll',update,{passive:true});addEventListener('resize',update);return()=>{removeEventListener('scroll',update);removeEventListener('resize',update)}},[]);
 return <main id="workflow-section"><section className="intro"><h1>Build custom apps <span className="highlight">80% faster</span></h1><p>Broad data source connectivity. Drag-and-drop Ul building. Complete JS customization.<br/>CI/CD integration with Git. Appsmith makes it easy to build anything.</p></section><section className="workflow"><div ref={track} className="track"><div className="nav-space"><nav aria-label="Workflow steps" className={nav.show?'visible':''}>{['Connect','Build','Customize','Deploy'].map((title,i)=><button key={title} onClick={()=>{const el=document.getElementById(`workflow-pane-${i}`);scrollTo({top:el.getBoundingClientRect().top+scrollY,behavior:'smooth'})}}>{title}</button>)}<div className="progress" style={{width:`${nav.progress*100}%`}}/></nav></div><div className="panes">{steps.map((s,i)=><Step key={s.title} step={s} index={i}/>)}</div></div><div className="cta"><button>Explore the product</button></div></section></main>
}
