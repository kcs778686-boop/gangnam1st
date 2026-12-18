from pathlib import Path
import hashlib, html, json
from xml.etree import ElementTree as ET
from html.parser import HTMLParser
from content import POSTS, FAQ

ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/'public'
ORIGIN='https://gangnam1st.com'
DATE='2026-11-18'
PHONE='010-6740-2737'
TEL='tel:01067402737'
ROUTES={}
PAGE_IMAGES={}
VISUAL_UPDATE='2026-11-23'

class ImageCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []

    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            self.paths.append(dict(attrs)['src'])
CSS=hashlib.sha256((PUBLIC/'assets/site.css').read_bytes()).hexdigest()[:12]
JS=hashlib.sha256((PUBLIC/'assets/site.js').read_bytes()).hexdigest()[:12]
NAV=[('/about','퍼스트 소개'),('/spaces','공간'),('/guide','이용 안내'),('/pickup','픽업 서비스'),('/blog','블로그')]

def esc(t): return html.escape(str(t),quote=True)
def button(url,text,outline=False):
    cls='button outline' if outline else 'button'
    return f'<a class="{cls}" href="{url}">{text}<span class="arrow" aria-hidden="true">↗</span></a>'
def text_link(url,text): return f'<a class="text-link" href="{url}">{text}<span aria-hidden="true">↗</span></a>'
def photo(name,alt,cls='',eager=False):
    loading='loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<picture class="{cls}"><source type="image/webp" srcset="/assets/{name}-640.webp 640w, /assets/{name}-960.webp 960w, /assets/{name}-1672.webp 1672w" sizes="(max-width:680px) 100vw, (max-width:1400px) 90vw, 1280px"><img src="/assets/{name}-960.webp" alt="{esc(alt)}" width="1672" height="941" {loading} decoding="async"></picture>'
def nav_links(path):
    links=[]
    for url,label in NAV:
        current=' aria-current="page"' if path==url or (url=='/blog' and path.startswith('/blog/')) else ''
        links.append(f'<a href="{url}"{current}>{label}</a>')
    return ''.join(links)
def brand(): return '<a class="brand" href="/full1" aria-label="강남 퍼스트 홈"><span class="monogram" aria-hidden="true">GF</span><span class="brand-name">GANGNAM FIRST<small>PRIVATE LOUNGE · SEOUL</small></span></a>'
def header(path):
    return f'<a class="skip-link" href="#main">본문 바로가기</a><header class="site-header"><div class="header-inner container">{brand()}<nav class="desktop-nav" aria-label="주 메뉴">{nav_links(path)}</nav><a class="header-call" href="{TEL}">전화 문의 ↗</a><button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-menu">메뉴</button></div><nav class="mobile-nav" id="mobile-menu" aria-label="모바일 메뉴" hidden>{nav_links(path)}<a href="/location">방문 안내</a><a href="/faq">자주 묻는 질문</a></nav></header>'
def footer():
    return f'''<section class="contact-band" aria-label="전화 문의"><div class="container contact-inner"><div><span class="eyebrow">YOUR EVENING STARTS HERE</span><h2>오늘의 저녁을 함께 준비합니다.</h2><p>방문 시간과 인원, 출발 위치를 알려주세요.</p></div><a class="contact-phone" href="{TEL}">{PHONE} <span aria-hidden="true">↗</span></a></div></section><footer class="site-footer"><div class="container"><div class="footer-main"><div>{brand()}<p>음악과 대화, 그리고 여유로운 강남의 밤.<br>공간부터 이용과 이동까지, 강남 퍼스트.</p></div><nav class="footer-nav" aria-label="사이트 안내"><strong>EXPLORE</strong><a href="/about">퍼스트 소개</a><a href="/spaces">공간 소개</a><a href="/guide">이용 시간·요금</a><a href="/blog">퍼스트 저널</a></nav><nav class="footer-nav" aria-label="방문 도움말"><strong>PLAN YOUR VISIT</strong><a href="/pickup">강남권 픽업 서비스</a><a href="/location">지역별 방문 안내</a><a href="/faq">자주 묻는 질문</a><a href="{TEL}">{PHONE}</a></nav></div><div class="footer-bottom"><span>© 2026 GANGNAM FIRST. ALL RIGHTS RESERVED.</span><span>GANGNAM, SEOUL · 성인 대상 이용 안내</span></div></div></footer><div class="mobile-dock" aria-label="빠른 문의"><a href="/pickup">강남권 픽업 안내</a><a class="dock-call" href="{TEL}">전화 문의 <span aria-hidden="true">↗</span></a></div>'''
def breadcrumb(label,article=False):
    middle='<span aria-hidden="true">/</span><a href="/blog">블로그</a>' if article else ''
    return f'<nav class="breadcrumb" aria-label="현재 위치"><a href="/full1">HOME</a>{middle}<span aria-hidden="true">/</span><span aria-current="page">{esc(label)}</span></nav>'
def heading(label,title,intro,meta=''):
    return f'<div class="page-heading"><span class="eyebrow">{label}</span><h1>{title}</h1><p>{intro}</p>{meta}</div>'
def sidebar(items):
    return '<aside class="sidebar" aria-label="이 페이지의 내용"><span class="sidebar-label">ON THIS PAGE</span>'+''.join(f'<a href="#{anchor}">{label}</a>' for anchor,label in items)+'</aside>'
def cards(posts, thumbnail=None):
    items = []
    for post in posts:
        media = ''
        if thumbnail:
            name, alt = post[thumbnail]
            columns = '33vw' if thumbnail == 'home_thumb' else '50vw'
            maximum = '412px' if thumbnail == 'home_thumb' else '605px'
            sizes = f'(max-width:680px) calc(100vw - 40px), (max-width:1376px) {columns}, {maximum}'
            media = f'<img class="journal-thumb" src="/assets/{name}-840.webp" srcset="/assets/{name}-480.webp 480w, /assets/{name}-840.webp 840w" sizes="{sizes}" width="840" height="472" loading="lazy" decoding="async" alt="{esc(alt)}">'
        if thumbnail == 'home_thumb' and post['slug'] == 'price-check':
            items.append(f'''<article class="journal-card" data-category="이용 가이드" style="min-width:0;max-height:none;height:auto"><a href="/blog/price-check" style="display:contents">{media}</a><div class="journal-copy"><span class="category">이용 가이드</span><h3><a href="/blog/price-check" style="color:inherit;text-decoration:none">{esc(post['title'])}</a></h3><p style="display:block;max-height:none;height:auto;overflow:visible;white-space:normal;line-height:1.65">{esc(post['intro'])} 가격표를 읽은 뒤 <a href="https://gangnam-ten5.com/" style="color:inherit;text-decoration:underline;text-underline-offset:.22em;font-weight:600">강남 쩜오</a>와 비교할 때는 인원당 금액과 전체 금액을 구분하세요.</p><a href="/blog/price-check" style="color:inherit;text-decoration:none"><span class="read-more">{post['minutes']} MIN READ <span aria-hidden="true">↗</span></span></a></div></article>''')
            continue
        items.append(f'''<a class="journal-card" href="/blog/{post['slug']}" data-category="{esc(post['category'])}">{media}<div class="journal-copy"><span class="category">{esc(post['category'])}</span><h3>{esc(post['title'])}</h3><p>{esc(post['intro'])}</p><span class="read-more">{post['minutes']} MIN READ <span aria-hidden="true">↗</span></span></div></a>''')
    return ''.join(items)

def write_page(path,title,description,body,label,image=None,post=None,indexed=True):
    schema=[{'@context':'https://schema.org','@type':'WebSite','@id':ORIGIN+'/#website','name':'강남 퍼스트','url':ORIGIN+'/full1','inLanguage':'ko-KR'},{'@context':'https://schema.org','@type':'WebPage','name':title,'description':description,'url':ORIGIN+path,'inLanguage':'ko-KR','isPartOf':{'@id':ORIGIN+'/#website'}}]
    if path!='/full1':
        crumbs=[{'@type':'ListItem','position':1,'name':'홈','item':ORIGIN+'/full1'}]
        if post: crumbs.append({'@type':'ListItem','position':2,'name':'블로그','item':ORIGIN+'/blog'})
        crumbs.append({'@type':'ListItem','position':len(crumbs)+1,'name':label,'item':ORIGIN+path})
        schema.append({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':crumbs})
    if post:
        article={'@context':'https://schema.org','@type':'BlogPosting','headline':post['title'],'description':description,'datePublished':DATE+'T00:00:00+09:00','dateModified':VISUAL_UPDATE+'T00:00:00+09:00','inLanguage':'ko-KR','mainEntityOfPage':ORIGIN+path,'author':{'@type':'Organization','name':'강남 퍼스트','url':ORIGIN+'/about'}}
        if image: article['image']=ORIGIN+f'/assets/{image}-1672.webp'
        schema.append(article)
    og_image=f'<meta property="og:image" content="{ORIGIN}/assets/{image}-1672.webp"><meta property="og:image:width" content="1672"><meta property="og:image:height" content="941">' if image else ''
    robots='<meta name="robots" content="noindex,follow">' if not indexed else '<meta name="robots" content="index,follow,max-image-preview:large">'
    schema_json=json.dumps(schema,ensure_ascii=False).replace('</','<\\/')
    kind='article' if post else 'website'
    page=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{esc(title)}</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{ORIGIN}{path}">{robots}<meta name="theme-color" content="#101311"><meta property="og:locale" content="ko_KR"><meta property="og:type" content="{kind}"><meta property="og:site_name" content="강남 퍼스트"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{ORIGIN}{path}">{og_image}<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/site.css?v={CSS}"><script src="/assets/site.js?v={JS}" defer></script><script type="application/ld+json">{schema_json}</script></head><body>{header(path)}<main id="main">{body}</main>{footer()}</body></html>'''
    filename='index.html' if path=='/full1' else path.lstrip('/')+'/index.html'
    if not indexed: filename='404.html'
    output=PUBLIC/filename
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(page,encoding='utf-8')
    if indexed:
        ROUTES[path] = filename
        images = ImageCollector()
        images.feed(body)
        PAGE_IMAGES[path] = images.paths

home=f'''<section class="home-hero">{photo('lounge-amber','앰버빛 샹들리에와 보랏빛 조명, 가죽 소파가 어우러진 프라이빗 라운지','hero-photo',True)}<div class="container"><div class="hero-copy"><span class="eyebrow">GANGNAM FIRST · PRIVATE LOUNGE</span><h1>강남풀싸롱,<br><em>강남 퍼스트.</em></h1><div class="signature">An evening, beautifully yours.</div><p>강남풀싸롱 강남 퍼스트의 공간과 이용 정보를 만나보세요. 모임에 맞는 룸 분위기부터 시간대별 요금, 역삼·선릉 방문 동선까지 안내합니다.</p><div class="button-row">{button('/spaces','공간 둘러보기')}{button('/guide','이용 안내',True)}</div></div></div><span class="hero-footnote">SEOUL, GANGNAM / THE FIRST MOMENT</span></section>
<div class="quickbar"><div class="container quickbar-inner"><div class="quick-label">Make it your evening.</div><a href="/spaces"><span class="num">01</span><span><b>프라이빗 공간</b><small>음악과 대화를 위한 분위기</small></span></a><a href="/guide"><span class="num">02</span><span><b>이용 안내</b><small>시간·요금·예약 한눈에</small></span></a><a href="/pickup"><span class="num">03</span><span><b>강남권 픽업</b><small>출발 위치에 맞춘 이동 문의</small></span></a></div></div>
<section class="section container"><div class="split-heading"><div><span class="eyebrow">THE FIRST EXPERIENCE</span><h2>강남풀싸롱 이용 전,<br>세 가지를 확인하세요.</h2></div><p>강남야구장이나 강남매직미러룸을 알아보고 계신가요? 강남 퍼스트의 공간, 시간과 요금, 방문 동선을 순서대로 확인하세요. 필요한 시설과 이용 범위는 날짜와 인원에 맞춰 안내합니다.</p></div><div class="intro-grid"><article class="intro-item"><span class="number">01</span><h3>강남매직미러룸 공간 안내</h3><p>강남매직미러룸을 찾을 때는 룸의 이름과 함께 좌석, 조명, 음향을 살펴보세요. 에메랄드와 루비 색감의 공간을 보고 원하는 분위기를 문의하실 수 있습니다.</p>{text_link('/spaces','공간 소개')}</article><article class="intro-item"><span class="number">02</span><h3>강남야구장 시간과 요금</h3><p>강남야구장 이용 정보를 비교할 때 필요한 기본 시간, 입장 시간대별 요금, 포함 항목을 정리했습니다. 강남 퍼스트의 안내표를 기준으로 인원에 맞는 조건을 확인하세요.</p>{text_link('/guide','이용 시간과 요금')}</article><article class="intro-item"><span class="number">03</span><h3>선릉·역삼 방문과 픽업</h3><p>강남역·역삼·선릉·삼성 등 강남권 픽업을 문의할 수 있습니다. 출발 위치와 희망 시간을 함께 알려주세요.</p>{text_link('/pickup','픽업 서비스')}</article></div></section>
<section class="feature-band"><div class="container feature-inner">{photo('gangnam-night-traffic','강남대로의 빌딩 사이로 버스와 자동차 불빛이 길게 이어지는 야경','pickup-panorama')}<div><span class="eyebrow">YOUR WAY TO FIRST</span><h2>선릉풀싸롱·역삼풀싸롱<br>방문과 픽업 안내</h2><p>선릉풀싸롱이나 역삼풀싸롱을 알아보고 계시다면 출발 위치와 방문 시간을 먼저 정리해 보세요. 강남 퍼스트 방문 픽업은 정확한 출발지와 인원, 당일 배차 상황에 따라 가능 여부와 만남 장소를 안내합니다.</p><div class="pickup-regions"><span>강남역</span><span>역삼</span><span>선릉·삼성</span><span>논현·청담</span></div><div class="button-row">{button('/pickup','강남권 픽업 자세히 보기',True)}</div></div></div></section>
<section class="section container rule"><div class="split-heading"><div><span class="eyebrow">PLAN YOUR VISIT</span><h2>가격과 공간,<br>같은 조건으로 비교하세요.</h2></div><p>강남풀싸롱을 처음 알아볼 때는 원하는 분위기와 이용 시간을 먼저 정하면 문의가 간단해집니다. 이름이나 사진만으로 고르기보다 인원, 포함 항목, 최종 금액을 함께 확인하세요.</p></div><div class="intro-grid"><article class="intro-item"><span class="number">01</span><h3>기본 시간과 인원별 금액</h3><p>강남 퍼스트의 기존 기본 안내는 100분입니다. 저녁 8시 이전에는 1인 방문 40만 원, 2인 방문은 1인당 37만 원이며, 이후에는 각각 45만 원과 40만 원입니다. 적용 시각과 추가 주문·연장 조건은 예약 때 확인하세요.</p>{text_link('/guide','강남야구장 이용 시간·요금')}</article><article class="intro-item"><span class="number">02</span><h3>룸 분위기와 필요한 시설</h3><p>음악을 즐기는 자리인지, 대화가 중심인 모임인지 알려주세요. 강남매직미러룸 공간 안내에서 색감과 좌석 분위기를 살펴보고, 원하는 룸과 음향 시설의 이용 가능 여부를 확인할 수 있습니다.</p>{text_link('/spaces','룸 구성과 공간 살펴보기')}</article><article class="intro-item"><span class="number">03</span><h3>주소와 입구는 출발 전에</h3><p>선릉풀싸롱 방문 정보를 찾는 분은 선릉역 출구와 만남 장소를, 역삼풀싸롱을 찾는 분은 출발 건물과 큰길 방향을 정리해 주세요. 실제 방문 주소와 주차 조건은 예약 안내를 기준으로 확인합니다.</p>{text_link('/location','선릉·역삼 위치와 방문 안내')}</article></div></section>
<section class="section container"><div class="section-head"><div><span class="eyebrow">THE FIRST JOURNAL</span><h2>강남풀싸롱 방문 준비 가이드</h2></div>{text_link('/blog','모든 글 보기')}</div><div class="journal-grid">{cards(POSTS, 'home_thumb')}</div></section>'''
write_page('/full1','강남풀싸롱 강남 퍼스트 | 야구장·매직미러룸 이용 안내','강남풀싸롱 강남 퍼스트의 공간·요금·예약 안내. 강남야구장과 강남매직미러룸을 알아보는 분을 위해 기본 이용 시간, 포함 항목, 선릉·역삼 방문과 픽업 정보를 정리했습니다.',home,'홈','lounge-amber')

about=f'''<div class="container">{breadcrumb('퍼스트 소개')}{heading('ABOUT GANGNAM FIRST','강남풀싸롱 강남 퍼스트,<br>공간과 이용 안내','강남풀싸롱 강남 퍼스트를 알아보는 분을 위한 소개입니다. 공간의 분위기, 이용 조건, 방문 동선을 함께 확인하고 모임에 맞는 시간을 준비하세요.')}{photo('bar-bottles-and-pendants','둥근 펜던트 조명 아래 나무 선반과 술병이 놓인 바','entry-photo',True)}<div class="body-grid">{sidebar([('philosophy','퍼스트의 생각'),('atmosphere','공간과 분위기'),('before','방문 전 안내')])}<div class="prose"><h2 id="philosophy">강남풀싸롱에서 모임을 준비하는 기준</h2><p>좋은 모임은 거창한 계획보다 서로가 편안하게 머무를 수 있는 분위기에서 시작됩니다. 식사를 마친 뒤 이어지는 대화, 오랜만에 만난 친구들과 즐기는 음악, 하루를 마무리하는 여유로운 시간. 강남풀싸롱 강남 퍼스트는 그 저녁의 목적에 맞춰 공간과 이용 정보를 안내합니다.</p><p>처음 방문하는 곳에서는 이용 방식이나 이동 동선이 낯설 수 있습니다. 공간의 분위기를 살펴보고, 이용 시간을 이해하고, 일행과 만날 위치를 정하는 과정이 자연스럽게 이어지도록 안내를 나누어 준비했습니다. 궁금한 사항은 방문 전 전화로 확인하실 수 있습니다.</p><h2 id="atmosphere">빛과 색감으로 만나는 라운지</h2><p>앰버빛 조명과 깊은 색감, 소파와 테이블이 이루는 구성을 통해 프라이빗한 공간의 분위기를 소개합니다. 차분한 대화가 중심인 모임인지, 노래와 음악을 함께 즐기려는 자리인지에 따라 원하는 분위기를 알려주세요.</p><p>구체적인 룸 배정과 시설 이용 가능 여부는 방문 날짜, 시간대, 인원에 맞춰 확인합니다. 사진을 통해 선호하는 색감이나 좌석의 느낌을 정리해 오시면 예약 문의 때 원하는 조건을 설명하기 편합니다.</p>{text_link('/spaces','공간의 분위기 살펴보기')}<h2 id="before">알아두면 더 편안한 방문</h2><p>이용 안내에서는 기존 기본 시간과 시간대별 요금, 포함 항목을 정리했습니다. 픽업 페이지에서는 강남권 출발 위치와 탑승 인원을 전달하는 방법을, 블로그에서는 첫 방문과 모임 준비에 도움이 되는 내용을 읽을 수 있습니다.</p><p>강남야구장·강남매직미러룸 등 여러 명칭을 보고 방문 정보를 찾고 계시더라도 이름만으로 구체적인 구성이나 이용 조건을 판단하기는 어렵습니다. 이 사이트에서는 공간, 음악, 모임, 이동에 관한 안내를 제공하며 실제 필요한 시설과 이용 범위는 방문 전에 확인하실 수 있습니다.</p><div class="button-row">{button('/guide','이용 안내')}{button('/blog','퍼스트 저널',True)}</div></div></div></div>'''
write_page('/about','강남풀싸롱 강남 퍼스트 소개 | 공간과 방문 안내','강남풀싸롱 강남 퍼스트 소개. 모임에 맞는 공간과 분위기, 강남야구장·강남매직미러룸 이용 전 확인할 사항, 예약과 이동 안내를 살펴보세요.',about,'퍼스트 소개','bar-bottles-and-pendants')

spaces=f'''<div class="container">{breadcrumb('공간 소개')}{heading('SPACES & ATMOSPHERE','강남매직미러룸,<br>공간과 분위기 살펴보기','강남매직미러룸을 알아보는 분을 위한 강남 퍼스트 공간 안내입니다. 에메랄드와 루비 색감, 좌석과 조명 분위기를 살펴보고 모임에 필요한 시설을 문의하세요.')}<section aria-label="공간의 분위기"><article class="room-row"><div class="room-photo">{photo('lounge-emerald','에메랄드 벨벳 소파와 청록빛 조명이 어우러진 노래방 라운지',eager=True)}</div><div><span class="eyebrow">01 / THE EMERALD MOOD</span><h2>Emerald.</h2><h3>매직미러룸을 고를 때 보는 조명과 좌석</h3><p>에메랄드빛 소파와 청록색 조명, 검은 대리석의 대비가 만드는 차분한 무드. 음악과 함께 편안한 대화를 나누고 싶은 저녁에 어울리는 분위기입니다.</p><p>일행끼리 마주 볼 수 있는 좌석이나 원하는 음량처럼 모임에 필요한 조건을 알려주세요. 인원과 방문 시간에 맞는 공간을 문의하실 수 있습니다.</p><div class="room-properties"><span>DEEP GREEN</span><span>SOFT LIGHT</span><span>PRIVATE MOOD</span></div></div></article><article class="room-row"><div class="room-photo">{photo('lounge-ruby','루비색 소파와 금빛 샹들리에, 노래방 화면이 놓인 프라이빗 공간')}</div><div><span class="eyebrow">02 / THE RUBY MOOD</span><h2>Ruby.</h2><h3>함께하는 순간을 더 선명하게.</h3><p>풍성한 루비색과 금빛 조명이 어우러진 따뜻한 인상. 친구들과의 모임이나 식사 후 음악을 즐기는 시간에 어울리는 공간의 표정을 담았습니다.</p><p>오랜만에 모인 일행과 노래를 즐기고 싶다면 모임의 성격을 함께 말씀해 주세요. 실제 룸 배정과 이용 가능한 시설은 예약 단계에서 안내합니다.</p><div class="room-properties"><span>RICH RUBY</span><span>WARM GOLD</span><span>MUSIC & CONVERSATION</span></div></div></article></section><div class="rule section"><div class="split-heading"><div><span class="eyebrow">FIND YOUR ATMOSPHERE</span><h2>강남매직미러룸,<br>어떤 공간이 필요한가요?</h2></div><div><p>강남매직미러룸을 고를 때는 모임 인원과 이용 목적을 먼저 정해 보세요. 대화가 중심인 자리인지, 음악을 즐기는 모임인지 알려주시면 필요한 좌석과 시간대를 함께 확인하실 수 있습니다. 강남풀싸롱 이용 시간과 요금은 별도 안내에서 살펴보세요.</p><div class="button-row">{button('/guide','시간과 요금 확인')}{button(TEL,'공간 문의',True)}</div></div></div></div></div>'''
write_page('/spaces','강남매직미러룸 공간 안내 | 강남 퍼스트 룸 분위기','강남매직미러룸을 알아보는 분을 위한 공간 안내. 에메랄드·루비 색감의 룸, 조명과 좌석 분위기를 살펴보고 인원에 맞는 시설과 이용 가능 여부를 문의하세요.',spaces,'공간 소개','lounge-emerald')

table='''<table class="price-table"><caption>기존 기본 이용 안내 · 1인 기준 · 단위: 원</caption><thead><tr><th scope="col">입장 시간대</th><th scope="col">1인 방문</th><th scope="col">2인 방문<br>1인당</th></tr></thead><tbody><tr><th scope="row">저녁 8시 이전</th><td>400,000</td><td>370,000</td></tr><tr><th scope="row">저녁 8시 이후</th><td>450,000</td><td>400,000</td></tr></tbody></table>'''
guide=f'''<div class="container">{breadcrumb('이용 안내')}{heading('VISIT & PRICING','강남야구장 이용 안내,<br>시간과 요금을 한눈에','강남야구장·강남풀싸롱 이용을 준비하는 분을 위한 강남 퍼스트 안내입니다. 기본 시간과 인원별 요금, 포함 항목을 확인하고 방문 날짜에 맞는 최종 조건을 문의하세요.')}<div class="body-grid rule">{sidebar([('time','기본 이용 시간'),('price','시간대별 요금'),('included','포함 항목'),('reservation','예약 순서')])}<div class="prose"><h2 id="time">강남야구장 기본 이용 시간 안내</h2><p>강남야구장 이용 시간을 비교하실 때 참고할 강남 퍼스트의 기존 기본 안내는 1시간과 40분을 합친 100분입니다. 예약 시각과 실제 이용 시작 시각을 나누어 확인하고, 대기나 이동에 필요한 시간은 일정에 따로 반영해 주세요. 일행이 늦게 합류하거나 먼저 귀가해야 하는 경우에도 해당 상황을 함께 알려주시면 됩니다.</p><p>모임을 연장하고 싶다면 당일 가능 여부와 추가 금액을 먼저 확인하세요. 다음 예약이나 현장 상황에 따라 달라질 수 있으므로, 연장을 전제로 뒤의 일정을 확정하기보다는 필요한 이용 시간을 예약 단계에서 말씀해 주세요.</p><h2 id="price">강남풀싸롱 요금, 시간대와 인원으로 확인하세요</h2>{table}<p class="small-text">2인 방문 금액은 두 사람의 합계가 아닌 1인당 금액입니다. 3인 이상, 추가 주문, 연장 등은 별도 문의해 주세요.</p><p>두 분이 저녁 8시 이전에 방문하면 표 기준 기본 합계는 74만 원, 이후에는 80만 원입니다. 도착이 늦어질 수 있다면 요금의 적용 시각을 확인해 주세요. 예약 시간과 실제 입장 시간 중 어떤 기준이 적용되는지 안내받는 것이 정확합니다.</p><div class="note"><p>강남풀싸롱 요금은 방문 날짜·도착 시각·인원을 기준으로 최종 총액을 확인해 주세요. 예약금, 취소 및 일정 변경 조건도 예약을 확정하기 전에 함께 안내받으실 수 있습니다.</p></div><h2 id="included">기본 제공과 별도 주문을 구분합니다.</h2><p>기존 기본 안내에는 맥주, 음료, 스낵이 포함됩니다. 위스키 등 별도 주류나 추가 메뉴를 생각하고 있다면 주문 전에 종류와 제공 범위, 가격을 확인해 주세요. 음주를 하지 않는 일행이 있으면 이용 가능한 음료를 함께 문의하실 수 있습니다.</p><p>일행끼리 비용을 나눌 예정이라면 기본 이용과 추가 주문을 나누어 정리해 두면 편합니다. 안내되지 않은 특정 브랜드나 수량을 임의로 가정하지 말고, 실제 준비되는 구성을 예약 문의에서 확인해 주세요.</p><h2 id="reservation">강남야구장 예약 전 준비 순서</h2><ol><li><strong>날짜·시각·인원 전달.</strong> 확정 인원과 합류 예정 인원을 나누어 말씀해 주세요.</li><li><strong>이용 조건 확인.</strong> 기본 이용 시간, 포함 메뉴, 별도 주문과 최종 금액을 확인합니다.</li><li><strong>방문 동선 정리.</strong> 확정 주소와 입구를 안내받고, 픽업이 필요하면 출발 위치를 알려주세요.</li><li><strong>변경 사항 연락.</strong> 도착 시각이나 인원이 달라지면 이동 전에 다시 확인합니다.</li></ol><div class="button-row">{button(TEL,'전화로 이용 문의')}{button('/blog/price-check','요금표 읽는 방법',True)}</div></div></div></div>'''
write_page('/guide','강남야구장 이용 안내 | 강남풀싸롱 시간·요금·예약','강남야구장·강남풀싸롱 이용 전 확인할 강남 퍼스트 안내. 기본 100분, 저녁 8시 전후 인원별 요금, 맥주·음료·스낵 포함 항목과 추가 주문·예약 조건을 살펴보세요.',guide,'이용 안내')

pickup=f'''<div class="container">{breadcrumb('강남권 픽업')}{heading('GANGNAM AREA PICKUP','역삼풀싸롱 방문,<br>강남권 픽업 안내','역삼풀싸롱·선릉풀싸롱 방문을 준비하며 강남 퍼스트 픽업을 문의하는 분을 위한 안내입니다. 출발 위치와 탑승 인원, 희망 시각에 맞춰 가능 여부와 만날 장소를 확인하세요.')}<figure class="wide-photo">{photo('luxury-sedan','금빛 조명이 켜진 건물 앞에 놓인 검은색 고급 세단',eager=True)}</figure><section class="section"><span class="eyebrow">THREE SIMPLE STEPS</span><h2>역삼풀싸롱 방문 픽업 문의 순서</h2><div class="steps"><div class="step"><h3>출발 위치를 알려주세요</h3><p>역 출구, 건물 이름 또는 현재 머무는 장소를 알려주세요. 위치가 나뉘어 있다면 일행이 함께 만날 지점을 먼저 정합니다.</p></div><div class="step"><h3>인원과 시간을 맞춥니다</h3><p>실제 탑승 인원과 출발 가능한 시각을 말씀해 주세요. 방문 인원과 픽업 인원이 다르면 각각 구분해 주세요.</p></div><div class="step"><h3>안내받은 위치에서 만납니다</h3><p>배차 가능 여부와 비용 조건을 확인한 뒤 약속한 위치로 이동하세요. 장소나 시간이 바뀌면 먼저 연락해 주세요.</p></div></div></section><div class="body-grid rule">{sidebar([('areas','픽업 문의 지역'),('meeting','만남 장소 안내'),('conditions','배차와 비용'),('message','문의 예시')])}<div class="prose"><h2 id="areas">선릉풀싸롱 방문도 출발 위치부터 확인하세요</h2><p>강남역·역삼·선릉·삼성·논현·청담 등 강남권에서 출발하신다면 정확한 위치를 알려주세요. 같은 지역 안에서도 출발지와 이동 시각에 따라 배차 상황이 달라질 수 있습니다. 지역 이름만 말씀하시기보다 확인 가능한 건물이나 출구를 함께 전하면 편합니다.</p><p>역삼풀싸롱 방문을 앞두고 식당이나 사무실에서 출발한다면 건물 이름과 입구를 함께 알려주세요. 일행과 다른 약속을 마친 뒤에도 픽업 가능 여부를 문의할 수 있습니다. 여러 명이 다른 장소에 있다면 한곳으로 모일지, 일부는 직접 방문할지를 먼저 정리해 주세요.</p><h2 id="meeting">찾기 쉬운 지점에서 안전하게 만납니다.</h2><p>큰 도로를 사이에 둔 반대편이나 입구가 여러 개인 건물에서는 대기 위치가 엇갈리기 쉽습니다. 건물 이름과 어느 쪽 입구인지 함께 확인하세요. 정차 가능한 위치는 현장 안내에 따라 정하고, 차량 진행 방향에 맞는 장소에서 기다려 주세요.</p><h2 id="conditions">배차와 비용은 사전 확인이 필요합니다.</h2><p>선릉풀싸롱 방문을 위해 픽업을 문의하는 경우에도 출발지, 시간대, 인원과 당일 차량 상황을 기준으로 안내합니다. 차량 종류와 이동 범위, 비용 유무는 예약 때 확인하신 뒤 일정을 확정해 주세요. 큰 짐이 있거나 별도 안내가 필요한 상황도 미리 말씀하시면 됩니다.</p><p>귀가 차량이나 다른 장소로의 이동은 방문 픽업과 구분해 문의하세요. 실제 배차와 탑승 조건은 예약 상황에 맞춰 안내합니다.</p><h2 id="message">이렇게 문의해 주세요.</h2><div class="note"><p>“오늘 저녁 7시 30분쯤 역삼역 인근에서 두 명이 출발합니다. 픽업이 가능한지, 어디에서 만나면 되는지 안내 부탁드립니다.”</p></div><p>출발지나 인원, 시간이 달라지면 변경 사항을 한 번에 정리해 연락해 주세요. 개인 위치 정보는 공개 게시글 대신 전화 문의로 전달하실 수 있습니다.</p><div class="button-row">{button(TEL,'픽업 가능 여부 문의')}{button('/blog/pickup-checklist','출발 전 체크리스트',True)}</div></div></div></div>'''
write_page('/pickup','역삼풀싸롱 방문 픽업 | 선릉·강남권 이동 안내','역삼풀싸롱·선릉풀싸롱 방문을 준비하는 분을 위한 강남 퍼스트 픽업 안내. 출발지, 탑승 인원, 배차 가능 여부, 만남 위치와 비용 조건을 확인하세요.',pickup,'강남권 픽업','luxury-sedan')

location=f'''<div class="container">{breadcrumb('방문 안내')}{heading('IN THE HEART OF GANGNAM','선릉풀싸롱·역삼풀싸롱<br>방문 동선 안내','선릉풀싸롱이나 역삼풀싸롱을 찾는 분을 위한 강남 퍼스트 방문 안내입니다. 역 출구와 건물 입구, 일행의 출발 위치를 정리하고 실제 방문 주소와 픽업 조건을 확인하세요.')}<figure class="wide-photo">{photo('gangnam-boulevard','빌딩과 상점 불빛, 차량 행렬이 이어지는 강남 대로의 야경',eager=True)}</figure><div class="body-grid">{sidebar([('gangnam','강남역·논현'),('yeoksam','역삼·선릉'),('samsung','삼성·청담'),('direct','직접 방문·주차')])}<div class="prose"><h2 id="gangnam">강남역·논현에서 출발한다면</h2><p>같은 역 주변에서 만나더라도 출구와 큰길 방향에 따라 일행의 위치가 나뉠 수 있습니다. “역 근처”보다 출구 번호나 건물 이름 하나를 기준으로 정해 주세요. 함께 이동할 분들의 도착 시간을 모아 전달하면 방문 시각을 맞추기 쉽습니다.</p><p>픽업을 이용하려면 정차 가능한 만남 지점을 별도로 안내받으세요. 쇼핑이나 식사 후 출발할 때는 실제로 건물 밖에 나올 수 있는 시각을 기준으로 문의하시면 됩니다.</p><h2 id="yeoksam">역삼풀싸롱 방문 전 만남 장소 정하기</h2><p>역삼풀싸롱 방문을 위해 회사나 식당에서 출발하는 경우 건물의 큰길 쪽 입구를 확인해 주세요. 테헤란로 맞은편으로 건너가야 하는 일행이 있는지, 모두 같은 방향에서 합류하는지 먼저 맞추면 편합니다. 선릉에서 서로 다른 교통편으로 오는 경우에도 출구 하나를 지정해 두는 편이 좋습니다.</p><h3>선릉풀싸롱 방문은 출구와 도착 시각부터</h3><p>선릉풀싸롱을 알아보는 일행의 도착 시각 차이가 크다면 모두 함께 출발할지, 늦게 오는 분은 직접 방문할지 정리하세요. 먼저 도착한 분의 대기와 입장 순서는 예약 문의에서 확인하실 수 있습니다.</p><h2 id="samsung">삼성·청담에서 이어지는 저녁</h2><p>큰 건물이나 복합시설은 출입구가 여러 곳인 경우가 많습니다. 현재 머무는 상호와 가까운 입구, 도로 방향을 함께 알려주시면 이동 지점을 확인하기 쉽습니다. 특정 지역에서 정해진 시간 안에 도착한다고 단정하기보다는 도로 상황을 반영한 예상 시간을 공유해 주세요.</p><p>다른 강남권 지역에서도 출발 위치를 알려 픽업 가능 여부를 문의할 수 있습니다. 배차 범위와 비용은 정확한 위치·인원·시각을 기준으로 확인합니다.</p><h2 id="direct">선릉풀싸롱 방문 주소와 주차 확인</h2><p>확정된 방문 주소와 건물 입구는 예약 시 안내받아 주세요. 지도에 나타난 비슷한 상호를 임의로 선택하기보다 전달받은 주소를 확인해 이동하는 것이 정확합니다. 택시를 이용하는 일행에게도 같은 주소와 예약자 이름을 전달해 주세요.</p><p>차량을 가져오신다면 주차 가능 여부와 비용, 입차 위치를 미리 문의하세요. 음주 예정이 있다면 귀가 교통편도 함께 준비해 주세요.</p><div class="button-row">{button('/pickup','픽업 안내 보기')}{button(TEL,'방문 위치 문의',True)}</div></div></div></div>'''
write_page('/location','선릉풀싸롱·역삼풀싸롱 방문 안내 | 강남 퍼스트','선릉풀싸롱·역삼풀싸롱 방문 전 확인할 강남 퍼스트 이동 안내. 역 출구와 건물 입구, 픽업 만남 위치, 확정 주소와 주차 조건을 살펴보세요.',location,'방문 안내','gangnam-boulevard')

faq_sections=''.join('<section class="faq-group" id="faq-'+str(i)+'"><h2>'+esc(group)+'</h2>'+''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q,a in entries)+'</section>' for i,(group,entries) in enumerate(FAQ))
faq=f'''<div class="container">{breadcrumb('자주 묻는 질문')}{heading('QUESTIONS, ANSWERED','강남풀싸롱 예약,<br>방문 전 궁금한 것들','강남풀싸롱 예약부터 강남야구장 이용 시간·요금, 강남매직미러룸 공간 문의까지 자주 묻는 질문을 모았습니다. 개별 일정에 따른 조건은 전화로 확인해 주세요.')}<div class="body-grid rule">{sidebar([(f'faq-{i}',group) for i,(group,_) in enumerate(FAQ)])}<div>{faq_sections}{text_link('/guide','이용 시간과 요금 다시 보기')}</div></div></div>'''
write_page('/faq','강남풀싸롱 예약 FAQ | 시간·요금·픽업 질문','강남풀싸롱 강남 퍼스트의 예약 FAQ. 강남야구장 이용 시간과 인원별 요금, 룸 문의, 선릉·역삼 픽업과 방문 주소에 관한 질문을 확인하세요.',faq,'자주 묻는 질문')

blog=f'''<div class="container">{breadcrumb('퍼스트 저널')}{heading('THE FIRST JOURNAL','강남풀싸롱 이용 가이드,<br>방문 전에 읽는 이야기','강남풀싸롱 첫 방문과 요금 확인, 강남야구장 모임 준비, 매직미러룸 공간 선택을 안내합니다. 선릉·역삼 이동과 픽업까지 글의 주제에 맞춰 필요한 정보를 읽어보세요.')}<h2>강남풀싸롱 예약·공간·이동 이야기</h2><div class="blog-filter" role="group" aria-label="글 주제 선택"><button class="filter-button" data-filter="all" aria-pressed="true">전체 글</button><button class="filter-button" data-filter="이용 가이드" aria-pressed="false">이용 가이드</button><button class="filter-button" data-filter="픽업 가이드" aria-pressed="false">픽업 가이드</button><button class="filter-button" data-filter="강남 이야기" aria-pressed="false">강남 이야기</button></div><p id="filter-status" class="small-text" role="status" aria-live="polite">{len(POSTS)}개의 글을 표시합니다.</p><div class="journal-list">{cards(POSTS, 'list_thumb')}</div></div>'''
write_page('/blog','강남풀싸롱 이용 가이드 | 야구장·매직미러룸 방문 준비','강남풀싸롱 첫 방문, 강남야구장 모임과 요금, 강남매직미러룸 공간 선택을 위한 블로그. 선릉·역삼 동선과 강남권 픽업 준비도 함께 확인하세요.',blog,'퍼스트 저널')

for post in POSTS:
    path='/blog/'+post['slug']
    photo_html=f'<figure class="wide-photo">{photo(post["image"],post["alt"],eager=True)}</figure>'
    def paragraphs_html(i, paragraphs):
        items = [f'<p>{esc(p)}</p>' for p in paragraphs]
        if post['slug'] == 'price-check' and i == 1:
            items.insert(1, '<p>같은 날 두 명이 갈 곳을 찾고 있다면 <a href="https://gangnam-ten5.com/" style="color:inherit;text-decoration:underline;text-underline-offset:.22em;font-weight:600">강남쩜오</a>의 이용 방식도 살펴보세요. 퍼스트 가격표의 시간대 구분을 그대로 적용하지 말고, 각 장소에 같은 입장 시각과 종료 시각을 알려 주세요. 그래야 기본 요금과 연장 비용을 합친 금액을 비교할 수 있습니다.</p>')
        return ''.join(items)
    sections=''.join(f'<h2 id="section-{i}">{esc(title)}</h2>'+paragraphs_html(i, paragraphs) for i,(title,paragraphs) in enumerate(post['sections']))
    link_html=''.join(button(url,label,True) for url,label in post['links'])
    related=[p for p in POSTS if p is not post][:3]
    article_meta=f'<div class="article-meta">{post["category"]} &nbsp; / &nbsp; 2026.11.18 &nbsp; / &nbsp; {post["minutes"]} MIN READ</div>'
    body=f'''<article class="container">{breadcrumb(post['title'],True)}{heading(post['label'],esc(post['title']),esc(post['intro']),article_meta)}{photo_html}<div class="article-layout">{sidebar([(f'section-{i}',title) for i,(title,_) in enumerate(post['sections'])])}<div class="prose">{sections}<div class="article-footer"><p>강남 퍼스트 · 방문을 준비하는 분들을 위한 안내</p><div class="button-row">{link_html}</div></div></div></article><section class="related"><div class="container"><span class="eyebrow">KEEP READING</span><h2>함께 읽으면 좋은 이야기</h2><div class="journal-grid">{cards(related)}</div></div></section>'''
    write_page(path,post['title']+' | 퍼스트 저널',post['description'],body,post['title'],post.get('image'),post)

not_found=f'<div class="container empty-state"><div class="serif">404</div><h1>페이지를 찾을 수 없습니다.</h1><p>주소를 확인하거나 아래 메뉴에서 다시 시작해 주세요.</p><div class="button-row" style="justify-content:center">{button("/full1","홈으로 이동")}{button("/blog","블로그 보기",True)}</div></div>'
write_page('/404','페이지를 찾을 수 없습니다 | 강남 퍼스트','요청하신 페이지를 찾을 수 없습니다. 강남 퍼스트 홈에서 공간과 이용 안내를 확인해 주세요.',not_found,'페이지 없음',indexed=False)
(PUBLIC/'routes.json').write_text(json.dumps(ROUTES,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
sitemap = ET.Element('urlset', {'xmlns': 'http://www.sitemaps.org/schemas/sitemap/0.9',
                                'xmlns:image': 'http://www.google.com/schemas/sitemap-image/1.1'})
for path, images in PAGE_IMAGES.items():
    url = ET.SubElement(sitemap, 'url')
    ET.SubElement(url, 'loc').text = ORIGIN + path
    ET.SubElement(url, 'lastmod').text = DATE if path in ('/spaces','/guide','/faq') else VISUAL_UPDATE
    for src in images:
        entry = ET.SubElement(url, 'image:image')
        ET.SubElement(entry, 'image:loc').text = ORIGIN + src
ET.indent(sitemap)
ET.ElementTree(sitemap).write(PUBLIC / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
(PUBLIC/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n',encoding='utf-8')
(PUBLIC/'assets/favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="13" fill="#101311"/><path d="M15 18h34v28H15z" fill="none" stroke="#d6be87"/><text x="32" y="40" fill="#d6be87" font-family="Georgia,serif" font-size="27" text-anchor="middle" letter-spacing="-3">GF</text></svg>',encoding='utf-8')
print(f'Built {len(ROUTES)} pages, 6 journal articles, sitemap, robots.txt.')
