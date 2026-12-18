# Gangnam First

## AWS 운영 배포

gangnam1st.com은 S3와 CloudFront에서 서비스한다. main의 관련 변경은 GitHub Actions의 Publish to AWS에서 빌드 및 검사를 거쳐 배포된다. 원본을 수정한 뒤 `python3 scripts/build.py`를 실행하고 public의 생성 파일도 함께 커밋한다. public의 생성 HTML만 고치면 다음 빌드에서 덮어쓴다.

최초 연결 커밋은 S3의 전체 파일과 일치할 때만 검증을 통과한다. 이후에는 변경 파일만 조건부로 업로드한다. 기존 파일을 자동 삭제하지 않는다. 운영에서 쓰지 않던 사진은 scripts/publish_aws.py의 EXCLUDED에 있다. 경로 함수, DNS, 인증서 변경은 별도 작업이다.

오류가 나면 마지막 정상 변경으로 되돌리는 커밋을 main에 올린 뒤 배포 기록과 운영 URL을 확인한다. 수동 실행은 Publish to AWS에서 main을 선택한다. 자동 롤백은 없다.

홈은 /full1이며 public/routes.json 기준으로 확장자 없는 S3 키에 배포한다. /fullsalong과 루트 리디렉션은 CloudFront에서 유지한다.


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

Sources for the journal and feature photography. The Pexels video links identify the source of the individual stills.

| Asset | License | Original |
| --- | --- | --- |
| amber-bar-counter | Pexels License | https://www.pexels.com/photo/stylish-interior-of-bar-in-restaurant-5490965/ |
| illuminated-bar-shelves | Pexels License | https://www.pexels.com/photo/wine-bottles-on-bar-interior-11828428/ |
| backlit-bottle-arch | Pexels License | https://www.pexels.com/photo/elegant-bar-with-warm-ambient-lighting-31316055/ |
| gangnam-daero-neon-alley | Unsplash License | https://unsplash.com/photos/a-narrow-alley-way-with-neon-signs-hanging-from-the-ceiling-aBC9QnsAjoA |
| gangnam-station-blue-hour | Unsplash License | https://unsplash.com/photos/aerial-view-of-high-rise-buildings-UtEwFVeUMBs |
| two-whisky-tumblers | CC0 | https://pxhere.com/en/photo/941474 |
| whisky-on-ice | CC0 | https://pxhere.com/en/photo/1266892 |
| gangnam-rainy-crossing | Pexels License | https://www.pexels.com/video/gangnam-in-the-rain-16046525/ |
| gangnam-rain-window | CC0 | https://pxhere.com/en/photo/756461 |
| gangnam-evening-bus-stop | Unsplash License | https://unsplash.com/photos/people-walking-on-sidewalk-during-nighttime-Hl8JR2Y7dbI |
| violet-lounge-bar | Pexels License | https://www.pexels.com/photo/stylish-bar-interior-with-illuminated-shelves-29005334/ |
| leather-bar-stools | Pexels License | https://www.pexels.com/photo/modern-bar-interior-with-leather-stools-30349788/ |
| corner-lounge-bar | Pexels License | https://www.pexels.com/photo/interior-design-of-bar-4818319/ |
| cut-glass-whisky-decanter | CC0 | https://pxhere.com/en/photo/1593175 |
| bar-bottles-and-pendants | Pexels License | https://www.pexels.com/photo/illuminated-shelves-with-bottles-of-alcohol-above-the-bar-19335838/ |
| gangnam-night-traffic | Pexels License | https://www.pexels.com/video/gangnam-on-a-rainy-night-16046512/ |
| bar-glass-pour | CC0 | https://pxhere.com/en/photo/64516 |
| whiskey-tumbler-table | CC0 | https://pxhere.com/en/photo/974038 |
