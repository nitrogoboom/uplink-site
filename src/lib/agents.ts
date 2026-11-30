// The files for AI tools: a Markdown copy of every indexable page, /AGENTS.md and the book-checkup skill. Built from
// what the pages are built from, so they can't drift from them; English only, as /llms.txt. The pages' HTML links
// each copy with <link rel="alternate" type="text/markdown"> (Base.astro).
// The Home copy leaves the sample reviews out, so an AI tool never quotes them as real clients.
import privacyMd from '../content/en/privacy.md?raw';
import accessibilityMd from '../content/en/accessibility.md?raw';
import { copy, fill } from './copy';
import { email, hours, office, phone, PLACEHOLDERS } from './footer';
import { fill as fillPlaceholders } from './placeholders.mjs';
import { PAGES, getFaq, getGrow, getProjects, getServices, getTeam, pageMeta, pageName } from './site';

const LOCALE = undefined;

// /services → /services.md, / → /index.md (llmstxt.org's rule for an address with no file name)
export const twinOf = (path: string) => (path === '/' ? '/index.md' : `${path}.md`);

export const contactLine = () =>
  `${phone.display} · ${email} · ${office.street}, ${office.city} · ${hours.line}, ${hours.days}`;

const list = (lines: string[]) => lines.map((l) => `- ${l}`).join('\n');
const pair = (term: string, value: string) => `**${term}**: ${value}`;

type Twin = { path: string; build: (site: URL) => Promise<string> };

async function page(site: URL, path: string, h1: string, description: string, body: string[]) {
  const t = await copy('agents', LOCALE);
  return `# ${h1}\n\n> ${description}\n\n${t.source}: ${new URL(path, site).href}\n\n${body.join('\n\n')}\n`;
}

async function home(site: URL) {
  const t = await copy('home', LOCALE);
  const at = (p: string) => new URL(p, site).href;
  const grow = await getGrow(LOCALE);
  return page(site, '/', `${t.hero.title} ${t.hero.accent}`, String(t.description), [
    String(t.hero.lead),
    `## ${t.services.title}`,
    list((await getServices(LOCALE)).map(({ id, data: s }) => `[${s.title}](${at(`/services/${id}`)}): ${s.card}`)),
    `## ${t.grow.title}`,
    String(t.grow.lead),
    ...grow.map(
      (g) => `### ${g.place}: ${g.title}\n\n${list([pair(t.grow.watch, g.watch), pair(t.grow.handle, g.handle)])}`,
    ),
    `## ${t.work.title}`,
    list(
      (await getProjects(LOCALE)).map(
        ({ id, data: p }) => `[${p.name}](${at(`/work/${id}`)}): ${p.client}. ${p.result}.`,
      ),
    ),
    `## ${t.proof.title}`,
    String(t.proof.lead),
    contactLine(),
  ]);
}

async function services(site: URL) {
  const t = await copy('services', LOCALE);
  const all = await getServices(LOCALE);
  return page(site, '/services', String(t.overview.title), String(t.description), [
    String(t.overview.lead),
    ...all.map(({ id, data: s }) =>
      [
        `## [${s.title}](${new URL(`/services/${id}`, site).href})`,
        s.lead,
        list(s.features.map((f) => pair(f.title, f.detail))),
        pair(t.page.bestFor, s.bestFor),
      ].join('\n\n'),
    ),
    `## ${t.faq.title}`,
    ...(await getFaq(LOCALE)).map((f) => `### ${f.q}\n\n${f.a}`),
    `## ${t.faq.cta.title}`,
    String(t.faq.cta.lead),
  ]);
}

async function service(site: URL, id: string) {
  const t = await copy('services', LOCALE);
  const s = (await getServices(LOCALE)).find((e) => e.id === id)!.data;
  const done = (await getProjects(LOCALE)).filter((p) => p.data.services.includes(id));
  return page(site, `/services/${id}`, s.title, s.lead, [
    `## ${t.page.included}`,
    list(s.features.map((f) => pair(f.title, f.detail))),
    pair(t.page.bestFor, s.bestFor),
    `## ${s.page.heading}`,
    ...s.page.body,
    `## ${fill(String(t.page.questions.title), { service: s.title })}`,
    ...s.page.faq.map((f) => `### ${f.q}\n\n${f.a}`),
    ...(done.length
      ? [
          `## ${t.page.projects.title}`,
          list(done.map(({ id: p, data }) => `[${data.name}](${new URL(`/work/${p}`, site).href}): ${data.result}.`)),
        ]
      : []),
  ]);
}

async function work(site: URL) {
  const t = await copy('work', LOCALE);
  return page(site, '/work', String(t.projects.title), String(t.description), [
    String(t.projects.lead),
    ...(await getProjects(LOCALE)).map(({ id, data: p }) =>
      [`## [${p.name}](${new URL(`/work/${id}`, site).href})`, `${p.client}. ${p.result}.`, p.story].join('\n\n'),
    ),
  ]);
}

async function project(site: URL, id: string) {
  const t = await copy('work', LOCALE);
  const p = (await getProjects(LOCALE)).find((e) => e.id === id)!.data;
  const names = new Map((await getServices(LOCALE)).map((s) => [s.id, s.data.title]));
  const c = t.case;
  return page(site, `/work/${id}`, p.name, `${p.client}. ${p.result}.`, [
    list([
      pair(c.client, p.client),
      pair(c.services, p.services.map((s) => `[${names.get(s)}](${new URL(`/services/${s}`, site).href})`).join(', ')),
      pair(c.timeline, p.page.timeline),
      pair(c.result, p.result),
    ]),
    p.story,
    `## ${c.story.start}`,
    ...p.page.challenge,
    `## ${c.story.did}`,
    list(p.page.steps.map((s) => pair(s.title, s.detail))),
    `## ${c.story.result}`,
    list(p.page.results),
  ]);
}

async function about(site: URL) {
  const t = await copy('about', LOCALE);
  return page(site, '/about', String(t.profile.title), String(t.description), [
    ...t.profile.body.map(String),
    list(t.profile.stats.map((s) => pair(s.label, s.value))),
    list(t.profile.card.facts.map((f) => pair(f.term, f.value))),
    `## ${t.process.title}`,
    t.process.steps.map((s, i) => `${i + 1}. ${pair(s.title, s.text)}`).join('\n'),
    `## ${t.team.title}`,
    list((await getTeam(LOCALE)).map((m) => `${m.name}, ${m.role}`)),
    `## ${t.team.cta.title}`,
    String(t.team.cta.lead),
  ]);
}

async function contact(site: URL) {
  const t = await copy('contact', LOCALE);
  const m = t.message;
  return page(site, '/contact', String(m.title), String(t.description), [
    String(m.lead),
    `## ${m.direct}`,
    list([pair(m.call, phone.display), pair(m.email, email)]),
    list(m.queue.facts.map((f) => pair(f.term, f.value))),
    `## ${t.support.title}`,
    String(t.support.lead),
    ...Object.values(t.support.cards).map(
      (card) => `### ${card.title}\n\n${fill(String(card.text), { phone: phone.display })}`,
    ),
  ]);
}

// privacy.md and accessibility.md as written, with their contact placeholders filled and their <!-- notes --> left out
async function text(site: URL, key: 'privacy' | 'accessibility', md: string) {
  const t = (await copy('text-pages', LOCALE))[key];
  const body = fillPlaceholders(md.replace(/<!--[\s\S]*?-->\n?/g, ''), PLACEHOLDERS, `src/content/en/${key}.md`);
  return page(site, PAGES[key].path, await pageName(key, LOCALE), String(t.lead), [body.trim()]);
}

// Every indexable page's copy, in the sitemap's order
export async function twins(): Promise<Twin[]> {
  return [
    { path: '/', build: home },
    { path: '/services', build: services },
    { path: '/work', build: work },
    { path: '/about', build: about },
    { path: '/contact', build: contact },
    { path: '/privacy', build: (site) => text(site, 'privacy', privacyMd) },
    { path: '/accessibility', build: (site) => text(site, 'accessibility', accessibilityMd) },
    ...(await getServices(LOCALE)).map(({ id }) => ({ path: `/services/${id}`, build: (s: URL) => service(s, id) })),
    ...(await getProjects(LOCALE)).map(({ id }) => ({ path: `/work/${id}`, build: (s: URL) => project(s, id) })),
  ];
}

export const SKILL = 'book-checkup'; // the skill's folder name, which its name must match (agentskills.io)
export const skillPath = `/skills/${SKILL}/SKILL.md`;

export async function skill(site: URL) {
  const t = await copy('agents', LOCALE);
  const ui = await copy('ui', LOCALE);
  const home = await copy('home', LOCALE);
  const s = t.skill;
  return [
    '---',
    `name: ${SKILL}`,
    `description: ${JSON.stringify(String(s.description))}`,
    '---',
    '',
    `# ${s.name}`,
    '',
    String(ui.book.lead),
    '',
    `## ${s.how}`,
    '',
    list([
      fill(String(s.call), { phone: phone.display, hours: `${hours.line}, ${hours.days}` }),
      fill(String(s.email), { email }),
      String(t.agents.forms),
    ]),
    '',
    `## ${s.facts}`,
    '',
    list([String(home.hero.ctaNote), String(home.proof.lead), `${ui.site.name}: ${new URL('/', site).href}`]),
    '',
  ].join('\n');
}

export async function agentsMd(site: URL) {
  const t = await copy('agents', LOCALE);
  const ui = await copy('ui', LOCALE);
  const a = t.agents;
  const at = (p: string) => new URL(p, site).href;
  return [
    `# ${fill(String(a.title), { name: String(ui.site.name) })}`,
    '',
    `> ${(await copy('home', LOCALE)).business}`,
    '',
    `## ${a.site.title}`,
    '',
    list([String(a.site.body), String(a.forms), String(a.reviews)]),
    '',
    `## ${a.read.title}`,
    '',
    list([`[llms.txt](${at('/llms.txt')}): ${a.read.llms}`, String(t.twins)]),
    '',
    `## ${a.skills}`,
    '',
    list([`[${t.skill.name}](${at(skillPath)}): ${t.skill.description}`]),
    '',
    `## ${a.contact}`,
    '',
    contactLine(),
    '',
    `[${await pageName('contact', LOCALE)}](${at(PAGES.contact.path)}) · ${(await pageMeta('contact', LOCALE)).description}`,
    '',
  ].join('\n');
}
