// /AGENTS.md: what the site is and how an AI tool should read it (src/lib/agents.ts)
import type { APIRoute } from 'astro';
import { agentsMd } from '../lib/agents';

export const GET: APIRoute = async ({ site }) =>
  new Response(await agentsMd(site!), { headers: { 'Content-Type': 'text/markdown; charset=utf-8' } });
