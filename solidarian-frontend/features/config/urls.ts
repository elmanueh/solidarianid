const GATEWAY_GRAPHQL_WS_URL = `${process.env.NEXT_PUBLIC_GATEWAY_URL}/graphql`.replace(/^http/, 'ws');

const isBrowser = (): boolean => globalThis.window !== undefined;
const buildBaseURL = (url: string) => (url.includes('api.') ? url : `/api${url}`);
const resolveUrl = (path: string): string => (isBrowser() ? path : `${process.env.NEXT_INTERNAL_GATEWAY_URL!}${path}`);

export const APP_URLS = {
  api: {
    subscriptions: {
      byUser: (userId: string) => resolveUrl(buildBaseURL(`/subscriptions/${encodeURIComponent(userId)}`)),
    },
    users: {
      preferences: (userId: string) => resolveUrl(buildBaseURL(`/users/${encodeURIComponent(userId)}/preferences`)),
    },
  },
  auth: {
    googleOauthLogin: buildBaseURL(resolveUrl('/auth/google/login')),
  },
  gateway: {
    photos: () => resolveUrl('/photos'),
  },
  graphql: {
    http: resolveUrl('/graphql'),
    ws: resolveUrl(GATEWAY_GRAPHQL_WS_URL),
  },
} as const;
