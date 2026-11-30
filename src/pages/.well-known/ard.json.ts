// /.well-known/ard.json: the Agentic Resource Discovery manifest (agenticresourcediscovery.org, v0.91, a proposal).
// It lists what an AI tool can do with the business, as skills; llms.txt isn't listed, as tools find it at its own
// address. Every page links it with <link rel="ard"> (Base.astro).
import type { APIRoute } from 'astro';
import { copy } from '../../lib/copy';
import { SKILL, skillPath } from '../../lib/agents';

export const GET: APIRoute = async ({ site }) => {
  const s = (await copy('agents', undefined)).skill;
  const ard = {
    entries: [
      {
        identifier: `urn:air:${site!.hostname}:${SKILL}`,
        displayName: String(s.name),
        type: 'application/agent-skills+md',
        url: new URL(skillPath, site).href,
        description: String(s.description),
        representativeQueries: s.queries.map(String),
      },
    ],
  };
  return new Response(`${JSON.stringify(ard, null, 1)}\n`, {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};
