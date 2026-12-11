import questions from '../data/questions.json';
import papers from '../data/papers.json';
import topics from '../data/topics.json';
import section from '../data/section.json';
import meta from '../data/meta.json';

export const S: any = section;
export const META: any = meta;
export type Q = any; export type Paper = any; export type Topic = any;
export const allQuestions: Q[] = questions as Q[];
export const allPapers: Paper[] = papers as Paper[];
export const allTopics: Topic[] = topics as Topic[];
export const byId = new Map(allQuestions.map((q) => [q.id, q]));
export const topicByslug = new Map(allTopics.map((t) => [t.slug, t]));
const mo = (s: string) => Number(s.split(' ')[1]) * 12 + ['June', 'October', 'November'].indexOf(s.split(' ')[0]);
export const seriesOrder = mo;
export function questionsForTopic(slug: string): Q[] {
  return allQuestions.filter((q) => q.topics.includes(slug)).sort((a, b) => mo(b.series) - mo(a.series) || a.level.localeCompare(b.level) || a.comp.localeCompare(b.comp) || a.number - b.number || a.question.localeCompare(b.question));
}
export const MATERIALS: string = S.materials || 'https://www.ocr.org.uk/';
export const FIRST_SERIES: string = META.firstSeries || '';
export const LATEST_SERIES: string = META.latestSeries || '';
export const SINCE: string = FIRST_SERIES.split(' ')[1] || '';
/** [group, short label, badge colour 1-4, motif, where it is examined] */
export const GROUPS: [string, string, number, string, string][] = S.groups || [];
export function groupInfo(group: string) {
  const g = GROUPS.find((x) => x[0] === group) || GROUPS[0] || ['', '', 1, 'book', ''];
  return { group: g[0], short: g[1], badge: g[2], motif: g[3], where: g[4] };
}
export const TYPES: { title: string; slug: string; n: number }[] = META.types || [];
export const typeSlug = (title: string) => TYPES.find((t) => t.title === title)?.slug;
export const ESSAY_TYPES: string[] = S.essayTypes || [];
export const lvl = (q: { level: string }) => (q.level === 'AS' ? 'AS' : 'A level');
export const compOf = (q: { spec: string; comp: string }) => `${q.spec}/${q.comp}`;
export const short = (name: string) => name.split(':')[0];
