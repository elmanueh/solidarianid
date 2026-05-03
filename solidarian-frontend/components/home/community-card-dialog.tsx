import { ROUTES } from '@/features/routes';
import Image from 'next/image';
import Link from 'next/link';

interface CommunityCardDialogProps {
  community: {
    id: string;
    name: string;
    description: string;
    imageUrl: string;
  };
  index: number;
}

export function CommunityCardDialog({ community, index }: Readonly<CommunityCardDialogProps>) {
  return (
    <Link href={ROUTES.communities.detail(community.id)}>
      <div
        className="group flex h-full flex-col overflow-hidden rounded-2xl border border-border bg-card shadow-md transition-all hover:border-chart-2/30 hover:shadow-lg hover:shadow-chart-2/10 active:scale-95"
        style={{ animationDelay: `${index * 100}ms` }}
      >
        {/* Image */}
        <div className="relative h-32 overflow-hidden rounded-t-2xl md:h-40">
          <Image
            src={community.imageUrl}
            alt={community.name}
            fill
            className="object-cover transition-transform duration-1000 group-hover:scale-110"
            sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw"
            loading={index === 0 ? 'eager' : 'lazy'}
            priority={index === 0}
          />
        </div>

        {/* Content */}
        <div className="flex flex-1 flex-col gap-2 p-4">
          <h4 className="line-clamp-2 text-base font-bold tracking-tight text-foreground transition-colors group-hover:text-chart-2">
            {community.name}
          </h4>
          <p className="line-clamp-2 text-xs font-semibold tracking-wide text-muted-foreground opacity-70">
            {community.description}
          </p>
        </div>
      </div>
    </Link>
  );
}
