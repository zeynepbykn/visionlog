import {useEffect,useRef} from 'react';
const logos=[
  {
    "name": "GSK",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-0.avif",
    "width": 104,
    "height": 32
  },
  {
    "name": "HeyJobs",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-1.avif",
    "width": 113,
    "height": 31
  },
  {
    "name": "Twilio",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-2.avif",
    "width": 104,
    "height": 32
  },
  {
    "name": "Dropbox",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-3.avif",
    "width": 142,
    "height": 28
  },
  {
    "name": "Omron",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-4.svg",
    "width": 145,
    "height": 28
  },
  {
    "name": "Allianz",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-5.svg",
    "width": 116,
    "height": 30
  },
  {
    "name": "Amazon Web Services",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-6.svg",
    "width": 62,
    "height": 38
  },
  {
    "name": "Amyris",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-7.svg",
    "width": 104,
    "height": 32
  },
  {
    "name": "FOX",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-8.avif",
    "width": 79,
    "height": 35
  },
  {
    "name": "Great Wolf Lodge",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-9.avif",
    "width": 42,
    "height": 42
  },
  {
    "name": "Happay",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-10.svg",
    "width": 114,
    "height": 31
  },
  {
    "name": "Zuora",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-11.svg",
    "width": 138,
    "height": 29
  },
  {
    "name": "Bytedance",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-12.svg",
    "width": 157,
    "height": 28
  },
  {
    "name": "Northeastern University",
    "src": "https://assets.21st.dev/42nd/studio/afd5e5af80512c2ffdd612de7ae912e5dc5c6f655c9d1f5bff4ba763d1f0c719/assets/logo-13.svg",
    "width": 99,
    "height": 32
  }
];
function useMotion(ref){
 useEffect(()=>{
  const el=ref.current,media=matchMedia('(prefers-reduced-motion: reduce)');
  let raf=0,last=0,phase=0,speed=1,tween=null,y=scrollY,scrollTime=performance.now(),peak=0,settle=false;
  const draw=()=>el.style.transform=`translate3d(${-25+25*phase}%,0,0)`;
  const scroll=()=>{
   const now=performance.now(),delta=scrollY-y,dt=Math.max(now-scrollTime,8);
   y=scrollY;scrollTime=now;
   const r=el.getBoundingClientRect();
   if(!delta||r.bottom<=0||r.top>=innerHeight)return;
   peak=Math.max(1000*Math.abs(delta/dt),peak*Math.exp(-dt/400));
   tween={from:speed,to:Math.sign(delta)*Math.min(1.75,Math.max(1,peak/200)),start:now,duration:1000};
   settle=delta>0;
  };
  const tick=now=>{
   const dt=Math.min((now-(last||now))/1000,.1);last=now;
   if(settle&&now-scrollTime>120){tween={from:speed,to:1,start:now,duration:2000};settle=false}
   if(tween){const t=Math.min(1,(now-tween.start)/tween.duration);speed=tween.from+(tween.to-tween.from)*(1-(1-t)*(1-t));if(t===1)tween=null}
   phase+=speed*dt/100;phase-=Math.floor(phase);draw();raf=requestAnimationFrame(tick);
  };
  const reset=()=>{cancelAnimationFrame(raf);removeEventListener('scroll',scroll);if(media.matches){el.style.transform='translate3d(-25%,0,0)';return}last=0;y=scrollY;draw();addEventListener('scroll',scroll,{passive:true});raf=requestAnimationFrame(tick)};
  media.addEventListener('change',reset);reset();
  return()=>{cancelAnimationFrame(raf);removeEventListener('scroll',scroll);media.removeEventListener('change',reset)};
 },[ref]);
}
function LogoRow({items}){
 const ref=useRef(null);useMotion(ref);
 return <div className="logo-row"><div className="logo-track" ref={ref}><div className="logo-set">{Array.from({length:4},(_,copy)=>items.map(logo=><div className="logo" key={copy+logo.name} style={{width:logo.width,height:logo.height}}><img src={logo.src} alt={copy===0?logo.name:''} width={logo.width} height={logo.height} draggable="false"/></div>))}</div></div><div className="fade fade-left"/><div className="fade fade-right"/></div>
}
export default function App(){return <main><section id="customer-logos" aria-label="Our customers"><div className="top-space"/><div className="first-row"><LogoRow items={logos.slice(0,7)}/></div><div className="second-row"><LogoRow items={logos.slice(7)}/></div></section></main>}
