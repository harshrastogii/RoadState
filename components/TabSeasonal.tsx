"use client";
import {useMemo,useState} from "react";
import {nt,C} from "@/lib/data";
import {SeasonBars,Donut} from "./Charts";

const MONTHS=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];

export default function TabSeasonal(){
  const {meta,register}=nt;
  const [period,setPeriod]=useState<"full"|"recent">("recent");
  const [year,setYear]=useState("2025");
  const [q,setQ]=useState("");
  const start=period==="full"?2014:2020;
  const years=meta.closureYears.filter(y=>y>=start&&y<=2025);
  const periodRows=useMemo(()=>register.filter(r=>years.includes(r.year)),[register,years.join(",")]);
  const monthData=useMemo(()=>{
    const counts=Array(12).fill(0);
    for(const row of periodRows) for(const month of row.affectedMonths) counts[month-1]++;
    return MONTHS.map((month,i)=>({month,events:Number((counts[i]/Math.max(years.length,1)).toFixed(1)),
      season:[0,1,2,10,11].includes(i)?"Wet":"Dry"}));
  },[periodRows,years.length]);
  const categories=useMemo(()=>{
    const counts=new Map<string,number>();
    for(const row of periodRows) counts.set(row.category||"Other",(counts.get(row.category||"Other")||0)+1);
    return [...counts.entries()].map(([category,count])=>({category,count})).sort((a,b)=>b.count-a.count);
  },[periodRows]);
  const rows=useMemo(()=>register.filter(r=>(year==="all"||r.year===Number(year))&&
    (!q||(r.road||"").toLowerCase().includes(q.toLowerCase()))),[q,year,register]);
  const monthlyPeak=[...monthData].sort((a,b)=>b.events-a.events)[0];

  return <section className="tab">
    <h2 className="sec">When reported restrictions affect access</h2>
    <div className="cap">Register rows naming each affected month, averaged per available report year · 2024 register unavailable</div>
    <div className="control">
      <label className="lbl" htmlFor="closure-period">Comparison period</label>
      <select id="closure-period" value={period} onChange={e=>setPeriod(e.target.value as "full"|"recent")}>
        <option value="recent">2020–25 · recent comparison</option>
        <option value="full">2014–25 · full available archive</option>
      </select>
      <span style={{color:C.muted,fontSize:".82rem"}}>{years.length} report years in this view</span>
    </div>
    <div className="card"><SeasonBars data={monthData} height={320}/>
      <div style={{display:"flex",gap:18,marginTop:6,fontSize:".8rem"}}>
        <span style={{display:"flex",alignItems:"center",gap:6}}><span style={{width:12,height:12,background:C.wet,borderRadius:2}}/>Wet (Nov–Mar)</span>
        <span style={{display:"flex",alignItems:"center",gap:6}}><span style={{width:12,height:12,background:C.dry,borderRadius:2}}/>Dry (Apr–Oct)</span></div>
      <div className="read"><b>In this period:</b> {monthlyPeak?.month} has the highest average number of register rows
        naming that month as affected. A row can name a range of months, so it may appear in more than one bar.</div>
    </div>

    <div className="grid2" style={{marginTop:24}}>
      <div className="card">
        <h2 className="sec">Restriction types in selected period</h2>
        <div className="cap">Counts of report register rows · {period==="recent"?"2020–25":"2014–25 archive"}</div>
        <Donut data={categories} height={260}/>
        <div className="read"><b>Interpretation:</b> reports distinguish road closures, caution advice, vehicle or weight limits,
          and high-clearance/4WD restrictions. Rows are not necessarily unique closure incidents.</div>
      </div>
      <div className="card">
        <h2 className="sec">2025 access register</h2>
        <div className="cap">{meta.closureCount} extracted report rows · {meta.wetPct}% name at least one Nov–Mar affected month</div>
        <div className="read" style={{marginTop:0}}><b>Field meaning:</b> the report provides “Month(s) Affected” and days affected.
          These fields do not identify when an event began or prove a full road closure.</div>
        <div className="stat" style={{marginTop:22}}><div className="v">{meta.wetPct}%</div>
          <div className="l">Rows with wet-month overlap</div>
          <div className="s">A row is included if any listed month falls in Nov–Mar.</div></div>
      </div>
    </div>

    <div style={{marginTop:26}}>
      <h2 className="sec">Closure and restriction register</h2>
      <div className="cap">Search source rows by year and road · “days” is the report’s affected-day value for that row</div>
      <div className="control">
        <label className="lbl" htmlFor="register-year">Report year</label>
        <select id="register-year" value={year} onChange={e=>setYear(e.target.value)}>
          <option value="2025">2025</option><option value="all">All available years</option>
          {meta.closureYears.filter(y=>y!==2025).map(y=><option key={y} value={y}>{y}</option>)}
        </select>
        <input type="text" placeholder="Filter by road name…" aria-label="Filter register by road name"
          value={q} onChange={e=>setQ(e.target.value)} style={{width:260}}/>
        <span style={{color:C.muted,fontSize:".82rem"}}>{rows.length} rows</span>
      </div>
      <div className="tableScroll"><table>
        <thead><tr><th>Year</th><th>Road</th><th>Location</th><th>Days affected</th><th>Months affected</th><th>Restriction</th><th>Category</th></tr></thead>
        <tbody>{rows.map((r,i)=><tr key={`${r.year}-${r.site||r.road}-${i}`}>
          <td>{r.year}</td><td>{r.road}</td><td style={{color:C.slate}}>{r.location||"—"}</td>
          <td>{r.days??"—"}</td><td>{r.months||"—"}</td>
          <td style={{color:C.slate}}>{r.restriction||r.description||"—"}</td>
          <td><span className="chip" style={{background:"#F2F6F7",color:C.wetD}}>{r.category||"Other"}</span></td>
        </tr>)}</tbody></table></div>
    </div>

    <div className="note"><b>Coverage and comparability:</b> annual records are available for 2014–23 and 2025; the 2024 report’s Table 4D is labelled
      “Year: 2023,” so it is not treated as a 2024 register. The 2014, 2016 and 2018 reports are PDF tables: extracted row counts (342, 579 and 391)
      do not match their printed “All Total” values (369, 614 and 448). The archive keeps those transcribed rows, but pooled comparisons involving
      those years should be read cautiously. Month bars show register rows naming a month as affected, not incident counts or closure start dates.</div>
  </section>;
}
