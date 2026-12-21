import {useEffect, useRef, useState} from 'react';

const capabilities = [
  {image:'https://assets.21st.dev/42nd/studio/23becdf4efbf0acba4b9b04b22939d44a0cb920188adfe904934488c14d3d837/assets/asset0.svg', title:'Manage variables, functions, and logic in a centralized IDE', text:'Don’t dribble code across individual widgets or workflow steps. Write reusable code blocks in an IDE with built-in auto-complete, multi-line editing, debugging, and linting.', href:'https://docs.appsmith.com/advanced-concepts/embed-appsmith-into-existing-application'},
  {image:'https://assets.21st.dev/42nd/studio/23becdf4efbf0acba4b9b04b22939d44a0cb920188adfe904934488c14d3d837/assets/asset1.avif', title:'Use prompts to generate code, not abstractions', text:'Appsmith’s copilots allow you to create custom widgets and workflow logic in code. Start with natural language, and easily customize generated code for full control.', href:'https://docs.appsmith.com/getting-started/setup/instance-configuration/authentication'},
  {image:'https://assets.21st.dev/42nd/studio/23becdf4efbf0acba4b9b04b22939d44a0cb920188adfe904934488c14d3d837/assets/asset2.avif', title:'Fully maintained open-source edition under Apache 2.0 license', text:'Build with the transparency and security that comes with an open source solution. Appsmith Community Edition is fully maintained, community supported, and has a public roadmap.', href:'https://www.appsmith.com/blog/appsmith-business-for-teams-who-need-more-for-their-internal-tools', sameTab:true},
  {image:'https://assets.21st.dev/42nd/studio/23becdf4efbf0acba4b9b04b22939d44a0cb920188adfe904934488c14d3d837/assets/asset3.svg', title:'Integrate with Git to collaborate, manage versions, and merge updates', text:'Sync to a git repository, and use the same dev workflows. Designate dev/staging/prod environment branches, commit changes, review pull requests, and deploy with your CI/CD processes.', href:'https://docs.appsmith.com/getting-started/setup'}
];

function useEntry() {
  const ref=useRef(null);
  const [visible,setVisible]=useState(false);
  useEffect(()=>{
    const observer=new IntersectionObserver(([entry])=>{if(entry.isIntersecting){setVisible(true);observer.disconnect();}}, {threshold:0});
    observer.observe(ref.current);
    return ()=>observer.disconnect();
  },[]);
  return [ref,visible];
}
function Card({item,index}) {
  const [ref,visible]=useEntry();
  return <article ref={ref} className={`card card-${index} ${visible?'entered':''}`}>
    <a href={item.href} target={item.sameTab?undefined:'_blank'} rel={item.sameTab?undefined:'noopener noreferrer'}>
      <div className="illustration"><img src={item.image} alt="" /></div>
      <div className="copy"><h3>{item.title}</h3><p>{item.text}</p></div>
    </a>
  </article>
}
export default function App(){
  const [ref,visible]=useEntry();
  return <main id="developer-capabilities">
    <section className="intro" ref={ref} aria-labelledby="section-title">
      <div className="container"><div className="intro-copy">
        <h2 id="section-title"><span className="highlight">Developer-first<span className={`highlight-bar ${visible?'entered':''}`} aria-hidden="true"><span /></span></span> low-code development</h2>
        <p>Whether you’re prompting or coding, Appsmith offers full transparency and code-level control over every aspect of application development.</p>
      </div></div>
    </section>
    <section className="capabilities" aria-label="Developer-first capabilities"><div className="container"><div className="cards">{capabilities.map((item,index)=><Card key={item.title} item={item} index={index}/>)}</div></div></section>
  </main>
}
