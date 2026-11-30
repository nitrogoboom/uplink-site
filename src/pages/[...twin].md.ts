// /index.md, /services.md, /services/SLUG.md …: each indexable page as Markdown, for AI tools (src/lib/agents.ts)
import type { APIRoute, GetStaticPaths } from 'astro';
import { twinOf, twins } from '../lib/agents';

export const getStaticPaths = (async () =>
  (await twins()).map((t) => ({
    params: { twin: twinOf(t.path).replace(/^\//, '').replace(/\.md$/, '') },
    props: { build: t.build },
  }))) satisfies GetStaticPaths;

export const GET: APIRoute = async ({ props, site }) =>
  new Response(await (props as Awaited<ReturnType<typeof twins>>[number]).build(site!), {
    headers: { 'Content-Type': 'text/markdown; charset=utf-8' },
  });
