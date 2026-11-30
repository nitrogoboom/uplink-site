// The book-checkup agent skill (agentskills.io format), the one entry in /.well-known/ard.json (src/lib/agents.ts)
import type { APIRoute } from 'astro';
import { skill } from '../../../lib/agents';

export const GET: APIRoute = async ({ site }) =>
  new Response(await skill(site!), { headers: { 'Content-Type': 'text/markdown; charset=utf-8' } });
