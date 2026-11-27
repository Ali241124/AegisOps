import React, { useState, useEffect } from 'react';
import screensData from './data/screensData.json';

interface ScreenInfo {
  title: string;
  icon: string;
  filename: string;
  html: string;
}

const SCREENS = screensData as Record<string, ScreenInfo>;

// Normalize route names from filenames or hashes
const normalizeKey = (raw: string): string => {
  const clean = raw.replace('#/', '').replace('#', '').replace('.html', '').trim().toLowerCase();
  const map: Record<string, string> = {
    overview: 'overview',
    infrastructure: 'infrastructure',
    incidents: 'incidents',
    investigation: 'investigation',
    orchestration: 'orchestration',
    remediation: 'remediation',
    ml_monitoring: 'ml_monitoring',
    'ml-monitoring': 'ml_monitoring',
    llm_observability: 'llm_observability',
    'llm-observability': 'llm_observability',
    pipeline: 'pipeline',
    'data-pipeline': 'pipeline',
    chaos: 'chaos',
    memory: 'memory',
    experiments: 'experiments',
    audit_security: 'audit_security',
    'audit-security': 'audit_security',
    audit: 'audit_security',
    integrations: 'integrations',
    settings: 'settings',
  };
  return map[clean] || (SCREENS[clean] ? clean : 'overview');
};

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>(() => {
    return normalizeKey(window.location.hash);
  });

  useEffect(() => {
    const onHashChange = () => {
      const key = normalizeKey(window.location.hash);
      setActiveTab(key);
    };
    window.addEventListener('hashchange', onHashChange);
    return () => window.removeEventListener('hashchange', onHashChange);
  }, []);

  // Listen for navigation messages from within the active screen iframe
  useEffect(() => {
    const handleMessage = (event: MessageEvent) => {
      if (event.data && typeof event.data === 'object' && event.data.type === 'NAVIGATE') {
        const target = normalizeKey(event.data.target);
        if (SCREENS[target]) {
          setActiveTab(target);
          window.location.hash = `#/${target}`;
        }
      }
    };
    window.addEventListener('message', handleMessage);
    return () => window.removeEventListener('message', handleMessage);
  }, []);

  const currentScreen = SCREENS[activeTab] || SCREENS['overview'];

  // Inject a postMessage interceptor so clicking sidebar links inside the iframe switches the React state immediately
  const processedHtml = currentScreen.html.replace(
    '</body>',
    `
    <script>
    (function() {
      document.addEventListener('click', function(e) {
        var target = e.target.closest('a');
        if (!target) return;
        var href = target.getAttribute('href');
        if (!href || href.startsWith('http') || href.startsWith('//') || href === '#') return;
        
        e.preventDefault();
        e.stopPropagation();
        var page = href.replace('.html', '').replace('../', '').replace('#', '').trim();
        window.parent.postMessage({ type: 'NAVIGATE', target: page }, '*');
      }, true);
    })();
    </script>
    </body>
    `
  );

  return (
    <div className="w-screen h-screen overflow-hidden bg-surface m-0 p-0 flex flex-col">
      <iframe
        key={activeTab}
        title={currentScreen.title}
        srcDoc={processedHtml}
        className="w-full h-full flex-1 border-none m-0 p-0 block"
        style={{ width: '100vw', height: '100vh', border: 'none', display: 'block' }}
        sandbox="allow-scripts allow-same-origin allow-forms"
      />
    </div>
  );
};

export default App;
