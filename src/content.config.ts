import { defineCollection, reference } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const text = z.string().nullish().transform((v) => v || undefined);
const photos = z.array(z.object({ image: z.string(), caption: text })).nullish().transform((v) => v ?? []);
const md = (dir: string) => glob({ pattern: '**/*.md', base: `./src/content/${dir}` });

export const collections = {
  countries: defineCollection({
    loader: md('countries'),
    schema: z.object({
      name: z.string(),
      icon: z.string(),            // what the magnet shows, used as its description
      x: z.number(), y: z.number(), // magnet position on the map, in percent
      color: z.string(),            // background of stamps that have no photo yet
      show: z.boolean().default(true),
      intro: text,
      photos,
    }),
  }),
  cities: defineCollection({
    loader: md('cities'),
    schema: z.object({
      name: z.string(),
      country: reference('countries'),
      years: z.array(z.number()).min(1),
      show: z.boolean().default(true),
      cover: text,
      shade: text,                  // tint behind the name on the stamp
      intro: text,
      photos,
    }),
  }),
  stories: defineCollection({
    loader: md('stories'),
    schema: z.object({
      title: z.string(),
      city: reference('cities'),
      year: z.number(),
      cover: text,
      summary: text,
      youtube: text,
      draft: z.boolean().default(false),
      photos,
    }),
  }),
};
