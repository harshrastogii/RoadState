import type {Metadata} from "next";
import "./globals.css";

const description="An interactive report on Northern Territory traffic, commuting and wet-season road access, built from open NT Government data.";

export const metadata:Metadata={
  metadataBase:new URL("https://roadstate.harshrastogii.com"),
  title:"RoadState — access, not congestion",
  description,
  openGraph:{
    type:"website",
    url:"/",
    title:"RoadState — access, not congestion",
    description,
    images:[{url:"/og-card.jpg",width:1200,height:627,alt:"RoadState: the NT's road problem is access, not congestion"}],
  },
  twitter:{card:"summary_large_image",images:["/og-card.jpg"]},
};

export const viewport={width:"device-width",initialScale:1};

export default function RootLayout({children}:{children:React.ReactNode}){
  return <html lang="en"><body>{children}</body></html>;
}
