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

function renderValue(d){
 const p=d.phase6;if(!p)return {};
 const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
 const t=(x,y,s,size=18,fill="#18334a",weight=400,anchor="start")=>`<text x="${x}" y="${y}" font-family="Arial, Helvetica, sans-serif" font-size="${size}" fill="${fill}" font-weight="${weight}" text-anchor="${anchor}">${esc(s)}</text>`;
 const rect=(x,y,w,h,fill,rx=8,stroke="none")=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" stroke="${stroke}"/>`;
 const line=(x1,y1,x2,y2,stroke="#d9e3eb",width=1)=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${width}"/>`;
 const frame=(title,sub,h,body,foot)=>`<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="${h}" viewBox="0 0 1000 ${h}" role="img"><title>${esc(title)}</title><desc>${esc(sub+" "+foot)}</desc>${rect(0,0,1000,h,"#f4f7fa",0)}${rect(24,22,952,h-44,"#ffffff",12,"#dbe5ed")}${t(48,58,"ADVANCED SQL ANALYTICS  /  SYNTHETIC TEST DATA",13,"#087d80",700)}${t(48,97,title,29,"#18334a",700)}${t(48,125,sub,15,"#52697c")}${body}${line(48,h-57,952,h-57)}${t(48,h-35,foot,12,"#52697c")}</svg>\n`;
 const money=m=>(Number(m)/1000).toFixed(3);
 let body="";
 const metrics=[["Accepted sales",money(p.accepted_sales_mills),"Source-currency units"],["Purchase keys",p.purchase_keys,"Customer + invoice"],["AOV proxy",money(p.aov_proxy_mills),"Sales / purchase keys"],["Repeat customers",`${p.repeat_customer_pct}%`,`${p.repeat_customers} of ${p.customers} customers`]];
 metrics.forEach(([label,v,sub],i)=>{let x=48+i*228;body+=rect(x,156,214,105,"#edf3f8")+t(x+14,180,label,14,"#52697c",700)+t(x+14,216,v,28,"#18334a",700)+t(x+14,240,sub,12,"#52697c");});
 body+=t(48,300,"Conditional 12-month gross-sales scenarios",19,"#18334a",700);
 const max=Math.max(...p.scenarios.map(s=>s[2]));
 p.scenarios.forEach(([label,factor,v],i)=>{const y=325+i*45;body+=t(48,y+19,`${label} (${factor}×)`,15,"#18334a",600)+rect(200,y,580,25,"#edf3f8",4)+rect(200,y,v/max*580,25,["#88b8c5","#087d80","#1d526c"][i],4)+t(800,y+19,money(v),16,"#18334a",700);});
 body+=t(48,472,"Assumptions: constant historical monthly run rate × 12 × multiplier; no margin, discount or churn model.",13,"#52697c");
 const dashboard=frame("Revenue KPIs & customer value","Four synthetic customers; historical sales and forward scenarios are separate.",550,body,`Source: successful phase 6 CI run ${p.run}. Scenario values are not validated predictions.`);
 body="";
 const x=v=>110+v*5.9,y=v=>397-v*2.35;
 [0,25,50,75,100].forEach(v=>{body+=line(x(0),y(v),x(100),y(v))+t(96,y(v)+5,`${v}%`,12,"#52697c",400,"end")+t(x(v),418,`${v}%`,12,"#52697c",400,"middle");});
 body+=`<line x1="${x(0)}" y1="${y(0)}" x2="${x(100)}" y2="${y(100)}" stroke="#92a5b6" stroke-width="2" stroke-dasharray="6 5"/><polyline points="${p.pareto.map(a=>`${x(a.customers)},${y(a.sales)}`).join(" ")}" fill="none" stroke="#087d80" stroke-width="3"/>`;
 p.pareto.forEach(a=>body+=`<circle cx="${x(a.customers)}" cy="${y(a.sales)}" r="5" fill="#087d80"/>`);
 body+=t(405,443,"Cumulative customer share (descending value)",13,"#52697c",400,"middle")+t(110,149,"Cumulative accepted-sales share",13,"#52697c");
 body+=rect(735,185,210,165,"#e8f4f5")+t(750,210,"Top 20% incl. ties",15,"#087d80",700)+t(750,247,`${p.top20_with_ties.customer_pct}%`,25,"#18334a",700)+t(750,267,"of customers",13,"#52697c")+t(750,304,`${p.top20_with_ties.sales_pct.toFixed(2)}%`,25,"#18334a",700)+t(750,324,"of accepted sales",13,"#52697c");
 const pareto=frame("Customer value concentration","Equal monetary values remain in the same tier; no arbitrary tie split.",510,body,`Source: successful phase 6 CI run ${p.run}. Synthetic fixture, not a population estimate.`);
 return {"finance-kpi.svg":dashboard,"customer-pareto.svg":pareto};
}
for(const [name,svg] of Object.entries(renderValue(data))) writeFileSync(new URL('./figures/'+name,import.meta.url),svg);

function renderBenchmark(d){
 const p=d.phase7;if(!p)return {};
 const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
 const t=(x,y,s,size=18,fill="#18334a",weight=400,anchor="start")=>`<text x="${x}" y="${y}" font-family="Arial, Helvetica, sans-serif" font-size="${size}" fill="${fill}" font-weight="${weight}" text-anchor="${anchor}">${esc(s)}</text>`;
 const rect=(x,y,w,h,fill,rx=8,stroke="none")=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" stroke="${stroke}"/>`;
 const ln=(x1,y1,x2,y2,stroke="#d9e3eb",width=1)=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${width}"/>`;
 const frame=(title,sub,h,body,foot)=>`<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="${h}" viewBox="0 0 1000 ${h}" role="img"><title>${esc(title)}</title><desc>${esc(sub+" "+foot)}</desc>${rect(0,0,1000,h,"#f4f7fa",0)}${rect(24,22,952,h-44,"#ffffff",12,"#dbe5ed")}${t(48,58,"POSTGRESQL PERFORMANCE  /  SYNTHETIC BENCHMARK",13,"#087d80",700)}${t(48,97,title,29,"#18334a",700)}${t(48,125,sub,15,"#52697c")}${body}${ln(48,h-57,952,h-57)}${t(48,h-35,foot,12,"#52697c")}</svg>\n`;
 let body=rect(48,151,15,12,"#879caf",2)+t(70,162,"Baseline",13,"#52697c")+rect(155,151,15,12,"#087d80",2)+t(177,162,"Indexed",13,"#52697c")+t(865,162,"Before / after",13,"#52697c",700,"middle");
 const max=Math.max(...p.queries.flatMap(q=>[q.before_ms,q.after_ms]));
 p.queries.forEach((q,i)=>{const y=188+i*91;body+=t(48,y+15,q.label,16,"#18334a",700)+rect(270,y,470*q.before_ms/max,17,"#879caf",3)+t(748,y+14,q.before_ms.toFixed(3)+" ms",13)+rect(270,y+24,470*q.after_ms/max,17,"#087d80",3)+t(748,y+38,q.after_ms.toFixed(3)+" ms",13)+t(888,y+28,(q.before_ms/q.after_ms).toFixed(q.before_ms/q.after_ms<1?3:1)+"x",18,"#18334a",700,"middle");});
 body+=t(48,466,"Full aggregation showed no measured benefit; the small slowdown is within run-to-run variation.",14,"#52697c");
 const timing=frame("Query execution | Before vs after","240,000 rows · 7 measured runs per condition · median server execution time",540,body,`Source: successful CI run ${p.run}. Warm cache; one hosted runner; not a production SLA.`);
 body=rect(48,151,15,12,"#879caf",2)+t(70,162,"Baseline",13,"#52697c")+rect(155,151,15,12,"#087d80",2)+t(177,162,"Indexed",13,"#52697c");
 const maxb=Math.max(...p.queries.flatMap(q=>[q.before_blocks,q.after_blocks]));
 p.queries.forEach((q,i)=>{const y=188+i*73;body+=t(48,y+15,q.label,16,"#18334a",700)+rect(270,y,530*q.before_blocks/maxb,17,"#879caf",3)+t(820,y+14,q.before_blocks.toLocaleString("en-US"),14)+rect(270,y+24,530*q.after_blocks/maxb,17,"#087d80",3)+t(820,y+38,q.after_blocks.toLocaleString("en-US"),14);});
 body+=rect(48,414,900,60,"#e8f4f5")+t(65,438,"Index storage: "+(p.index_bytes_before/1048576).toFixed(2)+" → "+(p.index_bytes_after/1048576).toFixed(2)+" MiB",17,"#18334a",700)+t(65,460,"Index setup incl. ANALYZE and client: "+p.index_setup_ms.toFixed(3)+" ms",14,"#52697c");
 const buffers=frame("Buffer access and index trade-off","Median shared hits + reads; measured shared reads were zero in both conditions.",550,body,`Source: successful CI run ${p.run}. Buffer accesses are not physical disk reads.`);
 return {"performance-timing.svg":timing,"performance-buffers.svg":buffers};
}
for(const [name,svg] of Object.entries(renderBenchmark(data))) writeFileSync(new URL('./figures/'+name,import.meta.url),svg);

function renderUci(d){
 const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
 const t=(x,y,s,size=18,fill="#18334a",weight=400,anchor="start")=>`<text x="${x}" y="${y}" font-family="Arial, Helvetica, sans-serif" font-size="${size}" fill="${fill}" font-weight="${weight}" text-anchor="${anchor}">${esc(s)}</text>`;
 const rect=(x,y,w,h,fill,rx=8,stroke="none")=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" stroke="${stroke}"/>`;
 const ln=(x1,y1,x2,y2,stroke="#d9e3eb",width=1)=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${width}"/>`;
 const frame=(title,sub,h,body,foot)=>`<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="${h}" viewBox="0 0 1000 ${h}" role="img"><title>${esc(title)}</title><desc>${esc(sub+" "+foot)}</desc>${rect(0,0,1000,h,"#f4f7fa",0)}${rect(24,22,952,h-44,"#ffffff",12,"#dbe5ed")}${t(48,58,"VERIFIED FULL DATA  /  UCI ONLINE RETAIL",13,"#087d80",700)}${t(48,97,title,29,"#18334a",700)}${t(48,125,sub,15,"#52697c")}${body}${ln(48,h-57,952,h-57)}${t(48,h-35,foot,12,"#52697c")}</svg>\n`;
 const fmt=n=>n.toLocaleString("en-US");
 const source="Chen (2015), UCI Online Retail · DOI 10.24432/C5BW33 · CC BY 4.0 · SQL/Python CI 50561411730.";
 let body="";
 const metrics=[["Source rows",fmt(d.rows.input_rows)],["Accepted lines",fmt(d.rows.accepted)],["Customers",fmt(d.customers)],["Accepted sales","£"+(d.accepted_sales_mills/1000/1e6).toFixed(3)+"M"]];
 metrics.forEach(([label,v],i)=>{let x=48+i*228;body+=rect(x,151,214,77,"#edf3f8")+t(x+13,176,label,13,"#52697c",700)+t(x+13,209,v,25,"#18334a",700);});
 body+=t(48,260,"Monthly accepted sales (£ thousands)",17,"#18334a",700);
 const max=1200,y=v=>465-v/max*180;
 [0,300,600,900,1200].forEach(v=>{body+=ln(98,y(v),945,y(v))+t(89,y(v)+4,fmt(v),11,"#52697c",400,"end");});
 d.monthly_sales.forEach((v,i)=>{const a=v.sales_mills/1e6,x=114+i*64;body+=rect(x,y(a),45,465-y(a),i===0||i===d.monthly_sales.length-1?"#86b7c1":"#087d80",3)+t(x+22.5,y(a)-7,Math.round(a),10,"#18334a",600,"middle")+t(x+22.5,483,v.month.slice(0,7).slice(2),10,"#52697c",400,"middle");});
 body+=t(48,517,"First and last months flagged as potentially partial; December 2011 ends on 9 December.",13,"#52697c");
 const monthly=frame("Retail sales | Full-source verification","541,909 official source records; all defined SQL/Python comparisons passed.",590,body,source);
 body="";
 const segs=["Champion","Loyal Customer","Potential Loyalist","At Risk","Regular Customer"];
 segs.forEach((label,i)=>{const n=d.segments[label]||0,yy=163+i*52;body+=t(48,yy+22,label,16,"#18334a",600)+rect(270,yy,540,27,"#edf3f8",4)+rect(270,yy,540*n/d.customers,27,["#087d80","#3483a0","#68a8b7","#bb5d53","#879caf"][i],4)+t(830,yy+21,`${fmt(n)} (${(100*n/d.customers).toFixed(1)}%)`,15,"#18334a",700);});
 body+=t(48,445,"Snapshot: "+d.snapshot_date+" · Relative midrank scoring · All customer labels matched Python.",14,"#52697c");
 const rfm=frame("RFM | Full-source customer segmentation","4,338 observed customers; descriptive rules, not a churn prediction.",520,body,source);
 body="";
 const entries=[["Accepted",d.rows.accepted],["Missing customer",d.rows.missing_customer],["Non-sale",d.rows.non_sale],["Duplicate",d.rows.duplicate],["Invalid",d.rows.invalid]];
 entries.forEach(([label,n],i)=>{const yy=165+i*53;body+=t(48,yy+22,label,16,"#18334a",600)+rect(270,yy,530,27,"#edf3f8",4)+rect(270,yy,530*n/d.rows.input_rows,27,["#087d80","#d3a04b","#bb5d53","#879caf","#a4b2bf"][i],4)+t(820,yy+21,`${fmt(n)} (${(100*n/d.rows.input_rows).toFixed(2)}%)`,14,"#18334a",700);});
 const quality=frame("Data quality | Full-source reconciliation","One outcome per source row; missing identifiers create selection bias.",500,body,source);
 return {"uci-monthly-sales.svg":monthly,"uci-rfm-segments.svg":rfm,"uci-data-quality.svg":quality};
}
const official=JSON.parse(readFileSync(new URL('../phase8/evidence/uci-results.json',import.meta.url),'utf8'));
for(const [name,svg] of Object.entries(renderUci(official))) writeFileSync(new URL('./figures/'+name,import.meta.url),svg);

function renderProducts(d){
 const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
 const t=(x,y,s,size=16,fill="#18334a",weight=400)=>`<text x="${x}" y="${y}" font-family="Arial, Helvetica, sans-serif" font-size="${size}" fill="${fill}" font-weight="${weight}">${esc(s)}</text>`;
 const rect=(x,y,w,h,fill,rx=4)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}"/>`;
 const a=d.top_products_min_10_buyers,max=Math.max(...a.map(v=>v.sales_mills));
 let body=rect(0,0,1000,690,"#f4f7fa",0)+rect(24,22,952,646,"#fff",12)+t(48,58,"VERIFIED FULL DATA  /  UCI ONLINE RETAIL",13,"#087d80",700)+t(48,97,"Top stock codes by accepted sales",29,"#18334a",700)+t(48,125,"Only codes with ≥10 observed buyers; includes non-merchandise codes such as postage.",14,"#52697c");
 a.forEach((v,i)=>{const y=152+i*42;body+=t(48,y+21,v.stock_code,15,"#18334a",700)+rect(165,y,560,26,"#edf3f8")+rect(165,y,560*v.sales_mills/max,26,"#087d80")+t(742,y+19,"£"+(v.sales_mills/1000).toLocaleString("en-GB",{maximumFractionDigits:2}),15,"#18334a",600);});
 body+=t(48,600,"Source: Chen (2015), UCI Online Retail · CC BY 4.0 · DOI 10.24432/C5BW33",13,"#52697c")+t(48,624,"SQL/Python parity: CI 50562206854 · 3,665 stock codes compared · no customer identifiers.",13,"#52697c");
 return `<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="690" viewBox="0 0 1000 690" role="img"><title>Top stock codes by accepted sales</title><desc>Ten stock codes ranked by accepted sales among codes with at least ten buyers; official-source aggregate results.</desc>${body}</svg>\n`;
}
const dimensions=JSON.parse(readFileSync(new URL('../phase8/evidence/dimension-results.json',import.meta.url),'utf8'));
writeFileSync(new URL('./figures/uci-top-stock-codes.svg',import.meta.url),renderProducts(dimensions));
