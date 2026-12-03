"use client";
import {nt,C} from "@/lib/data";
import {HBar} from "./Charts";

export default function TabSafety(){
  const {topRoads}=nt;
  const exposure=topRoads.slice(0,10).map(r=>({label:r.road,value:r.aadt,sub:`${r.site} · ${r.region}`}));

  return <section className="tab">
    <h2 className="sec">Road safety context</h2>
    <div className="note" style={{marginTop:10}}>This dashboard contains traffic counts, not crash records.
      The chart below shows vehicle exposure at primary count sites. It cannot estimate crash probability,
      injury risk or the effect of a safety treatment.</div>

    <div style={{marginTop:26}}>
      <h2 className="sec">Highest-volume primary count sites</h2>
      <div className="cap">2025 average daily vehicles at one count location per road · exposure context only</div>
      <div className="card"><HBar data={exposure} height={300} color={C.alert}/>
        <div className="read"><b>How to read this:</b> higher counts mean more vehicles passed the listed counter.
          Crash outcomes also depend on speed, road design, vehicle mix and other factors that this series does not measure.
          Use crash data and road audits for safety decisions.</div>
      </div>
    </div>
  </section>;
}
