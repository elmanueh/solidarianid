'use client';

import { CommunityCardDialog } from '@/components/home/community-card-dialog';
import { Button } from '@/components/ui/button';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';
import { GET_CAUSES_QUERY } from '@/features/causes/api/graphql/causes.documents';
import { GET_COMMUNITIES_QUERY } from '@/features/communities/api/graphql/communities.documents';
import { PexelsImageService } from '@/features/images/pexels-image.service';
import { RootState } from '@/features/redux/store';
import { useRetrieveData } from '@/hooks/generics/retrieve-data-custom-hook';
import { useApolloClient } from '@apollo/client/react';
import { IconMessageChatbot } from '@tabler/icons-react';
import { useEffect, useState } from 'react';
import { useSelector } from 'react-redux';

type AIRecommendedCause = {
  id: string;
  name: string;
  description: string;
};

type AIRecommendationsResponse = {
  recommended_causes: AIRecommendedCause[];
};

type RecommendedCommunity = {
  id: string;
  name: string;
  description: string;
  imageUrl: string;
};

const REQUEST_TIMEOUT_MS = 30_000;
const RECOMMENDATIONS_LIMIT = 3;

const fetchRecommendedCommunities = async (
  userId: string,
  signal: AbortSignal,
  apolloClient: ReturnType<typeof useApolloClient>
): Promise<RecommendedCommunity[]> => {
  const aiResponse = await fetch(
    `http://localhost:8090/ai/api/v1/users/${userId}/recommendations?limit=${RECOMMENDATIONS_LIMIT}`,
    {
      method: 'GET',
      signal,
    }
  );

  if (!aiResponse.ok) {
    throw new Error(`No se pudieron obtener recomendaciones IA (${aiResponse.status}).`);
  }

  const aiData = (await aiResponse.json()) as AIRecommendationsResponse;
  const recommendedCauseIds = aiData.recommended_causes.map(cause => cause.id);

  if (recommendedCauseIds.length === 0) {
    return [];
  }

  const [{ data: causesData }, { data: communitiesData }] = await Promise.all([
    apolloClient.query({ query: GET_CAUSES_QUERY, fetchPolicy: 'network-only' }),
    apolloClient.query({ query: GET_COMMUNITIES_QUERY, fetchPolicy: 'network-only' }),
  ]);

  if (!causesData?.causes || !communitiesData?.communities) {
    throw new Error('No se pudieron resolver las comunidades recomendadas.');
  }

  const causeToCommunityId = new Map(causesData.causes.map(cause => [cause.id, cause.communityId]));
  const communitiesById = new Map(communitiesData.communities.map(community => [community.id, community]));

  const recommendedCommunityBase = Array.from(new Set(recommendedCauseIds))
    .map(causeId => causeToCommunityId.get(causeId))
    .filter((communityId): communityId is string => Boolean(communityId))
    .map(communityId => communitiesById.get(communityId))
    .filter((community): community is { id: string; name: string; description: string } => Boolean(community))
    .slice(0, RECOMMENDATIONS_LIMIT);

  if (recommendedCommunityBase.length === 0) {
    return [];
  }

  const pexelsService = new PexelsImageService();

  return Promise.all(
    recommendedCommunityBase.map(async community => {
      const banner = await pexelsService.getDeterministicBanner({
        uuid: community.id,
        theme: community.name,
      });

      return {
        ...community,
        imageUrl: banner.large,
      };
    })
  );
};

export function RecommendedCommunitiesAIButton() {
  const apolloClient = useApolloClient();
  const currentUserId = useSelector((state: RootState) => state.auth.currentUser?.id);
  const [open, setOpen] = useState(false);
  const [refetchTrigger, setRefetchTrigger] = useState(0);

  useEffect(() => {
    if (open) {
      setRefetchTrigger(prev => prev + 1);
    }
  }, [open]);

  const { data, loading, error } = useRetrieveData(async () => {
    if (!open) {
      return [];
    }

    if (!currentUserId) {
      throw new Error('No se encontró la sesión del usuario.');
    }

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

    try {
      return await fetchRecommendedCommunities(currentUserId, controller.signal, apolloClient);
    } catch (requestError) {
      if (requestError instanceof DOMException && requestError.name === 'AbortError') {
        throw new Error('La solicitud de recomendaciones tardó demasiado.');
      }
      throw requestError;
    } finally {
      clearTimeout(timeoutId);
    }
  }, [open, currentUserId, refetchTrigger]);

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger>
        <Button variant="outline" size="sm" className="gap-2" aria-label="Abrir comunidades recomendadas por IA">
          <IconMessageChatbot size={18} />
          Recomendaciones IA
        </Button>
      </DialogTrigger>

      <DialogContent className="max-h-[90vh] !max-w-6xl overflow-y-auto">
        <DialogHeader>
          <DialogTitle>Comunidades recomendadas para ti</DialogTitle>
          <DialogDescription>
            Seleccionadas con IA a partir de causas alineadas con tus intereses recientes.
          </DialogDescription>
        </DialogHeader>

        <div className="py-4">
          {loading && (
            <div className="flex items-center justify-center py-10">
              <div className="text-center">
                <div className="mb-2 flex justify-center">
                  <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-border border-t-brand-500" />
                </div>
                <p className="text-sm text-muted-foreground">Buscando recomendaciones...</p>
              </div>
            </div>
          )}

          {error && (
            <div className="rounded-lg border border-destructive/50 bg-destructive/10 p-4">
              <p className="text-sm font-medium text-destructive">No se pudieron cargar las comunidades recomendadas</p>
              <p className="mt-1 text-xs text-destructive/80">{error}</p>
            </div>
          )}

          {!loading && !error && (data?.length ?? 0) === 0 && (
            <div className="rounded-lg border border-border bg-muted/30 p-6 text-center text-sm text-muted-foreground">
              Todavía no hay recomendaciones disponibles para tu perfil.
            </div>
          )}

          {!loading && !error && (data?.length ?? 0) > 0 && (
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
              {data?.map((community, index) => (
                <CommunityCardDialog key={community.id} community={community} index={index} />
              ))}
            </div>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
}
