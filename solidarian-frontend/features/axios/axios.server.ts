import 'server-only';

import axios, { type AxiosInstance } from 'axios';
import { headers } from 'next/headers';

export const getServerAxiosClient = async (): Promise<AxiosInstance> => {
  const requestHeaders = await headers();
  const cookieHeader = requestHeaders.get('cookie') ?? '';

  return axios.create({
    baseURL: `${process.env.NEXT_INTERNAL_GATEWAY_URL}/api`,
    timeout: 5000,
    headers: {
      'Content-Type': 'application/json',
      ...(cookieHeader ? { cookie: cookieHeader } : {}),
    },
    withCredentials: true,
  });
};
