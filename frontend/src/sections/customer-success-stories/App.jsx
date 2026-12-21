import { useEffect, useRef, useState } from 'react';

const stories = [
  { name: 'GSK', tag: 'Automate manual processes', image: 'https://assets.21st.dev/42nd/studio/7d94978e1836e716968df3084ba3d0d719f5907519b700711f57d3bbf1bc1ea7/assets/asset-0.avif', logo: 'https://assets.21st.dev/42nd/studio/7d94978e1836e716968df3084ba3d0d719f5907519b700711f57d3bbf1bc1ea7/assets/asset-1.svg', href: 'https://www.appsmith.com/case-studies/gsk', text: 'built an app to patch their fleet of 3,500 Linux servers in just one sprint.' },
  { name: 'Block', tag: 'Streamline customer support', image: 'https://assets.21st.dev/42nd/studio/7d94978e1836e716968df3084ba3d0d719f5907519b700711f57d3bbf1bc1ea7/assets/asset-2.avif', logo: 'https://assets.21st.dev/42nd/studio/7d94978e1836e716968df3084ba3d0d719f5907519b700711f57d3bbf1bc1ea7/assets/asset-3.avif', href: 'https://www.appsmith.com/case-studies/hifi', text: 'processes new customer applications 50% faster.' },
  { name: 'F22 labs', tag: 'Reduce seat licenses', image: 'https://assets.21st.dev/42nd/studio/7d94978e1836e716968df3084ba3d0d719f5907519b700711f57d3bbf1bc1ea7/assets/asset-4.avif', logo: 'https://assets.21st.dev/42nd/studio/7d94978e1836e716968df3084ba3d0d719f5907519b700711f57d3bbf1bc1ea7/assets/asset-5.avif', href: 'https://www.appsmith.com/case-studies/f22-labs', text: 'saved $1,200 a month by developing custom extensions to their project management platform.' },
  { name: 'HeyJobs', tag: 'Modernize legacy applications', image: 'https://assets.21st.dev/42nd/studio/7d94978e1836e716968df3084ba3d0d719f5907519b700711f57d3bbf1bc1ea7/assets/asset-6.avif', logo: 'https://assets.21st.dev/42nd/studio/7d94978e1836e716968df3084ba3d0d719f5907519b700711f57d3bbf1bc1ea7/assets/asset-7.avif', href: 'https://www.appsmith.com/case-studies/heyjobs', text: 'adds new features to their campaign management and budgeting applications 90% faster.' },
];

export default function App() {
  const highlight = useRef(null);
  const [entered, setEntered] = useState(false);
  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) { setEntered(true); observer.disconnect(); }
    });
    observer.observe(highlight.current);
    return () => observer.disconnect();
  }, []);
  return <main>
    <section id="customer-stories" aria-labelledby="stories-heading">
      <div className="container">
        <header className="intro">
          <h2 id="stories-heading">Leading companies are</h2>
          <h2><span ref={highlight} className="highlight">&nbsp;innovating with Appsmith<span aria-hidden="true" className={`highlight-bar ${entered ? 'entered' : ''}`}><span /></span></span></h2>
          <p>From startups to enterprises, businesses are improving operations and increasing efficiency by building custom apps on Appsmith.</p>
        </header>
        <div className="stories-grid">
          {stories.map(story => <a className="story" href={story.href} key={story.name}>
            <div className="category"><span>{story.tag}</span><div className="divider" /></div>
            <img className="story-image" src={story.image} alt="" />
            <div className="logo"><img src={story.logo} alt={story.name} /></div>
            <p><strong>{story.name} </strong>{story.text}</p>
          </a>)}
        </div>
      </div>
    </section>
  </main>;
}
