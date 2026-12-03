import raw from "@/data/nt.json";

export type Meta={latest:number;stations:number;panelStations:number;regionCount:number;closureCount:number;
  wetPct:number;monthlyYear:number|null;bikeYear:number|null;closureYears:number[];
  change2014Pct:number;change2020Pct:number;
  busiest:{road:string;region:string;site:string;location:string;aadt:number}};
export type RegionRow={region:string;aadt:number;stationCount:number;lat:number|null;lon:number|null};
export type RoadRow={road:string;region:string;site:string;location:string;aadt:number};
export type TrendPt={year:number;aadt:number};
export type MonthPt={month:string;adt:number|null};
export type BikeSeries={road:string;values:{month:string;riders:number|null}[]};
export type ClosureMonth={month:string;events:number;season:"Wet"|"Dry"};
export type CatRow={category:string;count:number};
export type LongRoad={road:string;days:number;category:string};
export type RegRow={year:number;road:string|null;location:string|null;site:string|null;days:number|null;
  months:string|null;affectedMonths:number[];restriction:string|null;description:string|null;
  details:string|null;category:string|null;source:string};

export type Edition={id:string;label:string;report:number;published:string;status:"current"|"archived";file:string;
  coverage:{traffic:[number,number];register:number[];monthly:number|null;bike:number|null};
  headline:{busiest:{road:string;aadt:number;year:number};stations:number;registerRows:number;
    wetPct:number;darwinShare:number|null};
  method:string[]};
export type Revision={site:string;road:string;location:string|null;year:number;before:number;after:number;
  change:number;changePct:number|null;note:string|null};
export type Timeline={archiveYears:number[];registerGap:Record<string,string>;editions:Edition[];
  vintages:Record<string,TrendPt[]>;revisions:Revision[];
  likeForLike:{wetPct2023NewMethod:number|null;registerRows2023:number;busiestSite2023In2025Report:number|null}};

export type NT={meta:Meta;regions:RegionRow[];topRoads:RoadRow[];
  trends:Record<string,TrendPt[]>;monthly:MonthPt[];bike:BikeSeries[];
  closuresByMonth:ClosureMonth[];categories:CatRow[];longestRoads:LongRoad[];register:RegRow[];
  timeline:Timeline};

export const nt=raw as unknown as NT;
export const MONTHS=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
export const C={ink:"#0B1F2A",wet:"#1A6E7E",wetD:"#124E5A",dry:"#C6803A",
  alert:"#D4342A",slate:"#5A6B72",muted:"#8A979D",line:"#E4E7E9"};
export const fmt=(n:number)=>n.toLocaleString("en-AU");
