import { getCollection } from 'astro:content';

const all = await getCollection('countries', (c) => c.data.show);
const ids = new Set(all.map((c) => c.id));
export const countries = all.sort((a, b) => a.data.name.localeCompare(b.data.name));
export const cities = (await getCollection('cities', (c) => c.data.show && ids.has(c.data.country.id)))
  .sort((a, b) => a.data.name.localeCompare(b.data.name));
const cityIds = new Set(cities.map((c) => c.id));
export const stories = (await getCollection('stories', (s) => !s.data.draft && cityIds.has(s.data.city.id)))
  .sort((a, b) => b.data.year - a.data.year || a.data.title.localeCompare(b.data.title));

export type Country = (typeof countries)[number];
export type City = (typeof cities)[number];
export type Story = (typeof stories)[number];

export const citiesOf = (id: string) => cities.filter((c) => c.data.country.id === id);
export const storiesOf = (id: string) => stories.filter((s) => s.data.city.id === id);
export const countryOf = (c: City) => countries.find((x) => x.id === c.data.country.id)!;
export const cityOf = (s: Story) => cities.find((x) => x.id === s.data.city.id)!;
export const countryUrl = (c: Country) => `/${c.id}/`;
export const cityUrl = (c: City) => `/${c.data.country.id}/${c.id}/`;
export const storyUrl = (s: Story) => `/stories/${s.id}/`;

/** 2026 → "2026", two years → "2025, 2026", more → "2016 to 2024" */
export const yearText = (years: number[]) => {
  const y = [...new Set(years)].sort((a, b) => a - b);
  return y.length > 2 ? `${y[0]} to ${y[y.length - 1]}` : y.join(', ');
};
/** One or two lines for the postmark. */
export const markLines = (years: number[]) => {
  const y = [...new Set(years)].sort((a, b) => a - b);
  return y.length > 1 ? [y[0], y[y.length - 1]] : y;
};
/** Accepts a YouTube link or a bare video id. */
export const youtubeId = (v?: string) =>
  v?.match(/(?:youtu\.be\/|[?&]v=|\/(?:embed|shorts|live)\/)([\w-]{11})/)?.[1] ?? (v && /^[\w-]{11}$/.test(v) ? v : undefined);
