const isBrowser = (): boolean => globalThis.window !== undefined;

const resolveUrl = (path: string): string => {
  if (isBrowser()) return path;

  const gatewayUrl = process.env.NEXT_INTERNAL_GATEWAY_URL;
  return gatewayUrl ? new URL(path, gatewayUrl).toString() : path;
};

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
    get http() {
      return resolveUrl('/graphql');
    },
    get ws() {
      const gatewayUrl = isBrowser() ? globalThis.location.origin : process.env.NEXT_INTERNAL_GATEWAY_URL;
      return gatewayUrl ? new URL('/graphql', gatewayUrl).toString().replace(/^http/, 'ws') : '/graphql';
    },
  },
} as const;
