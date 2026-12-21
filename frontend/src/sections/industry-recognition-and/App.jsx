import React, { useEffect, useRef, useState } from 'react';

const ratings = [
  { image: 'https://assets.21st.dev/42nd/studio/01d5186faea1333decd92456a400e62fc7d50b441b281fa434751b942100760e/assets/g2.avif', label: 'G2 rating', score: '4.7/5' },
  { image: 'https://assets.21st.dev/42nd/studio/01d5186faea1333decd92456a400e62fc7d50b441b281fa434751b942100760e/assets/product-hunt.avif', label: 'Product Hunt rating', score: '4.9/5' },
  { image: 'https://assets.21st.dev/42nd/studio/01d5186faea1333decd92456a400e62fc7d50b441b281fa434751b942100760e/assets/capterra.avif', label: 'Capterra rating', score: '5/5' },
];

export default function App() {
  const heading = useRef(null);
  const [revealed, setRevealed] = useState(false);
  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        setRevealed(true);
        observer.disconnect();
      }
    }, { threshold: 0.25 });
    observer.observe(heading.current);
    return () => observer.disconnect();
  }, []);

  return (
    <main>
      <section id="recognition" aria-label="Industry recognition and ratings">
        <div className="container">
          <div className="heading-wrap">
            <h2 ref={heading}>
              <span className="highlight">Appsmith is a leader<span aria-hidden="true" className={`highlight-bar${revealed ? ' revealed' : ''}`}><span className="highlight-fill" /></span></span>
              <span> in digital process automation and low-code development</span>
            </h2>
          </div>
          <div className="awards">
            <img src="https://assets.21st.dev/42nd/studio/01d5186faea1333decd92456a400e62fc7d50b441b281fa434751b942100760e/assets/awards.avif" alt="Spring 2025 G2 awards: Grid Leader, Momentum Leader, Fastest Implementation, Best Estimated ROI, and Best Support for mid-market" />
          </div>
          <div className="ratings">
            {ratings.map(rating => <div className="rating" key={rating.score}>
              <div className="rating-image"><img src={rating.image} alt={rating.label} /></div>
              <span>{rating.score}</span>
            </div>)}
          </div>
        </div>
      </section>
    </main>
  );
}
