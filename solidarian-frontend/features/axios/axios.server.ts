import 'server-only';

import axios, { type AxiosInstance } from 'axios';
import { headers } from 'next/headers';

export const getServerAxiosClient = async (): Promise<AxiosInstance> => {
  const requestHeaders = await headers();
  const cookieHeader = requestHeaders.get('cookie') ?? '';

  const gatewayUrl = process.env.NEXT_INTERNAL_GATEWAY_URL;
  if (!gatewayUrl) throw new Error('Missing NEXT_INTERNAL_GATEWAY_URL environment variable.');

  return axios.create({
    baseURL: new URL('/api', gatewayUrl).toString(),
    timeout: 5000,
    headers: {
      'Content-Type': 'application/json',
      ...(cookieHeader ? { cookie: cookieHeader } : {}),
    },
    withCredentials: true,
  });
};
