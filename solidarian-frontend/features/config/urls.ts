const GATEWAY_GRAPHQL_WS_URL = `${process.env.NEXT_PUBLIC_GATEWAY_URL}/api/graphql`.replace(/^http/, 'ws');

const isBrowser = (): boolean => globalThis.window !== undefined;
const resolveUrl = (path: string): string => (isBrowser() ? path : `${process.env.NEXT_INTERNAL_GATEWAY_URL!}${path}`);

export const APP_URLS = {
  api: {
    subscriptions: {
      byUser: (userId: string) => resolveUrl(`/api/subscriptions/${encodeURIComponent(userId)}`),
    },
    users: {
      preferences: (userId: string) => resolveUrl(`/api/users/${encodeURIComponent(userId)}/preferences`),
    },
  },
  auth: {
    googleOauthLogin: resolveUrl('/api/auth/google/login'),
  },
  gateway: {
    photos: () => resolveUrl('/api/photos'),
  },
  graphql: {
    http: resolveUrl('/api/graphql'),
    ws: resolveUrl(GATEWAY_GRAPHQL_WS_URL),
  },
} as const;
