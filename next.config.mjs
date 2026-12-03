/** @type {import('next').NextConfig} */
const nextConfig = {
  // RoadState lives at roadstate.vercel.app. The old custom domain stays attached
  // until harshrastogii.com lapses (June 2027) and sends every path here, so links
  // already shared keep working.
  async redirects() {
    return [
      {
        source: "/:path*",
        has: [{ type: "host", value: "roadstate.harshrastogii.com" }],
        destination: "https://roadstate.vercel.app/:path*",
        permanent: true,
      },
    ];
  },
};
export default nextConfig;
