'use client';

import { Button } from '@/components/ui/button';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';
import { useRetrieveData } from '@/hooks/generics/retrieve-data-custom-hook';
import { IconMessageChatbot } from '@tabler/icons-react';
import { useEffect, useState } from 'react';

type SummaryType = 'cause' | 'action';

interface AISummaryButtonProps {
  type: SummaryType;
  id: string;
  title?: string;
}

interface SummaryResponse {
  id: string;
  summary: string;
}

async function fetchSummary(type: SummaryType, id: string): Promise<SummaryResponse> {
  let endpoint = '';

  switch (type) {
    case 'cause':
      endpoint = `http://localhost:8090/ai/api/v1/causes/${id}/summary`;
      break;
    case 'action':
      endpoint = `http://localhost:8090/ai/api/v1/actions/${id}/summary`;
      break;
    default:
      throw new Error(`Unsupported summary type: ${type}`);
  }

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 60_000); // 60s

  try {
    const response = await fetch(endpoint, {
      method: 'GET',
      signal: controller.signal,
    });

    if (!response.ok) {
      throw new Error(`Failed to fetch summary: ${response.statusText}`);
    }

    return response.json();
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw new Error(`Request timed out after 30s`);
    }
    throw error;
  } finally {
    clearTimeout(timeoutId);
  }
}

export default function AISummaryButton({ type, id, title = 'Resumen IA' }: Readonly<AISummaryButtonProps>) {
  const [open, setOpen] = useState(false);
  const [refetchTrigger, setRefetchTrigger] = useState(0);

  useEffect(() => {
    if (open) {
      setRefetchTrigger(prev => prev + 1);
    }
  }, [open]);

  const { data: summary, loading, error } = useRetrieveData(() => fetchSummary(type, id), [type, id, refetchTrigger]);

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger>
        <Button variant="outline" size="sm" className="gap-2" aria-label={`${title} - ${type}`}>
          <IconMessageChatbot size={18} />
          {title}
        </Button>
      </DialogTrigger>

      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>
            {type === 'cause' && 'Análisis generado por IA sobre esta causa'}
            {type === 'action' && 'Análisis generado por IA sobre esta acción'}
          </DialogDescription>
        </DialogHeader>

        <div className="py-6">
          {loading && (
            <div className="flex items-center justify-center py-8">
              <div className="text-center">
                <div className="mb-2 flex justify-center">
                  <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-border border-t-brand-500" />
                </div>
                <p className="text-sm text-muted-foreground">Generando resumen...</p>
              </div>
            </div>
          )}

          {error && (
            <div className="rounded-lg border border-destructive/50 bg-destructive/10 p-4">
              <p className="text-sm font-medium text-destructive">Error al cargar el resumen</p>
              <p className="mt-1 text-xs text-destructive/80">{error}</p>
            </div>
          )}

          {summary && !loading && (
            <div className="prose prose-sm dark:prose-invert max-w-none">
              <p className="leading-relaxed whitespace-pre-wrap text-foreground">{summary.summary}</p>
            </div>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
}
