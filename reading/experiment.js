(() => {
  "use strict";
  // The print illustration uses the exact same sampler as the browser.
  if (typeof document === "undefined" && typeof module !== "undefined") {
    module.exports = {simulate, threshold};
    return;
  }
  const root = document.getElementById("experiment");
  const el = name => root.querySelector("#br-"+name);
  const accent = "var(--accent)", second = "var(--second)";
  const paper = "var(--paper)", line = "var(--rule)", muted = "var(--muted)", ink = "var(--ink)";
  const ntext = x => Number(x.toFixed(2)).toString().replace("-","−");
  const signed = (x,d=2) => (Math.abs(x)<.5*10**(-d) ? "0" :
    (x>0 ? "+" : "−")+Math.abs(x).toFixed(d));
  const dec = x => x.toFixed(2);
  const clamp = (x,lo,hi) => Math.max(lo,Math.min(hi,x));
  const name = side => side>0 ? "right" : "left";
  const label = (x,y,text,fill=muted,anchor="middle",extra="") =>
    `<text x="${x}" y="${y}" text-anchor="${anchor}" fill="${fill}" ${extra}>${text}</text>`;


  // An embedded Brownian walk, D = 1. In an interval of half-width r
  // centered at the particle, the exit sign is fair and independent of
  // the exit time. The elapsed time is r^2 times the unit-exit law.
  function stream(seed) {
    let a=seed>>>0;
    return () => {
      a=(a+0x6D2B79F5)>>>0;
      let v=Math.imul(a ^ (a>>>15),a | 1);
      v^=v+Math.imul(v ^ (v>>>7),v | 61);
      return (((v ^ (v>>>14))>>>0)+.5)/4294967296;
    };
  }

  function exitTime(u) {
    // Invert P(T > t) = 4/pi sum_j (-1)^j exp(-(2j+1)^2 q)/(2j+1)
    // with q = pi^2 t/4. The leading term bounds the survival from above.
    const c=4/Math.PI;
    let lo=0, hi=Math.log(c/u);
    for(let i=0;i<30;i++) {
      const q=(lo+hi)/2;
      let sum=Math.exp(-q);
      for(let k=3;k<99;k+=2) {
        const term=Math.exp(-q*k*k)/k;
        sum+=(k%4===3 ? -term : term);
        if(term<1e-16) break;
      }
      if (c*sum>u) lo=q;
      else hi=q;
    }
    return 2*(lo+hi)/(Math.PI*Math.PI);
  }

  function age(random) {
    // Since the width is at most one, S(a) <= exp(-a). Rejection from
    // Exp(1) samples the stationary age density S(a)/E[Z] directly.
    for(;;) {
      const a=-Math.log(random()), d=Math.expm1(2*a);
      const logS=-5*d/28-35*a/66-520/1617*Math.log1p(7*d/40);
      if(Math.log(random())<=a+logS) return a;
    }
  }

  function threshold(b,m) {
    const x=(m/b)**2;
    return b*(1-x*(14+66*x)/((1+x)*(5+35*x)));
  }

  function simulate(seed) {
    const random=stream(seed), start=random()<.5 ? -1 : 1, A=age(random);
    let t=0, left=0, right=0, m=Math.exp(-A), M=1, retries=0;
    const legs=[];
    for(let j=0;j<2;j++) {
      const side=j ? -start : start;
      const step=M/40, eps=.01*2**(-j)/M;
      let x=0, b=0;
      const sample=jump=>{
        const X=side*x;
        left=Math.min(left,X);
        right=Math.max(right,X);
        return {t,X,b,left,right,retries,jump};
      };
      // Adapt the symmetric interval so its exit can hit a wall exactly.
      // Position x is positive in the selected direction. The held record
      // changes only at ladder levels M, M + step, M + 2*step, ...
      function advance(lo,hi) {
        const r=Math.min(step,x-lo,hi-x);
        if(!(r>0)) throw new Error("Empty exit interval");
        const forward=random()<.5;
        t+=r*r*exitTime(random());
        x+=forward ? r : -r;
        const wall=forward ? hi : lo;
        if(Math.abs(x-wall)<1e-12*M) x=wall;
      }
      const enter={kind:0,j,side,m,M,eps,step,from:t,points:[sample(false)]};
      while(x<M) {
        advance(-eps,M);
        enter.points.push(sample(false));
        if (x===-eps) {
          retries++;
          x=0;
          enter.points.push(sample(true));
        }
      }
      enter.to=t;
      legs.push(enter);
      b=M;
      const explore={kind:1,j,side,m,M,eps,step,from:t,points:[sample(false)]};
      for(;;) {
        // After a small near-wall exit, the position can be off the
        // record grid. Land back on b before testing the next level.
        const lower=threshold(b,m), upper=x<b ? b : b+step;
        advance(lower,upper);
        if(x===upper) b=upper;
        explore.points.push(sample(false));
        if(x===lower) break;
      }
      explore.to=t;
      legs.push(explore);
      x=0;
      legs.push({kind:2,j,side,m,M,eps,step,from:t,to:t,points:[sample(true)]});
      m=M=b;
    }
    return {seed,start,A,legs,t,left,right,retries};
  }

  function snapshot(leg,fraction) {
    const t=leg.from+(leg.to-leg.from)*fraction;
    const points=leg.points;
    let lo=0, hi=points.length;
    while(hi-lo>1) {
      const mid=(lo+hi)>>1;
      if(points[mid].t<=t) lo=mid;
      else hi=mid;
    }
    const p=points[lo], next=points[lo+1];
    if(!next || next.t===p.t) return {...p,t};
    const X=p.X+(next.X-p.X)*(t-p.t)/(next.t-p.t);
    return {...p,X,t,left:Math.min(p.left,X),right:Math.max(p.right,X)};
  }

  root.innerHTML = `
  <style>
    #experiment .br { color:var(--ink); font-family:var(--sans); font-variant-numeric:tabular-nums; line-height:1.45; }
    #experiment .br :is(p,dl,dt,dd,h2,h3,figure) { margin:0; }
    #experiment .br :is(input,button,select,summary) { accent-color:var(--accent); cursor:pointer; }
    #experiment .br :is(input,button,select,summary,svg[tabindex]):focus-visible { outline:2px solid var(--accent); outline-offset:3px; }
    #experiment .br button { padding:0; border:0; background:none; color:var(--ink); font-size:14px; white-space:nowrap; }
    #experiment .br button:hover { color:var(--accent); }
    #experiment .br-controls { display:grid; grid-template-columns:auto auto minmax(70px,1fr) auto auto; gap:8px 18px; align-items:center; padding-top:12px; border-top:1px solid var(--rule); }
    #experiment .br-controls button { min-height:38px; }
    #experiment .br-controls #br-play { display:flex; align-items:center; justify-content:center; gap:8px; padding:9px 10px; background:var(--accent); border-radius:2px; width:106px; color:var(--paper); font-size:15px; font-weight:600; }
    #experiment .br-controls #br-play:hover { background:var(--ink); }
    #experiment .br-controls .br-link { color:var(--accent); text-decoration:underline; text-underline-offset:4px; }
    #experiment #br-speed { background:transparent; border:1px solid var(--rule); border-radius:2px; font-size:14px; min-height:35px; padding:4px; }
    #experiment #br-scrub { display:block; width:100%; min-width:0; height:33px; margin:0; }
    #experiment .br-steps { display:grid; grid-template-columns:repeat(6,minmax(0,1fr)); gap:4px; margin:10px 0 20px; }
    #experiment .br-steps button { min-height:39px; display:flex; align-items:center; gap:8px; border-block:1px solid var(--rule); padding:5px; color:var(--muted); font-size:13px; }
    #experiment .br-steps button span { font:12px var(--mono); letter-spacing:-.03em; }
    #experiment .br-steps button[aria-current="step"] { font-weight:600; color:var(--accent); background:var(--soft); box-shadow:inset 0 -2px var(--accent); }
    #experiment .br-steps button:hover { color:var(--ink); border-bottom-color:var(--accent); }
    #experiment .br-plates { display:grid; grid-template-columns:minmax(0, 1.97fr) minmax(240px,1fr); column-gap:clamp(18px,3vw,38px); align-items:start; }
    #experiment .br-plates aside { display:flex; flex-direction:column; gap:10px; border-left:1px solid var(--rule); padding-left:clamp(18px,2.6vw,32px); }
    #experiment .br-plates h2 { font:normal clamp(24px,2.5vw,30px)/1.12 var(--serif); letter-spacing:-.02em; }
    #experiment .br-key { color:var(--accent); font:600 11px var(--sans); letter-spacing:.10em; text-transform:uppercase; }
    #experiment .br-explain { font-size:15px; min-height:4.3em; }
    #experiment .br dl { font:14px var(--sans); }
    #experiment .br dl div { display:flex; gap:8px; justify-content:space-between; align-items:baseline; border-top:1px solid var(--rule); padding:8px 0; }
    #experiment .br dd { text-align:right; font:500 15px var(--mono); }
    #experiment .br .br-peak { color:var(--accent); }
    #experiment .br .br-guard { color:var(--second); }
    #experiment .br .br-init { margin-top:2px; font-size:13px; color:var(--muted); }
    #experiment .br-header { display:flex; justify-content:space-between; gap:12px; align-items:baseline; }
    #experiment .br-header h3 { font:normal 21px var(--serif); letter-spacing:-.025em; }
    #experiment .br-header output { font:500 15px var(--mono); color:var(--accent); }
    #experiment .br .br-history { margin-top:5px; border-top:1px solid var(--rule); padding-top:9px; }
    #experiment .br-plates svg { display:block; width:100%; font:12px var(--sans); overflow:visible; }
    #experiment #br-plot { cursor:crosshair; touch-action:pan-y; }
    #experiment .br figcaption { display:flex; flex-wrap:wrap; gap:5px 17px; align-items:center; font-size:13px; color:var(--muted); }
    #experiment .br figcaption span { display:inline-flex; align-items:center; gap:6px; }
    #experiment .br figcaption i { display:inline-block; height:0; width:20px; border-top:2px solid currentColor; }
    #experiment .br figcaption .br-dash { border-top-style:dashed; }
    #experiment .br .br-context { border-top:1px solid var(--rule); margin-top:20px; padding-top:13px; font-size:14px; }
    #experiment .br details { margin-top:10px; font-size:14px; }
    #experiment .br summary { color:var(--accent); font-weight:600; padding-block:6px; }
    #experiment .br details p { max-width:80ch; margin-top:7px; }
    #experiment .br details .br-eq { font:normal clamp(17px,2vw,20px)/1.5 var(--serif); }
    @media (max-width:900px) {
      #experiment .br-steps button { gap:5px; font-size:12px; white-space:normal; text-align:left; }
      #experiment .br-plates { grid-template-columns:minmax(0,1.7fr) minmax(230px,1fr); }
    }
    @media (max-width:740px) {
      #experiment .br-plates { grid-template-columns:1fr; row-gap:15px; }
      #experiment .br-plates aside { border-left:none; padding:14px 0 0; border-top:1px solid var(--rule); gap:7px; }
      #experiment .br-explain { min-height:0; }
      #experiment .br-controls { gap:4px 14px; }
      #experiment .br-steps { grid-template-columns:repeat(3,minmax(0,1fr)); margin:5px 0 16px; }
      #experiment .br-steps button { justify-content:center; white-space:nowrap; font-size:13px; }
      #experiment .br dl { display:grid; grid-template-columns:1fr 1fr; gap:0 18px; margin-top:6px; }
      #experiment .br dl div:last-child { grid-column:1/-1; }
    }
    @media (max-width:540px) {
      #experiment .br-controls { grid-template-columns: auto auto 1fr auto; gap:2px 10px; }
      #experiment .br-controls #br-play { width:83px; font-size:14px; gap:5px; padding-inline:6px; }
      #experiment #br-scrub { grid-area:2/1/3/-1; }
      #experiment #br-speed { justify-self:center; }
      #experiment .br-controls .br-link { font-size:13px; }
      #experiment .br-steps button { font-size:12px; padding:5px 1px; gap:4px; }
      #experiment .br-steps button span { font-size:11px; }
      #experiment .br-plates aside { font-size:14px; }
      #experiment .br-header h3 { font-size:19px; }
      #experiment .br-header output { font-size:14px; }
      #experiment .br figcaption { font-size:12px; gap:4px 12px; }
      #experiment .br dl { grid-template-columns:1fr; }
    }
    @media (max-width:370px) {
      #experiment .br-steps button { flex-direction:column; gap:1px; }
      #experiment .br-controls { column-gap:6px; }
    }
  </style>
  <div class="br">
    <div class="br-controls" aria-label="Replay controls">
      <button type="button" id="br-play"></button>
      <button type="button" class="br-link" id="br-rewind" aria-label="Rewind the same path to the start">Rewind</button>
      <input type="range" id="br-scrub" min="0" max="6000" step="1" value="1650" aria-label="Seek through six search phases">
      <select id="br-speed" aria-label="Playback speed">
        <option value="0.5">0.5×</option><option value="1" selected>1×</option>
        <option value="2">2×</option><option value="4">4×</option>
      </select>
      <button type="button" class="br-link" id="br-new">New path</button>
    </div>
    <div class="br-steps" id="br-steps" role="group" aria-label="Jump to a search phase"></div>
    <div class="br-plates">
      <figure>
        <div class="br-header"><h3>On the line</h3><output aria-live="off" id="br-position"></output></div>
        <svg id="br-rail" aria-hidden="true"></svg>
        <div class="br-header br-history"><h3>Position over time</h3><output aria-live="off" id="br-time"></output></div>
        <svg id="br-plot" tabindex="0" role="slider" aria-label="Seek by elapsed Brownian time" aria-valuemin="0"></svg>
        <figcaption>
          <span style="color:var(--ink)"><i></i>Path</span>
          <span class="br-peak"><i></i>Record</span>
          <span class="br-guard"><i class="br-dash"></i>Return line</span>
          <span>Faint trace shows the rest of the replay.</span>
        </figcaption>
      </figure>
      <aside>
        <div class="br-key" id="br-stage"></div>
        <h2 id="br-action" aria-live="polite"></h2>
        <p class="br-explain" id="br-explain"></p>
        <dl>
          <div><dt>Scale <i>m</i></dt><dd id="br-scale"></dd></div>
          <div><dt>Destination</dt><dd id="br-dest"></dd></div>
          <div class="br-peak"><dt>Record distance <i>b</i></dt><dd id="br-peak"></dd></div>
          <div class="br-guard"><dt id="br-wallname">Return at</dt><dd id="br-wall"></dd></div>
          <div><dt>Wrong-side returns so far</dt><dd id="br-retries"></dd></div>
        </dl>
        <p class="br-init" id="br-init"></p>
      </aside>
    </div>
    <p class="br-context"><b>Two stages, no target placed.</b> A real search stops at first contact. The replay gives each phase time to be seen. The clock and horizontal axis use Brownian time. Returning to zero is instantaneous.</p>
    <details>
      <summary>How the particle chooses a side and a return line</summary>
      <p>The unknown target can be anywhere at distance one or more. A fair coin picks the first side. Independently, draw a log age A with density proportional to the survival S in the paper on page 3. The first scale m = exp(−A) is virtual. The first destination is one unit away.</p>
      <p>While trying to reach distance M, a step to distance ε on the wrong side sends the particle home to try again. At stage n = 0, 1, … the cutoff is ε = 0.01 × 2<sup>−n</sup>/M. On reaching M, begin tracking the record b on that side. With r = (m/b)², the return distance is</p>
      <p class="br-eq">c(b) = b [1 − r (14 + 66r) / ((1 + r)(5 + 35r))].</p>
      <p>For m = 1 and b = 2 the particle turns back at about 1.113. This retreat ends the stage. Switch sides and set both m and M to the final record b.</p>
    </details>
    <details>
      <summary>What the replay approximates</summary>
      <p>The free motion has variance 2t. At each step we take a symmetric interval around the particle and shrink it to respect the nearest wall. A fair sign chooses the exit side. The elapsed time comes from numerical inversion of the Brownian first-exit law. Straight lines join sampled positions. The true path fluctuates in between.</p>
      <p>The record updates at levels spaced by M/40. An excursion smaller than that spacing can go unrecorded. The pale preview, time scaling and random seed help read the path. None is available to the decision rule. The worst-case coefficient of about 0.95629036 belongs to the continuously monitored rational policy. A pair of sample stages cannot measure it.</p>
    </details>
  </div>`;


  const plot=el("plot"), rail=el("rail"), seek=el("scrub");
  const STEP=1000;
  const phaseLength=[4550,6200,1550];
  let run, graph, cursor=1650, oldIndex=-1, playing=false, frame=0, lastTime=0, controls=[];

  function tickSpacing(length,count) {
    const rough=length/Math.max(1,count), small=10**Math.floor(Math.log10(rough));
    return [1,2,2.5,5,10].find(v=>v*small>=rough)*small;
  }

  function trace() {
    const width=Math.max(245,Math.round(plot.getBoundingClientRect().width || 545));
    const height=width<380?210:234;
    const l=31, r=width-12, top=11, bottom=height-32;
    const x=t=>l+(r-l)*t/run.t;
    const h=Math.max(.35,run.right)*1.08, low=Math.min(-.35,run.left)*1.08;
    const y=z=>top+(bottom-top)*(h-z)/(h-low);
    graph={width,height,x,y,l,r,top,bottom};
    let axes="";
    const dy=tickSpacing(h-low,6);
    for(let i=Math.ceil(low/dy);i<=Math.floor(h/dy);i++) {
      const Y=y(i*dy);
      axes+=`<path d="M${l} ${Y}H${r}" stroke="${i===0?muted:line}" stroke-width="${i===0?1.2:.75}"/>
        ${label(l-7,Y+4,ntext(i*dy),i===0?ink:muted,"end")}`;
    }
    const dt=tickSpacing(run.t,Math.floor((r-l)/58));
    for (let i=0;i*dt<=run.t+1e-9;i++) {
      const X=x(i*dt);
      if(X>r-16)break;
      axes+=`<path d="M${X} ${top}V${bottom}" stroke="${line}" stroke-width=".7"/>
        ${label(X,bottom+19,ntext(i*dt))}`;
    }
    axes+=label(r,bottom+19,"t",muted,"end",'font-style="italic"');
    let boundaries="", trajectory="", turns="";
    for (const leg of run.legs) {
      const points=leg.points;
      if (leg.kind===2) {
        const a=x(leg.from), Y=y(leg.side*threshold(points[0].b,leg.m)), Y0=y(0);
        turns+=`<path d="M${a} ${Y}V${Y0}" stroke="${second}" stroke-dasharray="2.5 2.5" fill="none" stroke-width="1.65"/>
          <circle cx="${a}" cy="${Y}" r="3.5" fill="${second}" stroke="${paper}"/>
          <circle cx="${a}" cy="${Y0}" r="3.5" fill="${paper}" stroke="${second}" stroke-width="1.4"/>`;
        continue;
      }
      let previous="", d="";
      for(const p of points) {
        const at=dec(x(p.t))+" "+dec(y(p.X));
        if(at!==previous || p.jump) d+=(previous===""||p.jump ? "M":"L")+at;
        previous=at;
      }
      trajectory+=`<path d="${d}" fill="none" stroke="${ink}" stroke-width="1.18" stroke-linejoin="round" stroke-linecap="round"/>`;
      if(leg.kind===0) {
        const Y=y(leg.side*leg.M);
        boundaries+=`<path d="M${x(leg.from)} ${Y}H${x(leg.to)}" stroke="${accent}" stroke-width="1.2" stroke-dasharray="2 4"/>`;
        continue;
      }
      const level=b=>dec(y(leg.side*b));
      const stop=b=>level(threshold(b,leg.m));
      let b=leg.M;
      let upper=`M${x(leg.from)} ${level(b)}`, lower=`M${x(leg.from)} ${stop(b)}`;
      for(const p of points) {
        if(p.b===b) continue;
        b=p.b;
        upper+=`H${dec(x(p.t))}V${level(b)}`;
        lower+=`H${dec(x(p.t))}V${stop(b)}`;
      }
      boundaries+=`<path d="${upper}H${x(leg.to)}" stroke="${accent}" fill="none" stroke-width="2"/>
        <path d="${lower}H${x(leg.to)}" stroke="${second}" fill="none" stroke-width="1.9" stroke-dasharray="5 2"/>`;
    }
    plot.setAttribute("viewBox",`0 0 ${width} ${height}`);
    plot.setAttribute("aria-valuemax",run.t);
    plot.innerHTML=`<defs>
        <clipPath id="br-past"><rect id="br-mask" x="0" y="0" width="0" height="${height}"/></clipPath>
        <g id="br-data">${trajectory}${boundaries}${turns}</g>
      </defs>${axes}
      <use href="#br-data" opacity=".18"/>
      <use href="#br-data" clip-path="url(#br-past)"/>
      <path id="br-cursor" stroke="${accent}" stroke-width="1" stroke-dasharray="3 3" opacity=".66"/>
      <circle id="br-point" r="5.4" fill="${accent}" stroke="${paper}" stroke-width="1.8"/>`;
    paint();
  }

  function numberLine(leg,p) {
    const W=graph.width, R=1.13*Math.max(run.right,-run.left);
    const x=v=>W/2+(W/2-10)*v/R, mid=W/2;
    const b=leg.kind===0?leg.M:p.b;
    const gate=leg.kind===0 ? -leg.side*leg.eps : leg.side*threshold(b,leg.m);
    const peak=x(leg.side*b), wall=x(gate), actual=x(p.X);
    const step=tickSpacing(2*R,Math.floor(W/45));
    let ticks="";
    for(let i=Math.ceil(-R/step);i<=Math.floor(R/step);i++) {
      const X=x(step*i);
      ticks+=`<path d="M${X} 44v5" stroke="${muted}"/>
        ${label(X,63,ntext(i*step),i===0?ink:muted)}`;
    }
    const recLabel=leg.kind===0 ? "Aim" : "Record";
    const gateLabel=leg.kind===0 ? "Retry" : "Return";
    const home=`<path d="M${mid-7} 27l7-6 7 6m-12-1v9h10v-9" fill="none" stroke="${ink}" stroke-width="1.4" stroke-linecap="round"/>`;
    const homeVisible=Math.abs(peak-mid)>34;
    let jump="";
    if(leg.kind===2 && Math.abs(wall-mid)>8) {
      const tip=mid+leg.side*9;
      jump=`<path d="M${wall} 37 Q${(wall+tip)/2} 4 ${tip} 36" stroke="${second}" fill="none" stroke-dasharray="4 3" stroke-width="1.8"/>
        <path d="M${tip} 36l${leg.side} -8m${-leg.side} 8l${leg.side*8} -2" fill="none" stroke-width="1.7" stroke="${second}"/>`;
    }
    rail.setAttribute("viewBox",`0 0 ${W} 92`);
    rail.innerHTML=`<path d="M10 42H${W-10}" stroke="${line}" stroke-width="1.7"/>
      <path d="M${x(p.left)} 42H${x(p.right)}" stroke="${accent}" opacity=".31" stroke-width="5" stroke-linecap="round"/>
      ${ticks}${homeVisible?home:""}
      <path d="M${peak} 19V46" stroke="${accent}" stroke-width="1.5"/>
      <path d="M${peak-4} 42l4-4 4 4-4 4Z" fill="${accent}"/>
      ${label(clamp(peak,25,W-25),14,recLabel,accent,"middle",'font-weight="600"')}
      <path d="M${wall} 34V50M${wall} 65v5" stroke="${second}" stroke-width="2" stroke-dasharray="4 2"/>
      ${label(clamp(wall,24,W-24),84,gateLabel,second,"middle",'font-weight="600"')}
      ${jump}
      <circle cx="${actual}" cy="42" r="10" fill="${accent}" opacity=".15"/>
      <circle cx="${actual}" cy="42" r="6" stroke="${paper}" stroke-width="1.7" fill="${ink}"/>`;
  }

  function paint() {
    const i=Math.min(5,Math.floor(cursor/STEP)), leg=run.legs[i];
    const p=snapshot(leg,cursor/STEP-i);
    const {side,m,M,eps,kind,j}=leg;
    const wall=kind===0 ? -side*eps : side*threshold(p.b,m);
    const X=graph.x(p.t), Y=graph.y(p.X);
    if(i!==oldIndex) {
      el("stage").textContent=`Stage ${j+1} of 2  ·  ${name(side)} side`;
      el("action").textContent=kind===0 ? "Reach the starting point" :
        kind===1 ? "Follow the record" : (i===5 ? "Back home again" : "Return and switch");
      el("explain").textContent=kind===0
        ? `Head ${name(side)} from zero. Reaching the orange mark on the wrong side means starting over in the same direction.`
        : kind===1
        ? `Extend the ${name(side)} record. The orange line follows each new high. When the particle retreats to that line, jump home.`
        : (i===5 ? "The replay ends at home. The next search would " : "The retreat triggered a return. Now ")+
          `go ${name(-side)} and aim for ${signed(-side*p.b,3)}, using the last record as its scale.`;
      el("scale").textContent=m.toFixed(3);
      el("dest").textContent=signed(side*M,3);
      el("wallname").textContent=kind===0?"Retry at":"Return at";
      controls.forEach((btn,n)=>btn.setAttribute("aria-current",n===i?"step":"false"));
      oldIndex=i;
    }
    el("position").textContent="X = "+signed(p.X,3);
    el("time").textContent="t = "+p.t.toFixed(3);
    el("peak").textContent=kind===0?"Pending":p.b.toFixed(3);
    el("wall").textContent=signed(wall,kind===0?5:3);
    el("retries").textContent=p.retries.toLocaleString("en-US");
    el("mask").setAttribute("width",kind===2?X+5:X);
    el("cursor").setAttribute("d",`M${X} ${graph.top}V${graph.bottom}`);
    el("point").setAttribute("cx",X);
    el("point").setAttribute("cy",Y);
    numberLine(leg,p);
    seek.value=Math.round(cursor);
    const desc=`Stage ${j+1}, ${name(side)}, ${el("action").textContent}. Time ${p.t.toFixed(3)}, position ${signed(p.X,3)}`;
    seek.setAttribute("aria-valuetext",desc);
    plot.setAttribute("aria-valuenow",p.t);
    plot.setAttribute("aria-valuetext",desc);
  }

  function playback(on) {
    if(frame) cancelAnimationFrame(frame);
    playing=on;
    const button=el("play");
    const mark=playing?'<path d="M3 2h3v12H3zm7 0h3v12h-3z"/>':'<path d="M3 1l11 7L3 15Z"/>';
    button.innerHTML=`<svg width="15" height="15" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">${mark}</svg>${playing?"Pause":cursor===6000?"Replay":"Play"}`;
    if(on) {
      lastTime=performance.now();
      frame=requestAnimationFrame(advanceClock);
    } else frame=0;
  }

  function advanceClock(now) {
    if(!playing)return;
    const kind=Math.min(5,Math.floor(cursor/STEP))%3;
    const elapsed=clamp(now-lastTime,0,120);
    cursor=Math.min(6000,cursor+STEP*elapsed*Number(el("speed").value)/phaseLength[kind]);
    lastTime=now;
    paint();
    if(cursor===6000) playback(false);
    else frame=requestAnimationFrame(advanceClock);
  }

  function jump(value) {
    cursor=clamp(value,0,6000);
    playback(false);
    paint();
  }

  function start(seed,initial) {
    run=simulate(seed);
    cursor=initial;
    oldIndex=-1;
    playback(false);
    const s=run.legs[0].side;
    const captions=[`Reach ${name(s)}`,"Explore","Switch",`Reach ${name(-s)}`,"Explore","Return"];
    el("steps").innerHTML=captions.map((text,i)=>`<button type="button" aria-label="Phase ${i+1}. ${text}">
        <span>0${i+1}</span> ${text}</button>`).join("");
    controls=Array.from(el("steps").querySelectorAll("button"));
    controls.forEach((btn,i)=>btn.onclick=()=>jump(i*STEP));
    el("init").textContent=`Path ${seed}. The first coin toss chose ${name(s)}. A log age of ${run.A.toFixed(3)} sets the first scale to ${run.legs[0].m.toFixed(3)}. ${initial>0?"Rewind to see the launch.":"The first destination is one unit from home."}`;
    trace();
  }

  function plotSeek(event) {
    const px=clamp(event.clientX-plot.getBoundingClientRect().left,graph.l,graph.r);
    const t=run.t*(px-graph.l)/(graph.r-graph.l);
    for(const i of [2,5]) {
      if(Math.abs(px-graph.x(run.legs[i].to))<3) {jump(i*STEP);return;}
    }
    for(const i of [0,1,3,4]) {
      const leg=run.legs[i];
      if(t<=leg.to){jump(STEP*(i+(t-leg.from)/(leg.to-leg.from)));return;}
    }
    jump(6000);
  }

  el("play").onclick=()=>{
    if(cursor===6000){cursor=0;paint();}
    playback(!playing);
  };
  el("rewind").onclick=()=>jump(0);
  el("new").onclick=()=>start(run.seed+1,0);
  seek.addEventListener("input",()=>jump(seek.valueAsNumber));
  seek.addEventListener("pointerdown",()=>playback(false));
  plot.addEventListener("pointerdown",plotSeek);
  plot.addEventListener("pointermove",e=>{if(e.buttons===1)plotSeek(e);});
  plot.addEventListener("keydown",event=>{
    const moves={ArrowLeft:cursor-25,ArrowDown:cursor-25,ArrowRight:cursor+25,ArrowUp:cursor+25,Home:0,End:6000};
    if(Object.hasOwn(moves,event.key)){event.preventDefault();jump(moves[event.key]);}
  });
  document.addEventListener("visibilitychange",()=>{if(document.hidden)playback(false);});
  // A fixed opening path makes the two turns easy to inspect. Subsequent
  // paths use successive seeds, including short or uneven explorations.
  const opening = new Map([["#start",0],["#switch",2000],["#left",3000]]);
  start(174,opening.get(window.location?.hash) ?? 1650);
  if(window.ResizeObserver) {
    new ResizeObserver(()=>{if(Math.round(plot.getBoundingClientRect().width)!==graph.width)trace();}).observe(plot);
  } else window.addEventListener("resize",trace);
})();
