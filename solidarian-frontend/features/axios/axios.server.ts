import 'server-only';

import axios, { type AxiosInstance } from 'axios';
import { headers } from 'next/headers';

const buildBaseURL = (url: string) => (url.includes('api.') ? url : `${url}/api`);

export const getServerAxiosClient = async (): Promise<AxiosInstance> => {
  const requestHeaders = await headers();
  const cookieHeader = requestHeaders.get('cookie') ?? '';
  const baseURL = buildBaseURL(process.env.NEXT_INTERNAL_GATEWAY_URL!);

  return axios.create({
    baseURL,
    timeout: 5000,
    headers: {
      'Content-Type': 'application/json',
      ...(cookieHeader ? { cookie: cookieHeader } : {}),
    },
    withCredentials: true,
  });
};
