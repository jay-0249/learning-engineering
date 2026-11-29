/* Concepts in Motion — a tiny step player.
   Usage:
     const P = Motion.player({
       svg: document.querySelector('#stage svg'),
       steps: [ {title, body, draw(svg, t, api)} , ... ],   // t: 0..1 progress within the step
       stepMs: 2600 });
   draw() is called every frame with t easing from 0 to 1; draw the whole frame each time (idempotent).
   Helpers on Motion: el(tag, attrs, parent), clear(svg), lerp, ease, css(var) */
(function(){
  const NS='http://www.w3.org/2000/svg';
  const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const M={
    el(tag,a={},p){const e=document.createElementNS(NS,tag);for(const k in a){if(k==='text')e.textContent=a[k];else e.setAttribute(k,a[k]);}if(p)p.appendChild(e);return e;},
    clear(svg){while(svg.lastChild)svg.removeChild(svg.lastChild);},
    lerp(a,b,t){return a+(b-a)*t;},
    ease(t){return t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;},
    clamp(x,a=0,b=1){return Math.max(a,Math.min(b,x));},
    seg(t,a,b){return M.clamp((t-a)/(b-a));}, // sub-progress of t within [a,b]
    css(v){return getComputedStyle(document.documentElement).getPropertyValue(v).trim();},
    player(o){
      const {svg,steps}=o; let i=0,t=reduce?1:0,playing=false,last=0,speed=1;const stepMs=o.stepMs||2800;
      const q=s=>document.querySelector(s);
      const cap={n:q('[data-stepn]'),t:q('[data-ct]'),b:q('[data-cb]')};
      const play=q('[data-play]'),prev=q('[data-prev]'),next=q('[data-next]'),scrub=q('[data-scrub]'),sp=q('[data-speed]'),rs=q('[data-restart]');
      if(scrub){scrub.max=steps.length-1;}
      function render(){M.clear(svg);steps[i].draw(svg,M.ease(M.clamp(t)),M);
        if(cap.n)cap.n.textContent=`Step ${i+1} of ${steps.length}`;if(cap.t)cap.t.textContent=steps[i].title;if(cap.b)cap.b.innerHTML=steps[i].body;
        if(scrub)scrub.value=i;if(prev)prev.disabled=i===0;if(next)next.disabled=i===steps.length-1&&t>=1;
        if(play)play.textContent=playing?'Pause':(i===steps.length-1&&t>=1?'Replay':'Play');}
      function go(k,anim=true){i=Math.max(0,Math.min(steps.length-1,k));t=(anim&&!reduce)?0:1;render();}
      function frame(ts){if(!playing){last=0;return;}if(!last)last=ts;const dt=(ts-last)*speed;last=ts;t+=dt/stepMs;
        if(t>=1){t=1;render();if(i<steps.length-1){i++;t=0;}else{playing=false;render();return;}}render();requestAnimationFrame(frame);}
      function toggle(){if(playing){playing=false;render();return;}if(i===steps.length-1&&t>=1){i=0;t=0;}playing=true;last=0;render();requestAnimationFrame(frame);}
      play&&play.addEventListener('click',toggle);
      prev&&prev.addEventListener('click',()=>{playing=false;go(i-1,false);});
      next&&next.addEventListener('click',()=>{playing=false;if(t<1){t=1;render();}else go(i+1);if(!reduce){playing=false;animateOnce();}});
      rs&&rs.addEventListener('click',()=>{playing=false;go(0);});
      scrub&&scrub.addEventListener('input',()=>{playing=false;go(+scrub.value,false);});
      sp&&sp.addEventListener('change',()=>{speed=+sp.value;});
      function animateOnce(){if(t>=1)return;const s=performance.now();const t0=t;(function f(ts){if(playing)return;t=Math.min(1,t0+(ts-s)/stepMs*speed);render();if(t<1)requestAnimationFrame(f);})(s);}
      document.addEventListener('keydown',e=>{if(e.target.closest('input,select,textarea'))return;
        if(e.key===' '){e.preventDefault();toggle();} if(e.key==='ArrowRight'){next&&next.click();} if(e.key==='ArrowLeft'){prev&&prev.click();}});
      matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change',render); addEventListener('le-theme',render);
      new MutationObserver(render).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
      addEventListener('resize',render);
      i=0;t=1;render(); // complete still frame at rest (step 1 fully drawn)
      return {go,render};
    },
    flips(){document.querySelectorAll('.flip').forEach(b=>{b.setAttribute('aria-pressed','false');b.addEventListener('click',()=>{const on=b.classList.toggle('on');b.setAttribute('aria-pressed',String(on));});});},
    wide(){return document.querySelector('.stage').clientWidth>640;}
  };
  window.Motion=M;
})();
