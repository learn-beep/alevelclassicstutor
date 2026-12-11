import { S, allTopics, allPapers, TYPES } from '../../lib/data';
const tools = [['Practice player', '/practice/'], ['Question of the day', '/today/'], ['Spec checklist', '/specification/'], ['What comes up', '/analysis/'], [S.textsLong, '/set-texts/'], ['Every essay title', '/essays/'], ['Past papers', '/past-papers/']].map(([t, u]) => ({ t, u, kind: 'Tool' }));
export function GET() {
  const items = [
    ...allTopics.map((t) => ({ t: t.name, k: t.group, u: `/questions/${t.slug}/`, kind: t.kind === 'text' ? 'Set text' : 'Topic' })),
    ...allPapers.map((p) => ({ t: `${p.series} ${p.qual === 'AS' ? 'AS' : 'A-level'} ${p.paper} (${p.spec}/${p.comp})`, k: p.spec, u: `/past-papers/${p.slug}/`, kind: 'Paper' })),
    ...TYPES.map((t) => ({ t: t.title, k: 'question type', u: `/questions/type/${t.slug}/`, kind: 'Question type' })),
    ...tools,
  ];
  return new Response(JSON.stringify(items), { headers: { 'Content-Type': 'application/json' } });
}
