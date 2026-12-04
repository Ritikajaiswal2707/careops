// Product analytics (Mixpanel). Off unless the server has MIXPANEL_TOKEN set.
// Privacy: no cookies, no IP (ip=0), honours Do Not Track, and only sends event
// names with counts/flags. Never sends note text, messages, names or appointment ids.
window.track = function(){};
(async function(){
  try {
    if(navigator.doNotTrack === '1' || window.doNotTrack === '1') return;
    const cfg = await fetch('/api/config').then(r => r.json()).catch(() => null);
    if(!cfg || !cfg.mixpanel_token) return;
    let id;
    try {
      id = localStorage.getItem('careops_anon_id');
      if(!id){ id = (crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2) + Date.now()); localStorage.setItem('careops_anon_id', id); }
    } catch(e){ id = 'session-' + Date.now(); }
    const session = 's' + Date.now().toString(36);
    window.track = function(event, props){
      const payload = [{event, properties: Object.assign({
        token: cfg.mixpanel_token, distinct_id: id, time: Date.now(), $insert_id: crypto.randomUUID ? crypto.randomUUID() : String(Math.random()),
        session_id: session, app: 'careops-demo'}, props || {})}];
      try {
        // Same simple form request Mixpanel's own JS library uses, so no CORS preflight.
        fetch('https://api.mixpanel.com/track/?ip=0', {method: 'POST', mode: 'no-cors', keepalive: true,
          headers: {'Content-Type': 'application/x-www-form-urlencoded'},
          body: 'data=' + encodeURIComponent(btoa(JSON.stringify(payload)))});
      } catch(e){}
    };
    window.track('Page Viewed', {width_bucket: innerWidth < 600 ? 'mobile' : 'desktop'});
  } catch(e){}
})();
