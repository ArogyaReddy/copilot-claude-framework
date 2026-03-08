# CLAUDE.md — apps/web (Frontend)
# ════════════════════════════════════════════════════════════════

## Stack (this app only)
- React 18 with TypeScript
- Tailwind CSS — utility classes only, no custom CSS unless unavoidable
- React Query (TanStack) for server state
- Zustand for client state
- React Router v6

## Component Rules
- Every component goes in src/components/<domain>/<ComponentName>/
- Each component folder contains: index.tsx, ComponentName.test.tsx
- Props interface defined in the same file, above the component
- No default exports except for page-level components in src/pages/

## State Management
- Server state (API data) → React Query ONLY, never useState for fetched data
- UI state (modals, tabs) → useState or useReducer locally
- Global client state (user, theme) → Zustand store in src/store/

## API Calls
- All API calls go through src/lib/api.ts — never fetch() directly in components
- Always handle loading, error, and empty states — no exceptions
- React Query keys pattern: ['resource', id, 'sub-resource']

## Styling Rules
- Mobile-first breakpoints (sm: → md: → lg:)
- Dark mode via Tailwind dark: prefix — check globals before adding new colors
- No inline styles except for dynamic values that Tailwind cannot express
- Animation: use Tailwind animate- classes or Framer Motion (already installed)

## Forms
- All forms use React Hook Form — no controlled components for forms
- Validation schema defined with Zod in src/validations/<form-name>.ts
- Form errors displayed below the field, never in alerts

## Testing (Frontend)
- Use Vitest + Testing Library
- Test user interactions, not implementation details
- Mock API calls at the React Query / fetch level, not component internals
- Accessibility: every interactive element must be testable by role

## Skill Files to Read
Before creating a component: .claude/skills/patterns/react-component.md
Before adding a form: .claude/skills/patterns/form-pattern.md
Before adding API integration: .claude/skills/patterns/api-client.md
