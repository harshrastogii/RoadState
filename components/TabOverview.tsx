"use client";
import {nt,C,fmt} from "@/lib/data";
import {HBar} from "./Charts";
import RegionMap from "./RegionMap";

const AUD=[
  ["Travellers & grey nomads","Annual restriction records show which routes have appeared in access reports during wet-season months. Check current road status before travelling."],
  ["Remote community residents","Use the historical register to identify recurring access issues on a route, alongside local advice and current road updates."],
  ["Councils & road authorities","Compare repeated affected locations when reviewing drainage, sealing and maintenance priorities."],
  ["Emergency services & police","Historical affected-month patterns can inform seasonal readiness, but they are not a live road-status feed or a forecast."],
  ["Freight & tourism operators","Review recurring restriction periods when planning routes and schedules, then confirm conditions close to departure."],
];

export default function TabOverview(){
  const {meta,regions}=nt;
  const bars=regions.map(r=>({label:r.region,value:r.aadt,sub:`${r.stationCount} stations`}));
  return <section className="tab">
    <div className="hero fadeUp">
      <div className="num">{meta.change2014Pct>0?"+":""}{meta.change2014Pct}%</div>
      <div className="txt">Average daily traffic across the same <b>{meta.panelStations} vehicle count stations</b>{" "}
        rose from 2014 to 2025. The recent 2020–25 comparison is <b>+{meta.change2020Pct}%</b>.</div>
    </div>

    <div className="strip">
      <div className="stat fadeUp"><div className="v">{fmt(meta.busiest.aadt)}</div>
        <div className="l">Highest 2025 primary-site AADT</div>
        <div className="s">{meta.busiest.road}, {meta.busiest.region} · {meta.busiest.site}</div></div>
      <div className="stat fadeUp" style={{animationDelay:".1s"}}><div className="v">{meta.wetPct}%</div>
        <div className="l">2025 register rows with wet-month overlap</div>
        <div className="s">Rows naming one or more Nov–Mar affected months</div></div>
      <div className="stat fadeUp" style={{animationDelay:".18s"}}><div className="v">{fmt(meta.stations)}</div>
        <div className="l">2025 primary vehicle stations</div>
        <div className="s">A fixed cohort of {meta.panelStations} supports the 2014–25 trend</div></div>
    </div>

    <div className="grid2">
      <div className="card">
        <div className="eyebrow">Fig. 1</div>
        <h2 className="sec">Traffic at primary count sites by region</h2>
        <div className="cap">Mean two-way AADT per station, {meta.latest}; station counts shown beside regions</div>
        <HBar data={bars} height={280} colorFn={d=>d.label==="Darwin"?C.wet:C.muted}/>
        <div className="read"><b>How to read this:</b> each bar is the average at primary counters in that report region.
          This compares typical counter volumes; it does not add counters together to estimate regional or network-wide traffic.</div>
      </div>
      <div className="card">
        <div className="eyebrow">Fig. 2</div>
        <h2 className="sec">Where the primary counters sit</h2>
        <div className="cap">Bubble size reflects mean AADT per station · hover a region</div>
        <RegionMap height={280}/>
        <div className="read"><b>How to read this:</b> bubbles locate report regions and compare average primary-site
          traffic. The map is not a road-network volume map.</div>
      </div>
    </div>

    <div style={{marginTop:30}}>
      <div className="eyebrow">Who it’s for</div>
      <h2 className="sec">Using the report</h2>
      <div className="cap">Historical traffic counts and access restrictions support planning; they do not describe current conditions.</div>
      <div className="auds">
        {AUD.map(([who,what],i)=><div key={who} className="aud" style={{animationDelay:`${i*0.08}s`}}>
          <div className="who">{who}</div><div className="what">{what}</div></div>)}
      </div>
    </div>

    <div className="note"><b>What the series says:</b> the mean at the fixed 73-station cohort was 6,052 vehicles per day in 2014,
      dipped to 5,636 in 2020, and reached 6,217 in 2025. That is +2.7% over 2014–25 and +10.3% over 2020–25.
      These are counter averages, not network totals, congestion measures or travel-time estimates. Restriction records describe
      reported affected periods and should be checked against current road conditions.</div>
  </section>;
}
