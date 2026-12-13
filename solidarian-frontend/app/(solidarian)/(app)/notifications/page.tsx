'use client';

import { NotificationCard } from '@/components/notifications/notification-card';
import { NotificationHeader } from '@/components/notifications/notification-header';
import { NotificationPagination } from '@/components/notifications/notification-pagination';
import { useAppSelector } from '@/features/redux/redux-hook';
import { PaginatedResult } from '@/features/repository/dexie.repository';
import { Notification } from '@/features/repository/entities/notification';
import notificationsRepository from '@/features/repository/notifications-dexie.repository';
import { useLiveQuery } from 'dexie-react-hooks';
import { IconBell } from '@tabler/icons-react';
import { motion } from 'framer-motion';
import { useState } from 'react';

const PAGE_SIZE = 5;

const EMPTY_NOTIFICATIONS: PaginatedResult<Notification> = { items: [], total: 0, offset: 0, limit: PAGE_SIZE };

export default function NotificationsPage() {
  const currentUserId = useAppSelector(state => state.auth.currentUser?.id);
  return <NotificationsList key={currentUserId ?? ''} currentUserId={currentUserId} />;
}

function NotificationsList({ currentUserId }: Readonly<{ currentUserId?: string }>) {
  const [page, setPage] = useState(1);
  const result = useLiveQuery(async () => {
    if (!currentUserId) return { page, notifications: EMPTY_NOTIFICATIONS, failed: false };

    try {
      const notifications = await notificationsRepository.paginate({
        filter: { userId: currentUserId },
        sortBy: 'createdAt',
        sortDirection: 'desc',
        offset: (page - 1) * PAGE_SIZE,
        limit: PAGE_SIZE,
      });
      return { page, notifications, failed: false };
    } catch (error) {
      console.error('Error fetching notifications:', error);
      return { page, notifications: EMPTY_NOTIFICATIONS, failed: true };
    }
  }, [currentUserId, page]);

  const notifications = result?.notifications ?? EMPTY_NOTIFICATIONS;
  const loading = !result || result.page !== page;
  const isFirstPage = page <= 1;
  const isLastPage = page * PAGE_SIZE >= notifications.total;

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-neutral-50 p-6 dark:bg-background">
        <p className="text-sm text-muted-foreground">Cargando notificaciones...</p>
      </div>
    );
  }

  return (
    <div className="flex min-h-screen flex-col pb-24 dark:bg-background">
      {currentUserId ? <NotificationHeader userId={currentUserId} /> : null}

      {result?.failed ? (
        <p role="alert" className="p-6 text-center text-sm text-muted-foreground">
          No se pudieron cargar las notificaciones.
        </p>
      ) : notifications.total === 0 ? (
        <div className="flex flex-col items-center justify-center px-10 py-20 text-center">
          <div className="mb-6 flex h-20 w-20 items-center justify-center rounded-full bg-neutral-100 text-neutral-300 dark:bg-neutral-800 dark:text-neutral-500">
            <IconBell size={40} />
          </div>
          <h3 className="text-lg font-bold text-brand-ink dark:text-foreground">Todo al dia</h3>
          <p className="max-w-60 text-sm text-neutral-500 dark:text-muted-foreground">
            No tienes notificaciones nuevas en este momento.
          </p>
        </div>
      ) : (
        <div className="flex flex-col gap-3 p-6">
          {notifications.items.map((notification, index) => (
            <motion.div
              key={notification.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.08 }}
            >
              <NotificationCard {...notification} />
            </motion.div>
          ))}
        </div>
      )}

      {notifications.total > 0 ? (
        <NotificationPagination
          page={page}
          setPage={setPage}
          totalItems={notifications.total}
          pageSize={PAGE_SIZE}
          isFirstPage={isFirstPage}
          isLastPage={isLastPage}
        />
      ) : null}
    </div>
  );
}
