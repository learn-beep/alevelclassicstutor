import site from '../data/site.json';
import section from '../data/section.json';
const S: any = section;
export const cropsOn = (import.meta.env.CROPS ?? process.env.CROPS ?? 'on') !== 'off';
export function waLink(context: string): string {
  const msg = `Hi, I'm looking for ${S.waTutor || 'a Classics, Latin or Greek Tutor'}. The student is in Year ..... Their name is ..................... we would like ........ lessons per week, the best two times for tutoring are ................. and ......................`;
  return `https://wa.me/${site.whatsapp}?text=${encodeURIComponent(msg)}`;
}
