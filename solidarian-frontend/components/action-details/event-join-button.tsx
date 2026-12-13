'use client';

import { Button } from '@/components/ui';
import { JOIN_EVENT_MUTATION, LEAVE_EVENT_MUTATION } from '@/features/actions/api/graphql/actions.documents';
import { getErrorMessage } from '@/features/axios/errors.handler';
import { useAppSelector } from '@/features/redux/redux-hook';
import { useMutation } from '@apollo/client/react';
import { IconCircleCheck } from '@tabler/icons-react';
import { useCallback, useState, useSyncExternalStore } from 'react';
import { toast } from 'sonner';

const EVENT_BUTTON_BY_STATE = {
  past: {
    content: 'Evento finalizado',
    variant: 'outline',
    className: 'bg-muted/60 text-muted-foreground hover:bg-muted/60',
  },
  canJoin: {
    content: 'Unirme al evento',
    variant: 'default',
    className: 'bg-brand-500 text-white hover:bg-brand-500/90',
  },
  canLeave: {
    content: '¡Te has unido!',
    variant: 'outline',
    className: 'border-brand-500/20 bg-brand-500/10 text-brand-500 hover:bg-brand-500/15 hover:text-brand-500',
  },
  loading: {
    content: 'Cargando...',
    variant: 'default',
    className: 'bg-brand-500 text-white hover:bg-brand-500',
  },
} as const;

interface EventJoinButtonProps {
  eventId: string;
  eventName: string;
  initialDate: number;
  assistantIds: string[];
}

function usePastEvent(initialDate: number) {
  const subscribe = useCallback(
    (onChange: () => void) => {
      let timeout: ReturnType<typeof setTimeout> | undefined;
      const check = () => {
        clearTimeout(timeout);
        const remaining = initialDate - Date.now();
        onChange();
        if (Number.isFinite(remaining) && remaining > 0) {
          timeout = setTimeout(check, Math.min(remaining, 2_147_483_647));
        }
      };
      check();
      window.addEventListener('focus', check);
      return () => {
        clearTimeout(timeout);
        window.removeEventListener('focus', check);
      };
    },
    [initialDate]
  );
  const getSnapshot = useCallback(() => initialDate <= Date.now(), [initialDate]);
  return useSyncExternalStore<boolean | null>(subscribe, getSnapshot, () => null);
}

export default function EventJoinButton(props: Readonly<EventJoinButtonProps>) {
  const userId = useAppSelector(state => state.auth.currentUser?.id);
  return <EventJoinControl key={JSON.stringify([props.eventId, userId])} {...props} userId={userId} />;
}

function EventJoinControl({
  eventId,
  eventName,
  initialDate,
  assistantIds,
  userId,
}: Readonly<EventJoinButtonProps & { userId?: string }>) {
  const [joinEventMutation] = useMutation(JOIN_EVENT_MUTATION);
  const [leaveEventMutation] = useMutation(LEAVE_EVENT_MUTATION);
  const joinedFromProps = !!userId && assistantIds.includes(userId);
  const [membership, setMembership] = useState({ source: joinedFromProps, joined: joinedFromProps });
  const [isUpdating, setIsUpdating] = useState(false);
  const isPastEvent = usePastEvent(initialDate);

  // Reconcile changes received from the server without an effect or a second committed render.
  if (membership.source !== joinedFromProps) {
    setMembership({ source: joinedFromProps, joined: joinedFromProps });
  }
  const isJoined = membership.source === joinedFromProps ? membership.joined : joinedFromProps;

  const toggleJoinStatus = async () => {
    if (initialDate <= Date.now()) {
      toast.error('Este evento ya ha finalizado.');
      return;
    }
    if (!userId || isUpdating) return;

    const nextJoined = !isJoined;
    setMembership({ source: joinedFromProps, joined: nextJoined });
    setIsUpdating(true);

    try {
      if (nextJoined) {
        await joinEventMutation({ variables: { eventId } });
      } else {
        await leaveEventMutation({ variables: { eventId } });
      }

      toast(nextJoined ? '¡Te has unido al evento!' : 'Has cancelado tu asistencia', {
        description: nextJoined ? 'Te esperamos en ' + eventName : 'Ya no estás inscrito en ' + eventName,
        icon: nextJoined ? <IconCircleCheck className="text-emerald-600" /> : undefined,
      });
    } catch (error) {
      setMembership(previous =>
        previous.source === joinedFromProps ? { source: joinedFromProps, joined: isJoined } : previous
      );
      toast.error(getErrorMessage(error));
    } finally {
      setIsUpdating(false);
    }
  };

  const buttonStateKey = () => {
    if (isUpdating || isPastEvent === null || !userId) return 'loading';
    if (isPastEvent) return 'past';
    if (isJoined) return 'canLeave';
    return 'canJoin';
  };

  const buttonState = EVENT_BUTTON_BY_STATE[buttonStateKey()];

  return (
    <Button
      type="button"
      onClick={toggleJoinStatus}
      variant={buttonState.variant}
      size="lg"
      disabled={isPastEvent !== false || isUpdating || !userId}
      className={`h-12 w-full cursor-pointer rounded-2xl ${buttonState.className}`}
    >
      {buttonState.content}
    </Button>
  );
}
