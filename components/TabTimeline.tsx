"use client";
import {useState} from "react";
import {Group} from "@visx/group";
import {LinePath} from "@visx/shape";
import {scaleLinear} from "@visx/scale";
import {AxisBottom,AxisLeft} from "@visx/axis";
import {ParentSize} from "@visx/responsive";
import {nt,C,fmt,type Edition} from "@/lib/data";

const MONTH_NAMES=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const published=(ym:string)=>{const [y,m]=ym.split("-").map(Number);return `${MONTH_NAMES[m-1]} ${y}`;};
const signed=(n:number,digits=0)=>`${n>0?"+":n<0?"−":""}${Math.abs(n).toLocaleString("en-AU",{maximumFractionDigits:digits})}`;
const axisProps={stroke:C.line,tickStroke:C.line,
  tickLabelProps:()=>({fill:C.slate,fontSize:11,fontFamily:"var(--sans)"})};

/* ---------- coverage: what each edition could see on the NT report archive ---------- */
function Coverage({ed,other}:{ed:Edition;other:Edition}){
  const {archiveYears,registerGap}=nt.timeline;
  const first=archiveYears[0],y1=archiveYears[archiveYears.length-1];
  const lanes:{name:string;cells:number[];ghost:number[];gap?:number}[]=[
    {name:"Traffic trend",cells:range(ed.coverage.traffic),ghost:range(other.coverage.traffic)},
    {name:"Restriction register",cells:ed.coverage.register,ghost:other.coverage.register,
      gap:ed.coverage.traffic[1]>=2024?2024:undefined},
    {name:"Monthly & bike profile",cells:[...new Set([ed.coverage.monthly,ed.coverage.bike].filter((v):v is number=>v!=null))],
      ghost:[other.coverage.monthly].filter((v):v is number=>v!=null)},
  ];
  const H=44+lanes.length*40+30;
  return <div className="covScroll"><ParentSize parentSizeStyles={{height:H}}>{({width})=>{
    if(width<10)return null;
    // Narrow screens start at 2013 so the covered years stay legible.
    const narrow=width<600;
    const y0=narrow?2013:first;
    const m={top:34,right:12,bottom:26,left:narrow?104:150};
    const iw=width-m.left-m.right;
    const step=iw/(y1-y0+1);
    const x=(yr:number)=>(yr-y0)*step;
    const laneY=(i:number)=>44+i*40;
    return <svg width={width} height={H} role="img"
      aria-label={`${ed.label} covers traffic ${ed.coverage.traffic.join("–")} and restriction registers for ${ed.coverage.register.join(", ")}`}>
      <Group left={m.left} top={0}>
        {/* archive row: one tick per published NT annual report */}
        <text x={-12} y={18} textAnchor="end" fontSize={11.5} fill={C.ink} fontFamily="var(--sans)">{narrow?`Reports ${first}→`:"NT report published"}</text>
        {archiveYears.filter(yr=>yr>=y0).map(yr=><circle key={yr} cx={x(yr)+step/2} cy={14} r={Math.min(4,step/3)}
          fill={yr===ed.report?C.ink:yr>=2014?C.slate:C.line}/>)}
        {/* edition source line */}
        <line className="tlMove" x1={x(ed.report)+step/2} x2={x(ed.report)+step/2} y1={24} y2={H-m.bottom}
          stroke={C.ink} strokeDasharray="3 3"/>
        <text className="tlMove" x={x(ed.report)+step/2+(y1-ed.report<2?step/2:0)} y={H-8} textAnchor={y1-ed.report<2?"end":"middle"} fontSize={10.5} fontWeight={700}
          fill={C.ink} fontFamily="var(--sans)">{ed.report} report</text>
        {lanes.map((lane,i)=><g key={lane.name}>
          <text x={-12} y={laneY(i)+14} textAnchor="end" fontSize={11.5} fill={C.ink} fontFamily="var(--sans)">{narrow?lane.name.replace("Monthly & bike profile","Monthly & bike").replace("Restriction register","Restrictions"):lane.name}</text>
          {lane.ghost.filter(yr=>!lane.cells.includes(yr)).map(yr=><rect key={`g${yr}`} x={x(yr)+1} y={laneY(i)+3}
            width={step-2} height={20} rx={2} fill="none" stroke={C.muted} strokeDasharray="2 2"/>)}
          {lane.cells.map(yr=><rect key={yr} className="tlCell" x={x(yr)+1} y={laneY(i)+3} width={step-2} height={20} rx={2}
            fill={i===2?C.dry:C.wet}><title>{`${lane.name}: ${yr}`}</title></rect>)}
          {lane.gap&&<g><rect x={x(lane.gap)+1} y={laneY(i)+3} width={step-2} height={20} rx={2}
              fill="url(#gapHatch)" stroke={C.alert} strokeWidth={1}/>
            <title>{registerGap[String(lane.gap)]}</title></g>}
        </g>)}
        <defs><pattern id="gapHatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="5" stroke={C.alert} strokeWidth="1.4"/></pattern></defs>
        {(narrow?[2014,2020]:[y0,2010,2014,2020,y1]).map(yr=><text key={yr} x={x(yr)+step/2} y={H-m.bottom+4} textAnchor="middle"
          fontSize={10.5} fill={C.muted} fontFamily="var(--sans)">{yr===ed.report?"":yr}</text>)}
      </Group>
    </svg>;}}</ParentSize></div>;
}
function range([a,b]:[number,number]){return Array.from({length:b-a+1},(_,i)=>a+i);}

/* ---------- vintages: the same years, as each report printed them ---------- */
function Vintages({focus}:{focus:string}){
  const {vintages,revisions}=nt.timeline;
  const [hover,setHover]=useState<number|null>(null);
  const older=vintages["2023"], newer=vintages["2025"];
  const years=newer.map(p=>p.year);
  const all=[...older,...newer].map(p=>p.aadt);
  const revisedYears=new Set(revisions.map(r=>r.year));
  const H=260;
  const val=(s:typeof older,yr:number)=>s.find(p=>p.year===yr)?.aadt;
  const tip=hover??years[years.length-1];
  const o=val(older,tip), n=val(newer,tip)!;
  const readout=<div className="vRead" aria-live="polite">
      <b>{tip}</b>
      <span><span className="sw" style={{background:C.dry}}/>2023 report: {o!=null?fmt(o):"not yet published"}</span>
      <span><span className="sw" style={{background:C.wet}}/>2025 report: {fmt(n)}</span>
      {o!=null&&o!==n?<span className="rev">revised {signed(n-o)}/day</span>:o!=null&&<span className="same">unchanged</span>}
      {hover==null&&<span className="hint">hover a year</span>}
    </div>;
  return <div style={{position:"relative"}}>{readout}<ParentSize parentSizeStyles={{height:H}}>{({width})=>{
    if(width<10)return null;
    const m={top:14,right:28,bottom:28,left:52};
    const iw=width-m.left-m.right, ih=H-m.top-m.bottom;
    const x=scaleLinear({domain:[years[0],years[years.length-1]],range:[0,iw]});
    const y=scaleLinear({domain:[Math.min(...all)*0.985,Math.max(...all)*1.01],range:[ih,0],nice:true});
    const step=iw/(years.length-1);
    const dimOld=focus==="2025", dimNew=focus==="2023";
    return <svg width={width} height={H} style={{overflow:"visible"}} onMouseLeave={()=>setHover(null)}>
      <Group left={m.left} top={m.top}>
        {y.ticks(4).map(t=><line key={t} x1={0} x2={iw} y1={y(t)} y2={y(t)} stroke={C.line}/>)}
        {[...revisedYears].map(yr=><rect key={yr} x={x(yr)-step/2} width={step} y={0} height={ih} fill="#FBF3EA"/>)}
        <LinePath data={newer} x={p=>x(p.year)} y={p=>y(p.aadt)} stroke={C.wet} strokeWidth={2.5}
          strokeOpacity={dimNew?0.35:1}/>
        <LinePath data={older} x={p=>x(p.year)} y={p=>y(p.aadt)} stroke={C.dry} strokeWidth={2.5}
          strokeDasharray="6 4" strokeOpacity={dimOld?0.4:1}/>
        {older.map(p=><circle key={`o${p.year}`} cx={x(p.year)} cy={y(p.aadt)} r={3.2} fill="#fff" stroke={C.dry} strokeWidth={2}/>)}
        {newer.map(p=><circle key={`n${p.year}`} cx={x(p.year)} cy={y(p.aadt)} r={3.2} fill={C.wet}/>)}
        {hover!=null&&<line x1={x(hover)} x2={x(hover)} y1={0} y2={ih} stroke={C.ink} strokeOpacity={0.25}/>}
        {years.map(yr=><rect key={yr} x={x(yr)-step/2} width={step} y={0} height={ih} fill="transparent"
          onMouseEnter={()=>setHover(yr)}/>)}
        <AxisBottom top={ih} scale={x} tickFormat={v=>String(v)} numTicks={Math.min(years.length,width<520?6:12)} {...axisProps}/>
        <AxisLeft scale={y} numTicks={4} tickFormat={v=>fmt(Number(v))} {...axisProps}/>
      </Group>
    </svg>;}}</ParentSize>
  </div>;
}

export default function TabTimeline(){
  const {editions,revisions,likeForLike}=nt.timeline;
  const current=editions.find(e=>e.status==="current")!;
  const [sel,setSel]=useState(current.id);
  const ed=editions.find(e=>e.id===sel)!;
  const other=editions.find(e=>e.id!==sel)!;
  const [a,b]=[editions[0],editions[editions.length-1]];
  const busiestPct=((b.headline.busiest.aadt/a.headline.busiest.aadt)-1)*100;
  const biggest=[...revisions].sort((p,q)=>Math.abs(q.change)-Math.abs(p.change));
  const shifts=nt.timeline.vintages["2023"].map(p=>({year:p.year,
    d:(nt.timeline.vintages["2025"].find(q=>q.year===p.year)?.aadt??p.aadt)-p.aadt}));
  const maxShift=shifts.reduce((m,s)=>Math.abs(s.d)>Math.abs(m.d)?s:m,shifts[0]);

  const rows:{label:string;a:string;b:string;read:string}[]=[
    {label:"Busiest primary counter",
      a:`${fmt(a.headline.busiest.aadt)} · ${a.headline.busiest.road}`,
      b:`${fmt(b.headline.busiest.aadt)} · ${b.headline.busiest.road}`,
      read:`Comparable. Same counter, ${signed(busiestPct,1)}% from ${a.headline.busiest.year} to ${b.headline.busiest.year}; the 2025 report keeps the 2023 value at ${fmt(likeForLike.busiestSite2023In2025Report??0)}.`},
    {label:"Wet-season share of register rows",
      a:`${a.headline.wetPct}%`,b:`${b.headline.wetPct}%`,
      read:`Not comparable as printed: the definition changed. Measured today’s way, ${a.report} was ${likeForLike.wetPct2023NewMethod}%, so the like-for-like move is ${signed((b.headline.wetPct)-(likeForLike.wetPct2023NewMethod??0))} points.`},
    {label:"Register rows in the report year",
      a:fmt(a.headline.registerRows),b:fmt(b.headline.registerRows),
      read:`Rows per report, not unique incidents. The ${a.report} count is unchanged in this edition (${fmt(likeForLike.registerRows2023)}).`},
    {label:"Primary stations counted",
      a:fmt(a.headline.stations),b:fmt(b.headline.stations),
      read:"As each edition reported them. Edition 2 counts vehicle primary-count stations only; Edition 1 did not record its rule, so read this as a change in scope, not a trend."},
    {label:"Darwin share of traffic",
      a:a.headline.darwinShare!=null?`${a.headline.darwinShare}%`:"—",b:"Retired",
      read:"Withdrawn. It added counter readings together, which counts a vehicle once for every counter it passes; Edition 2 compares mean AADT per counter instead."},
  ];

  return <section className="tab">
    <div className="eyebrow">Data timeline</div>
    <h2 className="sec">Every edition of RoadState, kept side by side</h2>
    <div className="cap" style={{maxWidth:720}}>When the NT publishes a new Annual Traffic Report, RoadState adds an edition instead of
      overwriting the last one. Earlier figures stay readable and downloadable, and anything the NT changed between reports is recorded.</div>

    <div className="edPick" role="tablist" aria-label="Choose an edition">
      {editions.map(e=><button key={e.id} role="tab" aria-selected={e.id===sel}
        className={e.id===sel?"on":""} onClick={()=>setSel(e.id)}>
        <span className="edL">{e.label}{e.status==="current"&&<span className="tag">Current</span>}
          {e.status==="archived"&&<span className="tag arch">Archived</span>}</span>
        <span className="edT">{e.report} Annual Traffic Report</span>
        <span className="edS">Published on RoadState {published(e.published)}</span>
      </button>)}
    </div>

    <div className="card" style={{marginTop:18}}>
      <h2 className="sec">What {ed.label} could see</h2>
      <div className="cap">Years each dataset covers, against the NT report archive · dashed outlines show {other.label}</div>
      <Coverage ed={ed} other={other}/>
      <div className="read"><b>How to read this:</b> {ed.label} draws on the {ed.report} report. Its traffic trend runs
        {" "}{ed.coverage.traffic[0]}–{ed.coverage.traffic[1]}
        {ed.coverage.register.length>1?<> and it holds restriction registers for {ed.coverage.register.length} report years. The hatched 2024 cell is a known gap: the 2024 report labels its restriction table as 2023.</>
          :<> and it holds the restriction register for {ed.coverage.register[0]} only.</>}
        {" "}Monthly traffic and bike counts remain {ed.coverage.monthly} observations in both editions.</div>
      <ul className="method">{ed.method.map(t=><li key={t}>{t}</li>)}</ul>
    </div>

    <div className="card" style={{marginTop:24}}>
      <h2 className="sec">Headline figures, then and now</h2>
      <div className="cap">Each edition’s own headline numbers, with a note on whether the change is real or a change in method</div>
      <div className="tableScroll" style={{maxHeight:"none"}}>
        <table className="thenNow">
          <thead><tr><th>Figure</th>
            <th className={sel===a.id?"hl":""}>{a.label} · {a.report}</th>
            <th className={sel===b.id?"hl":""}>{b.label} · {b.report}</th><th>Read it as</th></tr></thead>
          <tbody>{rows.map(r=><tr key={r.label}><td><b>{r.label}</b></td>
            <td className={`num ${sel===a.id?"hl":""}`}>{r.a}</td><td className={`num ${sel===b.id?"hl":""}`}>{r.b}</td>
            <td className="why">{r.read}</td></tr>)}</tbody>
        </table>
      </div>
    </div>

    <div className="grid2" style={{marginTop:24}}>
      <div className="card">
        <div className="eyebrow">Revisions</div>
        <h2 className="sec">The same years, as each report printed them</h2>
        <div className="cap">Mean AADT per counter across the fixed {nt.meta.panelStations}-station panel · shaded years were revised</div>
        <Vintages focus={sel}/>
        <div style={{display:"flex",gap:16,marginTop:8,fontSize:".8rem",flexWrap:"wrap"}}>
          <span className="legend"><span style={{borderTop:`3px dashed ${C.dry}`}}/>2023 report (2014–23)</span>
          <span className="legend"><span style={{borderTop:`3px solid ${C.wet}`}}/>2025 report (2014–25)</span>
        </div>
        <div className="read"><b>What changed:</b> the NT corrected {revisions.length} station-year readings between reports.
          Across the panel they nearly cancel out: the largest shift in the average is {signed(maxShift.d)}
          {" "}vehicles/day ({maxShift.year}). The 2023 report’s series is rebuilt from the 2025 report’s panel values with the {revisions.length} documented 2023-report readings restored.</div>
      </div>
      <div className="card">
        <div className="eyebrow">Revision ledger</div>
        <h2 className="sec">Readings the NT changed</h2>
        <div className="cap">Two-way AADT for the same station and year, in the 2023 and 2025 reports</div>
        <div className="ledger">{biggest.map(r=><div key={`${r.site}${r.year}`} className="lrow">
          <div className="lhead"><b>{r.road}</b><span>{r.site} · {r.year}</span></div>
          {r.location&&<div className="lloc">{r.location}</div>}
          <div className="lvals"><span className="old">{fmt(r.before)}</span><span className="arr">→</span>
            <span className="new">{fmt(r.after)}</span>
            <span className={`chip ${r.change>0?"up":"down"}`}>{signed(r.change)}{r.changePct!=null?` (${signed(r.changePct,0)}%)`:""}</span></div>
          {r.note&&<div className="lnote">{r.note}</div>}
        </div>)}</div>
        <div className="read"><b>Stuart Highway:</b> the 2023 report placed its busiest Stuart Highway reading (27,602) at UDVDP020,
          north of the Arnhem Highway. The 2025 report puts a near-identical value at UDVDP017, near Howard Springs Road,
          and lowers UDVDP020 to 12,626. This looks like readings attributed to the wrong counter rather than a change in traffic.</div>
      </div>
    </div>

    <div className="note"><b>Editions are kept, not replaced.</b> Download the data exactly as each edition showed it:
      {" "}{editions.map((e,i)=><span key={e.id}>{i>0&&" · "}<a href={e.file} download>{e.label} ({e.report} report, JSON)</a></span>)}.
      {" "}Source PDFs are on the <a href="https://dli.nt.gov.au/industry/technical-standards-guidelines-and-specifications/traffic-data" target="_blank" rel="noopener">NT report archive</a>;
      the NT open data portal’s workbooks currently stop at the 2023 report.</div>
  </section>;
}
