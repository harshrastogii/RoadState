"use client";
import {useMemo,useState} from "react";
import {nt,C,fmt} from "@/lib/data";
import {HBar,Line,Area,MultiLine} from "./Charts";

export default function TabTraffic(){
  const {meta,topRoads,trends,monthly,bike}=nt;
  const [topn,setTopn]=useState(12);
  const panelName=`NT fixed-site average (${meta.panelStations} stations)`;
  const roadNames=Object.keys(trends).filter(r=>r!==panelName).sort();
  const [road,setRoad]=useState(panelName);
  const [period,setPeriod]=useState<"full"|"recent">("full");

  const bars=topRoads.slice(0,topn).map(r=>({
    label:r.road,value:r.aadt,sub:`${r.region} · ${r.site}${r.location?` · ${r.location}`:""}`
  }));
  const periodStart=period==="full"?2014:2020;
  const trend=useMemo(()=>(trends[road]||[])
    .filter(p=>p.year>=periodStart&&p.year<=2025)
    .map(p=>({x:p.year,y:p.aadt})),[trends,road,periodStart]);
  const rhythm=monthly.filter(m=>m.adt!=null).map(m=>({x:m.month,y:m.adt as number}));
  const bikeSeries=bike.map((b,i)=>({name:b.road,color:i===0?C.wet:C.dry,
    values:b.values.filter(v=>v.riders!=null).map(v=>({x:v.month,y:v.riders as number}))}));
  const peak=[...rhythm].sort((a,b)=>b.y-a.y)[0], low=[...rhythm].sort((a,b)=>a.y-b.y)[0];
  const change=trend.length>1?((trend[trend.length-1].y/trend[0].y)-1)*100:0;

  return <section className="tab">
    <h2 className="sec">Busiest primary count sites in {meta.latest}</h2>
    <div className="cap">One highest-volume vehicle counter per road · two-way annual average daily vehicles</div>
    <div className="control">
      <label className="lbl" htmlFor="top-count">Show top</label>
      <input id="top-count" type="range" min={5} max={25} value={topn} onChange={e=>setTopn(+e.target.value)}/>
      <span style={{fontWeight:700,color:C.wet}}>{topn}</span>
    </div>
    <div className="card"><HBar data={bars} height={Math.max(260,topn*26)}/>
      <div className="read"><b>At the leading site:</b> {topRoads[0].road} at {topRoads[0].site} recorded
        {" "}{fmt(topRoads[0].aadt)} vehicles per day in 2025. Each bar represents one count location on that road,
        not traffic summed across the full road.</div>
    </div>

    <div className="grid2" style={{marginTop:24}}>
      <div className="card">
        <h2 className="sec">Traffic trend at matched counters</h2>
        <div className="cap">Mean two-way AADT per station · annual values from the same {meta.panelStations} vehicle counters</div>
        <div className="control">
          <label className="lbl" htmlFor="trend-road">Series</label>
          <select id="trend-road" value={road} onChange={e=>setRoad(e.target.value)}>
            <option value={panelName}>{panelName}</option>
            {roadNames.map(r=><option key={r}>{r}</option>)}
          </select>
          <label className="lbl" htmlFor="trend-period">Period</label>
          <select id="trend-period" value={period} onChange={e=>setPeriod(e.target.value as "full"|"recent")}>
            <option value="full">2014–25 · full series</option>
            <option value="recent">2020–25 · recent comparison</option>
          </select>
        </div>
        {trend.length? <Line data={trend} height={260} yLabel="vehicles/day per station"/> : <div className="cap">No trend data for this selection.</div>}
        <div className="read"><b>{road}:</b> {change>0?"up":"down"} {Math.abs(change).toFixed(1)}% from
          {" "}{trend[0]?.x} to {trend[trend.length-1]?.x}. This is average traffic at matched counters;
          it does not measure congestion or total NT road volume.</div>
      </div>
      <div className="card">
        <h2 className="sec">Monthly traffic profile</h2>
        <div className="cap">Average daily traffic by month · source year {meta.monthlyYear}</div>
        <Area data={rhythm} height={260}/>
        <div className="read"><b>In the {meta.monthlyYear} profile:</b> the mean is highest in {peak?.x} and
          lowest in {low?.x}. This monthly view is a separate snapshot and is not part of the 2014–25 fixed-site series.</div>
      </div>
    </div>

    {bikeSeries.length>0 && <div className="card" style={{marginTop:24}}>
      <h2 className="sec">Darwin bike-path counts · source year {meta.bikeYear}</h2>
      <div className="cap">Riders per day by month at the reported count locations</div>
      <MultiLine series={bikeSeries} height={260}/>
      <div style={{display:"flex",gap:16,marginTop:8,fontSize:".8rem"}}>
        {bikeSeries.map((s,i)=><span key={i} style={{display:"flex",alignItems:"center",gap:6}}>
          <span style={{width:12,height:3,background:s.color,display:"inline-block"}}/>{s.name}</span>)}</div>
      <div className="read"><b>Separate context:</b> the cycling series is from {meta.bikeYear} and should not be read as a 2025 count.</div>
    </div>}

    <div className="note"><b>Traffic panel method:</b> the full series combines 2014–15 from the 2023 ten-year workbook with 2016–25
      from the 2025 Annual Traffic Report. For 2016–23, the latest report differs from the prior release at five station-year pairs;
      the 2025 report values are used consistently. One non-vehicle series is excluded, leaving {meta.panelStations} stations with a
      complete record in all 12 years. Annual values are the mean AADT per station, not network totals.</div>
  </section>;
}
