export const TAU=Math.PI*2,clamp=(v,a=0,b=1)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t,rnd=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a),pick=a=>a[(Math.random()*a.length)|0];
export const angd=(a,b)=>{let d=(b-a)%TAU;if(d>Math.PI)d-=TAU;if(d<-Math.PI)d+=TAU;return d;};
export const turn=(a,b,m)=>{const d=angd(a,b);return Math.abs(d)<m?b:a+Math.sign(d)*m;};
export const dist=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z),dist3=(a,b)=>Math.hypot(a.x-b.x,(a.y||0)-(b.y||0),a.z-b.z),hd=(a,b)=>Math.atan2(b.x-a.x,b.z-a.z);
export const damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt)),dampA=(a,b,k,dt)=>a+angd(a,b)*(1-Math.exp(-k*dt)),sm=(a,b,v)=>{v=clamp((v-a)/(b-a));return v*v*(3-2*v);};
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
