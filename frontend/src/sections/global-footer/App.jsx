import data from './footer-data.json';

export default function App() {
  return <footer id="global-footer" aria-labelledby="footer-heading">
    <h2 id="footer-heading" className="sr-only">Footer</h2>
    <section className="footer-container">
      <div className="footer-grid">
        <div className="brand">
          <a href="https://www.appsmith.com/" className="brand-home"><img src="https://assets.21st.dev/42nd/studio/23fac6bc27fc6ce416ba2d7ffbcd09bae26c9481bb90cfb3aa88743b6ab0ef68/assets/appsmith.svg" width="128" height="22" alt="Appsmith Logo" /></a>
          <p>Open-source internal tool builder</p>
          <a href="mailto:sales@appsmith.com" target="_blank" rel="noopener noreferrer" className="email">sales@appsmith.com</a>
          <a href="https://www.aicpa.org/soc4so" target="_blank" rel="noopener noreferrer" aria-label="AICPA Website - SOC for Service Organizations" className="certification"><img src="https://assets.21st.dev/42nd/studio/23fac6bc27fc6ce416ba2d7ffbcd09bae26c9481bb90cfb3aa88743b6ab0ef68/assets/aicpa.png" width="100" height="100" alt="AICPA Logo" /></a>
        </div>
        <div className="link-columns">
          {data.columns.map(column => <div key={column.heading}>
            <h3>{column.heading}</h3>
            <ul>{column.links.map(link => <li key={link.text}><a className="nav-link" href={link.href} target={link.blank ? '_blank' : undefined} rel={link.blank ? 'noopener noreferrer' : undefined}><span aria-hidden="true" />{link.text}</a></li>)}</ul>
          </div>)}
        </div>
      </div>
      <hr />
      <div className="footer-bottom">
        <p>© 2026 Appsmith, Inc. All rights reserved.</p>
        <ul className="social-links">{data.socials.map(social => <li key={social.label}><a href={social.href} aria-label={social.label} target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" width="28" height="28" fill="currentColor" aria-hidden="true"><path d={social.path} /></svg></a></li>)}</ul>
      </div>
    </section>
  </footer>;
}
