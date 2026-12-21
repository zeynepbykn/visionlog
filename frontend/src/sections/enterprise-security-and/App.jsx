import {useEffect, useRef, useState} from 'react';

const features = [
  ['Self-hosting with air-gapped deployment options', 'Run any edition of Appsmith in your infrastructure.', 'https://assets.21st.dev/42nd/studio/693c7c3de17fca2be07df4600eedfe2820fb9c4a814d3460e9b95561c0c86485/assets/icon-0.svg'],
  ['Embeddable within existing apps with shared logins', 'Extend the functionality of your legacy and SaaS applications.', 'https://assets.21st.dev/42nd/studio/693c7c3de17fca2be07df4600eedfe2820fb9c4a814d3460e9b95561c0c86485/assets/icon-1.svg'],
  ['Open source under Apache 2.0 license', 'Build with high transparency and low vendor risk.', 'https://assets.21st.dev/42nd/studio/693c7c3de17fca2be07df4600eedfe2820fb9c4a814d3460e9b95561c0c86485/assets/icon-2.svg'],
  ['SAML and OIDC SSO', 'Secure authentication and authorization with your login provider.', 'https://assets.21st.dev/42nd/studio/693c7c3de17fca2be07df4600eedfe2820fb9c4a814d3460e9b95561c0c86485/assets/icon-3.svg'],
  ['Role-based access controls', 'Customize granular roles, groups, and permissions.', 'https://assets.21st.dev/42nd/studio/693c7c3de17fca2be07df4600eedfe2820fb9c4a814d3460e9b95561c0c86485/assets/icon-4.svg'],
  ['SCIM-based user provisioning', 'Import users and roles from your IdP.', 'https://assets.21st.dev/42nd/studio/693c7c3de17fca2be07df4600eedfe2820fb9c4a814d3460e9b95561c0c86485/assets/icon-5.svg'],
  ['Audit logging', 'Track organizational use and remediate issues.', 'https://assets.21st.dev/42nd/studio/693c7c3de17fca2be07df4600eedfe2820fb9c4a814d3460e9b95561c0c86485/assets/icon-6.svg'],
  ['SOC 2 Type II', 'Proven security processes and controls.', 'https://assets.21st.dev/42nd/studio/693c7c3de17fca2be07df4600eedfe2820fb9c4a814d3460e9b95561c0c86485/assets/icon-7.svg'],
  ['Award-winning support', 'Development and deployment assistance with rapid response SLAs.', 'https://assets.21st.dev/42nd/studio/693c7c3de17fca2be07df4600eedfe2820fb9c4a814d3460e9b95561c0c86485/assets/icon-8.svg'],
];

function Highlight({children}) {
  const word = useRef(null);
  const [visible, setVisible] = useState(false);
  useEffect(() => {
    const observer = new IntersectionObserver(entries => {
      if (entries.some(entry => entry.isIntersecting)) {
        setVisible(true);
        observer.disconnect();
      }
    }, {threshold: 0.5});
    observer.observe(word.current);
    return () => observer.disconnect();
  }, []);
  return <span ref={word} className="highlight">{children}<span aria-hidden="true" className={`highlight-bar ${visible ? 'visible' : ''}`}><span className="highlight-fill" /></span></span>;
}

export default function App() {
  return <main id="enterprise-security">
    <section className="intro" aria-labelledby="security-heading">
      <div className="container"><div className="intro-content">
        <h1 id="security-heading"><Highlight>Enterprise scale</Highlight>{' security, and governance'}</h1>
        <p>Deliver custom software lightning-fast with the user and access controls, compliance, uptime, and deployment options required for enterprise teams.</p>
      </div></div>
    </section>
    <section className="features" aria-label="Enterprise security features">
      <div className="container"><div className="feature-grid">
        {features.map(([title, description, icon]) => <article className="card" key={title}><div className="card-content">
          <div className="icon"><img src={icon} width="20" height="20" alt="" /></div>
          <div className="card-copy"><h2>{title}</h2><p>{description}</p></div>
          <div className="card-glow" aria-hidden="true" />
        </div></article>)}
      </div></div>
    </section>
  </main>;
}
