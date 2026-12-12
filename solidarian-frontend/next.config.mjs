import { withSerwist } from '@serwist/turbopack';
import { dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const projectRoot = dirname(fileURLToPath(import.meta.url));

/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  experimental: {
    globalNotFound: true,
  },
  turbopack: {
    root: projectRoot,
  },
  async rewrites() {
    const gatewayUrl = process.env.NODE_ENV === 'development' ? process.env.NEXT_INTERNAL_GATEWAY_URL : undefined;
    if (!gatewayUrl) return [];

    return [
      {
        source: '/api/:path*',
        destination: `${gatewayUrl}/api/:path*`,
      },
      {
        source: '/graphql',
        destination: `${gatewayUrl}/graphql`,
      },
    ];
  },
  images: {
    remotePatterns: [
      {
        protocol: 'https',
        hostname: 'images.pexels.com',
      },
    ],
  },
};

export default withSerwist(nextConfig);
