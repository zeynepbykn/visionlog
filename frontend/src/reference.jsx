import { createRoot } from 'react-dom/client'
import GlobalNavigation from './sections/global-navigation/App.jsx'
import './sections/global-navigation/style.css'
import DevelopmentSavingsHero from './sections/development-savings-hero/App.jsx'
import './sections/development-savings-hero/style.css'
import ApplicationUseCase from './sections/application-use-case/App.jsx'
import './sections/application-use-case/style.css'
import CustomerLogos from './sections/customer-logos/App.jsx'
import './sections/customer-logos/style.css'
import AiApplicationDevelopment from './sections/ai-application-development/App.jsx'
import './sections/ai-application-development/style.css'
import CustomApplication from './sections/custom-application/App.jsx'
import './sections/custom-application/style.css'
import CustomerSuccessStories from './sections/customer-success-stories/App.jsx'
import './sections/customer-success-stories/style.css'
import IndustryRecognitionAnd from './sections/industry-recognition-and/App.jsx'
import './sections/industry-recognition-and/style.css'
import DeveloperFirstCapabilities from './sections/developer-first-capabilities/App.jsx'
import './sections/developer-first-capabilities/style.css'
import EnterpriseSecurityAnd from './sections/enterprise-security-and/App.jsx'
import './sections/enterprise-security-and/style.css'
import GetStartedConversionPanel from './sections/get-started-conversion-panel/App.jsx'
import './sections/get-started-conversion-panel/style.css'
import GlobalFooter from './sections/global-footer/App.jsx'
import './sections/global-footer/style.css'

createRoot(document.getElementById('root')).render(
  <>
    <div className="global-navigation-root"><GlobalNavigation /></div>
    <div className="development-savings-hero-root"><DevelopmentSavingsHero /></div>
    <div className="application-use-case-root"><ApplicationUseCase /></div>
    <div className="customer-logos-root"><CustomerLogos /></div>
    <div className="ai-application-development-root"><AiApplicationDevelopment /></div>
    <div className="custom-application-root"><CustomApplication /></div>
    <div className="customer-success-stories-root"><CustomerSuccessStories /></div>
    <div className="industry-recognition-and-root"><IndustryRecognitionAnd /></div>
    <div className="developer-first-capabilities-root"><DeveloperFirstCapabilities /></div>
    <div className="enterprise-security-and-root"><EnterpriseSecurityAnd /></div>
    <div className="get-started-conversion-panel-root"><GetStartedConversionPanel /></div>
    <div className="global-footer-root"><GlobalFooter /></div>
  </>
)
