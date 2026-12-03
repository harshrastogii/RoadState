"use client";
import {useState,useRef} from "react";
import {nt} from "@/lib/data";
import TabOverview from "@/components/TabOverview";
import TabTraffic from "@/components/TabTraffic";
import TabSeasonal from "@/components/TabSeasonal";
import TabSafety from "@/components/TabSafety";
import TabTimeline from "@/components/TabTimeline";

const TABS=["Overview","Traffic & Commutes","Seasonal Access","Road Safety Context","Data Timeline"];
const TIMELINE_TAB=TABS.indexOf("Data Timeline");

export default function Page(){
  const [tab,setTab]=useState(0);
  const mastRef=useRef<HTMLElement>(null);
  const pick=(i:number)=>{setTab(i);const h=mastRef.current?.offsetHeight??0;if(window.scrollY>h)window.scrollTo({top:h,behavior:"smooth"});};
  const {meta}=nt;
  const edition=nt.timeline.editions.find(e=>e.status==="current")!;
  return <>
    <header className="masthead" ref={mastRef}>
      <div className="wrap">
        <div className="dateline"><span>Northern Territory · Open Data</span>
          <span className="rule"/><span>Annual Traffic Report {meta.latest} · 2014–25 series ·{" "}
            <button className="edLink" onClick={()=>pick(TIMELINE_TAB)}>{edition.label}, {nt.timeline.editions.length-1} archived</button></span></div>
        <div className="brand">
          <img src="/logo.svg" alt="RoadState logo" width={38} height={38}/>
          <h1>RoadState: <em>traffic &amp; access</em></h1>
        </div>
        <p className="standfirst"><b>Traffic at a fixed panel of 73 primary counters rose 2.7% from 2014 to 2025;</b>{" "}
          it rose 10.3% from 2020 to 2025. The annual restriction register separately records access limits
          and closures, often with affected months. These data describe counter volumes and reported access
          conditions; they do not measure congestion, travel time or current road status.</p>
      </div>
    </header>

    <nav className="nav"><div className="wrap">
      {TABS.map((t,i)=><button key={t} className={i===tab?"active":""} onClick={()=>pick(i)}>{t}</button>)}
    </div></nav>

    <main className="wrap">
      {tab===0&&<TabOverview/>}
      {tab===1&&<TabTraffic/>}
      {tab===2&&<TabSeasonal/>}
      {tab===3&&<TabSafety/>}
      {tab===4&&<TabTimeline/>}
    </main>

    <footer><div className="wrap">
      <div className="foot-data">Sources: Northern Territory Government, <a href="https://dli.nt.gov.au/__data/assets/pdf_file/0005/1629725/annual-traffic-report-2025.pdf" target="_blank" rel="noopener">Annual Traffic Report {meta.latest}</a>,
        <a href="https://dli.nt.gov.au/industry/technical-standards-guidelines-and-specifications/traffic-data" target="_blank" rel="noopener"> report archive</a>, and the
        <a href="https://data.nt.gov.au/dataset/3fba4ed5-f87c-4b39-b78e-b2a289b6aa34" target="_blank" rel="noopener"> 2023 traffic data workbook</a> for 2014–15.
        Independent project, not affiliated with or endorsed by the NT Government.</div>
      <div className="foot-by">Built by <a href="https://harshrastogii.com" target="_blank" rel="noopener">Harsh Rastogi</a></div>
      <a className="kofi" href="https://ko-fi.com/harshrastogi" target="_blank" rel="noopener">☕ Support this project</a>
    </div></footer>
  </>;
}
