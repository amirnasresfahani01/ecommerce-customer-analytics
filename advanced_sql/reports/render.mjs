// Regenerate static charts from recorded synthetic aggregate results.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
function render(d){
 const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
 const t=(x,y,s,size=18,fill="#18334a",weight=400,anchor="start")=>`<text x="${x}" y="${y}" font-family="Arial, Helvetica, sans-serif" font-size="${size}" fill="${fill}" font-weight="${weight}" text-anchor="${anchor}">${esc(s)}</text>`;
 const rect=(x,y,w,h,fill,rx=8,stroke="none")=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" stroke="${stroke}"/>`;
 const line=(x1,y1,x2,y2,stroke="#d9e3eb",width=1)=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${width}"/>`;
 const frame=(title,sub,h,body,foot)=>`<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="${h}" viewBox="0 0 1000 ${h}" role="img"><title>${esc(title)}</title><desc>${esc(sub+" "+foot)}</desc>${rect(0,0,1000,h,"#f4f7fa",0)}${rect(24,22,952,h-44,"#ffffff",12,"#dbe5ed")}${t(48,58,"ADVANCED SQL ANALYTICS  /  SYNTHETIC TEST DATA",13,"#087d80",700)}${t(48,97,title,29,"#18334a",700)}${t(48,125,sub,15,"#52697c")}${body}${line(48,h-57,952,h-57)}${t(48,h-35,foot,12,"#52697c")}</svg>\n`;
 const files={};
 let body="";
 const stages=[["Raw CSV","Original fields + source digest"],["Staging & validation","SQL decision per source record"],["Accepted sales","Line grain + four dimensions"],["Analytics views","BI metrics, RFM, cohort matrix"]];
 stages.forEach((s,i)=>{const x=48+i*230;body+=rect(x,160,210,90,i===2?"#e1f3f2":"#edf3f8",8,"#c9dce6")+t(x+105,195,s[0],16,"#18334a",700,"middle")+t(x+105,220,s[1],11,"#52697c",400,"middle");if(i<3){body+=line(x+210,205,x+230,205,"#087d80",2)+`<path d="M${x+222} 200 L${x+230} 205 L${x+222} 210" fill="none" stroke="#087d80" stroke-width="2"/>`;}});
 body+=rect(278,275,210,52,"#f9eae8",8)+t(383,306,"Rejected records + reason",13,"#843d36",700,"middle")+line(383,250,383,275,"#a85e57",2);
 body+=rect(48,353,900,60,"#e8f4f5")+t(68,377,"Independent validation",16,"#087d80",700)+t(68,398,"Python baseline • exact integer mills • row reconciliation • GitHub Actions",15,"#18334a");
 files["architecture.svg"]=frame("From raw transactions to analytical views","Implemented module boundaries; local PostgreSQL 16 and reproducible fixture checks.",490,body,"Scope: architecture of phases 1–5. Power BI connection is not yet deployed.");
 body="";
 const colors=["#087d80","#bb5d53","#d3a04b","#7c8fa2","#a4b2bf"];
 d.phase2.counts.forEach(([label,v],i)=>{let y=165+i*53;body+=t(48,y+21,label,17,"#18334a",600)+rect(260,y,560,27,"#eef2f6",5)+rect(260,y,v/d.phase2.input*560,27,colors[i],5)+t(845,y+21,`${v}  (${(v/d.phase2.input*100).toFixed(1)}%)`,16,"#18334a",600);});
 files["data-quality.svg"]=frame("Data quality | 30 source rows","One mutually exclusive outcome per source row; 10 accepted, 20 rejected.",500,body,`Source: successful phase 2 CI run ${d.phase2.run}. Deliberately error-rich fixture.`);
 body="";
 let cum=0;const xs=[180,380,580,780];const vals=d.phase3.revenue_mills.map(v=>v/1000);const accum=vals.map(v=>cum+=v);const y=v=>380-v*11;
 [0,5,10,15,20].forEach(v=>{body+=line(95,y(v),925,y(v))+t(82,y(v)+5,v,13,"#52697c",400,"end");});
 vals.forEach((v,i)=>{body+=rect(xs[i]-31,y(v),62,Math.max(1,v*11),"#71b5c2",3)+t(xs[i],y(v)-7,v,15,"#18334a",700,"middle")+t(xs[i],406,d.phase3.months[i],14,"#52697c",400,"middle");});
 body+=`<polyline points="${accum.map((v,i)=>`${xs[i]},${y(v)}`).join(" ")}" fill="none" stroke="#18334a" stroke-width="3"/>`;
 accum.forEach((v,i)=>{body+=`<circle cx="${xs[i]}" cy="${y(v)}" r="5" fill="#18334a"/>`+t(xs[i]+18,y(v)-12,v,14,"#18334a",700);});
 body+=rect(650,143,15,12,"#71b5c2",2)+t(671,154,"Monthly",12,"#52697c")+line(750,149,775,149,"#18334a",3)+t(781,154,"Cumulative",12,"#52697c");
 files["monthly-sales.svg"]=frame("Monthly and cumulative accepted sales","Source-currency units; February has zero accepted sales. Total: 19.000.",480,body,`Source: successful phase 3 CI run ${d.phase3.run}. Not real business performance.`);
 body="";
 d.phase4.segments.forEach(([label,v],i)=>{let y=165+i*53;body+=t(48,y+21,label,17,"#18334a",600)+rect(285,y,530,27,"#eef2f6",5)+rect(285,y,v/d.phase4.customers*530,27,["#087d80","#3483a0","#68a8b7","#bb5d53","#879caf"][i],5)+t(840,y+21,`${v}  (${v*10}%)`,16,"#18334a",600);});
 files["rfm-segments.svg"]=frame("RFM | Rule-based customer segments","Mixed fixture: 10 customers, all five labels represented; total sales 163.000.",500,body,`Source: successful phase 4 CI run ${d.phase4.run}. No churn probability or real customer claims.`);
 body="";
 for(let i=0;i<=d.phase5.horizon;i++){body+=t(187+i*58,164,`M${i}`,12,"#52697c",700,"middle");}
 d.phase5.cohorts.forEach((c,j)=>{const yy=180+j*51;body+=t(48,yy+18,c.month,15,"#18334a",700)+t(48,yy+35,`n = ${c.size}`,12,"#52697c");for(let i=0;i<=d.phase5.horizon;i++){const v=i<c.counts.length?c.counts[i]/c.size*100:null;const xx=160+i*58;const fill=v===null?"#e8edf2":v===0?"#f0f7f5":v<40?"#b6dcd5":v<70?"#60b2a5":"#087d80";body+=rect(xx,yy,54,43,fill,4,"#dbe5ed")+t(xx+27,yy+26,v===null?"—":`${Number(v.toFixed(1))}%`,11,v!==null&&v>=70?"#fff":"#18334a",600,"middle");}});
 body+=rect(48,395,17,17,"#087d80",3)+t(72,408,"100%",13,"#52697c")+rect(150,395,17,17,"#f0f7f5",3,"#dbe5ed")+t(174,408,"0%: no accepted activity",13,"#52697c")+rect(395,395,17,17,"#e8edf2",3)+t(419,408,"—: censored / not observed",13,"#52697c");
 files["cohort-retention.svg"]=frame("Cohort retention | M0–M12","Cross-year fixture: 7 customers, 4 cohorts. First and last calendar months may be partial.",480,body,`Source: successful phase 5 CI run ${d.phase5.run}. Activity retention is not survival.`);
 return files;
}
const data=JSON.parse(readFileSync(new URL('./fixture-results.json',import.meta.url),'utf8'));
mkdirSync(new URL('./figures/',import.meta.url),{recursive:true});
for(const [name,svg] of Object.entries(render(data))) writeFileSync(new URL('./figures/'+name,import.meta.url),svg);
