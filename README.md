# Gangnam First

14-page Korean lounge website for Deno Deploy. Production remains at https://gangnam1st.com/full1 behind Amazon CloudFront and Route 53.

## Edit and build

- Shared layout and service pages: `scripts/build.py`.
- Journal articles and FAQs: `scripts/content.py`.
- Styles and browser interactions: `public/assets/site.css` and `site.js`.
- Each photo has one visible placement. Home and journal thumbnails use responsive WebP sources, with separate photos inside the articles.
- Regenerate HTML with `python scripts/build.py` and commit generated `public/` files too. Python is not needed on Deno Deploy.

## Validate and run

`deno task check`, `deno task test`, and `python scripts/verify.py` (BeautifulSoup required for the offline content check). Run with `deno task start`.

The server preserves root and `/fullsalong` redirects to `/full1`, serves real 404s, supports HEAD and ETag validation, and blocks indexing of origin preview domains. HTML/CSS/JS have a 60-second shared cache lifetime; WebP files are immutable and should receive a new filename if replaced. CloudFront behavior may impose its own cache minimum.

## Photography sources

Additional editorial photographs are distributed by PxHere under CC0. Each linked source page records its license.

| Asset | Original |
| --- | --- |
| amber-entry-hall | https://pxhere.com/en/photo/1605924 |
| evening-traffic-lights | https://pxhere.com/en/photo/920 |
| dinner-gathering-table | https://pxhere.com/en/photo/99896 |
| pickup-rear-seat | https://pxhere.com/en/photo/475524 |
| amber-chandelier | https://pxhere.com/en/photo/709206 |
| evening-drinks-table | https://pxhere.com/en/photo/3412 |
| lamplit-lounge-chair | https://pxhere.com/en/photo/856389 |
| city-meeting-lights | https://pxhere.com/en/photo/152 |
| lamp-lit-dining-table | https://pxhere.com/en/photo/937347 |
| curbside-taxi | https://pxhere.com/en/photo/95268 |
| group-music-microphones | https://pxhere.com/en/photo/1293398 |
| bar-glass-pour | https://pxhere.com/en/photo/64516 |
| velvet-lounge-seat | https://pxhere.com/en/photo/1084688 |
| pickup-passenger-cabin | https://pxhere.com/en/photo/1266502 |
| room-stage-microphone | https://pxhere.com/en/photo/813230 |
| whiskey-tumbler-table | https://pxhere.com/en/photo/974038 |
| warm-entry-corridor | https://pxhere.com/en/photo/1341743 |
| gangnam-city-panorama | https://pxhere.com/en/photo/768120 |
