import {useEffect,useRef,useState} from 'react';

function StartDialog({onClose}) {
  const closeRef=useRef(null);
  const panelRef=useRef(null);
  useEffect(()=>{
    closeRef.current?.focus();
    const previousOverflow=document.body.style.overflow;
    document.body.style.overflow='hidden';
    function keydown(e){
      if(e.key==='Escape')onClose();
      if(e.key==='Tab'){
        const controls=[...panelRef.current.querySelectorAll('button,a')];
        const first=controls[0],last=controls.at(-1);
        if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus()}
        else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus()}
      }
    }
    document.addEventListener('keydown',keydown);
    return()=>{document.removeEventListener('keydown',keydown);document.body.style.overflow=previousOverflow};
  },[onClose]);
  return <div className="modal-overlay" role="dialog" aria-modal="true" aria-labelledby="start-title" onClick={onClose}>
    <div className="modal-panel" ref={panelRef} onClick={e=>e.stopPropagation()}>
      <button className="close" aria-label="Close" onClick={onClose} ref={closeRef}><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5L19 19M19 5L5 19" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg></button>
      <h2 id="start-title">Start building with Appsmith for free</h2>
      <p>Appsmith’s feature-rich core platform is free for developers and end users</p>
      <div className="modal-actions">
        <a href="https://login.appsmith.com" className="cloud-action"><span>Start on cloud</span></a>
        <a href="https://docs.appsmith.com/getting-started/setup" className="cloud-action"><span>Self-host</span></a>
      </div>
    </div>
  </div>
}

export default function App(){
  const [open,setOpen]=useState(false);
  const [highlight,setHighlight]=useState(false);
  const heroRef=useRef(null),startRef=useRef(null);
  useEffect(()=>{
    const observer=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)){setHighlight(true);observer.disconnect()}},{threshold:.5});
    observer.observe(heroRef.current.querySelector('.highlight'));
    return()=>observer.disconnect();
  },[]);
  function closeDialog(){setOpen(false);startRef.current?.focus()}
  return <main>
    <section id="development-savings" ref={heroRef} aria-labelledby="hero-title">
      <div className="container"><div className="hero-content">
        <h1 id="hero-title"><span>Save </span><span className="highlight">100s of development hours<span className={'highlight-bar'+(highlight?' entered':'')} aria-hidden="true"><span className="highlight-fill"/></span></span><span> and 1000s of development dollars</span></h1>
        <p className="description">Build custom applications more quickly and securely with the leader in open-source low-code development.</p>
        <div className="hero-actions">
          <button ref={startRef} className="cta primary" onClick={()=>setOpen(true)}>Start for free</button>
          <a className="cta secondary" href="https://www.appsmith.com/enterprise" target="_blank" rel="noopener noreferrer">Get a demo</a>
        </div>
      </div></div>
    </section>
    {open&&<StartDialog onClose={closeDialog}/>}
  </main>
}
