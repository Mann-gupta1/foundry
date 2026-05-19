/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  async rewrites() {
    return [
      { source: "/api/mlflow/:path*", destination: "http://localhost:5000/api/:path*" },
    ];
  },
};

module.exports = nextConfig;
