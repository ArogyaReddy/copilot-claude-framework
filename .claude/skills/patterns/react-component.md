# Skill: React Component Pattern
# ════════════════════════════════════════════════════════════════
# Read before creating any new React component.
# ════════════════════════════════════════════════════════════════

## Standard Component Structure

```typescript
// src/components/user/UserCard/index.tsx
import { type FC } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../../../lib/api';

// ── Types ──────────────────────────────────────────────────────
interface UserCardProps {
  userId: string;
  onAction?: (userId: string) => void;
}

// ── Component ─────────────────────────────────────────────────
const UserCard: FC<UserCardProps> = ({ userId, onAction }) => {
  const { data: user, isLoading, isError } = useQuery({
    queryKey: ['user', userId],
    queryFn: () => api.get(`/users/${userId}`),
  });

  // Always handle all three states
  if (isLoading) return <UserCardSkeleton />;
  if (isError) return <ErrorMessage message="Failed to load user" />;
  if (!user) return null;

  return (
    <div className="rounded-lg border border-gray-200 p-4">
      <h3 className="text-lg font-semibold">{user.name}</h3>
      <p className="text-sm text-gray-500">{user.email}</p>
      {onAction && (
        <button
          onClick={() => onAction(userId)}
          className="mt-2 rounded bg-blue-500 px-3 py-1 text-sm text-white"
        >
          Action
        </button>
      )}
    </div>
  );
};

export default UserCard;
```

## Test Pattern
```typescript
// src/components/user/UserCard/UserCard.test.tsx
import { render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { vi } from 'vitest';
import UserCard from '.';
import { api } from '../../../lib/api';

vi.mock('../../../lib/api');

const wrapper = ({ children }) => (
  <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
    {children}
  </QueryClientProvider>
);

describe('UserCard', () => {
  it('renders user data when loaded', async () => {
    vi.mocked(api.get).mockResolvedValue({ id: '1', name: 'Alice', email: 'alice@example.com' });
    render(<UserCard userId="1" />, { wrapper });
    await waitFor(() => expect(screen.getByText('Alice')).toBeInTheDocument());
  });

  it('renders loading skeleton while fetching', () => {
    vi.mocked(api.get).mockImplementation(() => new Promise(() => {}));
    render(<UserCard userId="1" />, { wrapper });
    expect(screen.getByTestId('skeleton')).toBeInTheDocument();
  });

  it('renders error message on fetch failure', async () => {
    vi.mocked(api.get).mockRejectedValue(new Error('Network error'));
    render(<UserCard userId="1" />, { wrapper });
    await waitFor(() => expect(screen.getByText(/Failed to load/i)).toBeInTheDocument());
  });
});
```

## Rules
- Props interface always above the component, never inline
- Always handle loading + error + empty states — no exceptions
- Server state via React Query — never useState for API data
- All API calls through src/lib/api — never direct fetch()
- Tailwind for styling — mobile first (no class before sm:)
- No default exports except page-level components
