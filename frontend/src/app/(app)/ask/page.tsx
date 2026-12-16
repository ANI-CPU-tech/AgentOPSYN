'use client';

import AgentChat from '@/components/AgentChat';
import { PageHeader } from '@/components/ui';
import { canDecide, useSession } from '@/lib/session';

export default function AskPage() {
  const { user } = useSession();
  return (
    <>
      <PageHeader title="Ask" description="Ask about your systems. Answers use the tools you are signed in to and list their sources." />
      <AgentChat canDecide={canDecide(user)} />
    </>
  );
}
