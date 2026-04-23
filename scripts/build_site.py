#!/usr/bin/env python3
from __future__ import annotations

import html
import re
from pathlib import Path
from textwrap import dedent
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SITE = "https://www.shemed.co.uk"
START_URL = (
    "https://my.shemed.co.uk/weight-loss/setup"
    "?utm_source=homepage&utm_medium=internal_link&utm_campaign=shemed_launch"
)
SUPPORT_URL = "https://support.shemed.co.uk/"
CONTACT_URL = "https://support.shemed.co.uk/s/contact-us"
PRIVACY_URL = "https://my.shemed.co.uk/privacy"
TERMS_URL = "https://my.shemed.co.uk/terms"
COOKIES_URL = "https://my.shemed.co.uk/cookies"
MARKETING_TERMS = "/marketing-terms/"
BLOG_URL = "/blog/"
LOW_DOSE_URL = "/low-dose-programme/"
REFER_URL = "/refer-a-friend/"
WHATS_INCLUDED_URL = "/shemed-whats-included/"
TREATMENT_URL = "/treatment/"
ABOUT_URL = "/about/"
BLOOD_TEST_URL = "/blood-test/"
EXPERTS_URL = "/experts/"
SUPPORT_PAGE_URL = "/support/"


def fetch(url: str) -> str:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 SheMed rebuild crawler"})
    with urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8", errors="ignore")


def sitemap_urls() -> list[str]:
    xml = fetch(f"{SITE}/sitemap.xml")
    root = ET.fromstring(xml)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    return [loc.text.strip() for loc in root.findall("sm:url/sm:loc", ns)]


def local_path_for(url: str) -> Path:
    path = urlparse(url).path.strip("/")
    if not path:
        return ROOT / "index.html"
    return ROOT / path / "index.html"


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def rewrite_html(source: str) -> str:
    text = source
    text = re.sub(r"https://www\.shemed\.co\.uk/?", "/", text)
    text = text.replace('href="/" rel="canonical"', 'href="/" rel="canonical"')
    text = text.replace(
        "</head>",
        '\n<link rel="stylesheet" href="/assets/shemed-refresh.css"/>\n</head>',
    )
    text = text.replace(
        "</body>",
        '\n<script defer src="/assets/shemed-refresh.js"></script>\n</body>',
    )
    return text


def mirror_pages() -> list[str]:
    urls = sitemap_urls()
    for index, url in enumerate(urls, start=1):
        try:
            html_text = rewrite_html(fetch(url))
        except Exception as exc:
            print(f"Skipped {url}: {exc}", flush=True)
            continue
        out_path = local_path_for(url)
        ensure_parent(out_path)
        out_path.write_text(html_text, encoding="utf-8")
        if index % 25 == 0 or index == len(urls):
            print(f"Fetched {index}/{len(urls)}", flush=True)
    return urls


def page_shell(title: str, description: str, path: str, content: str, page_class: str = "") -> str:
    canonical = f"{SITE}{path.rstrip('/')}" if path != "/" else SITE
    body_class = f"refresh-page {page_class}".strip()
    return dedent(
        f"""\
        <!DOCTYPE html>
        <html lang="en">
        <head>
          <meta charset="utf-8"/>
          <meta name="viewport" content="width=device-width, initial-scale=1"/>
          <title>{html.escape(title)}</title>
          <meta name="description" content="{html.escape(description)}"/>
          <meta property="og:title" content="{html.escape(title)}"/>
          <meta property="og:description" content="{html.escape(description)}"/>
          <meta property="og:type" content="website"/>
          <meta property="og:image" content="https://cdn.prod.website-files.com/698eee4856986123574cec8a/699d9ee9a59741c6a3b0aa53_shemed-open-graph-image.png"/>
          <link rel="canonical" href="{canonical}"/>
          <link rel="preconnect" href="https://fonts.googleapis.com"/>
          <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
          <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&display=swap" rel="stylesheet"/>
          <link rel="shortcut icon" href="https://cdn.prod.website-files.com/698eee4856986123574cec8a/698ef0f0e00577cca8da08d4_shemed-favicon.png" type="image/x-icon"/>
          <link rel="apple-touch-icon" href="https://cdn.prod.website-files.com/698eee4856986123574cec8a/698ef0f4b8aaf6b9dd5f5cb4_she-med-webclip.png"/>
          <link rel="stylesheet" href="/assets/shemed-refresh.css"/>
        </head>
        <body class="{body_class}" data-page="{path}">
          {site_header()}
          <main id="main">
            {content}
          </main>
          {site_footer()}
          <script defer src="/assets/shemed-refresh.js"></script>
        </body>
        </html>
        """
    )


def nav_link(label: str, href: str) -> str:
    return f'<a class="site-nav__link" href="{href}">{label}</a>'


def site_header() -> str:
    return dedent(
        f"""\
        <header class="site-header">
          <a class="skip-link" href="#main">Skip to content</a>
          <div class="site-header__bar">
            <a class="site-logo" href="/" aria-label="SheMed home">
              <img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69933780a7a266d5d8ecfd60_shemed-logo-pink.webp" alt="SheMed brand name in bold pink text." width="160" height="48"/>
            </a>
            <nav class="site-nav" aria-label="Primary">
              <div class="site-nav__dropdown">
                <button class="site-nav__dropdown-toggle" type="button" aria-expanded="false" aria-haspopup="true">
                  <span>Treatments</span>
                  <span class="site-nav__chevron" aria-hidden="true">⌄</span>
                </button>
                <div class="site-nav__dropdown-menu">
                  <a class="site-nav__dropdown-link" href="{TREATMENT_URL}">Treatment options</a>
                  <a class="site-nav__dropdown-link" href="{WHATS_INCLUDED_URL}">What’s included</a>
                  <a class="site-nav__dropdown-link" href="{LOW_DOSE_URL}">Low Dose Programme</a>
                </div>
              </div>
              <div class="site-nav__dropdown">
                <button class="site-nav__dropdown-toggle" type="button" aria-expanded="false" aria-haspopup="true">
                  <span>Care</span>
                  <span class="site-nav__chevron" aria-hidden="true">⌄</span>
                </button>
                <div class="site-nav__dropdown-menu">
                  <a class="site-nav__dropdown-link" href="{BLOOD_TEST_URL}">Blood Test</a>
                  <a class="site-nav__dropdown-link" href="{EXPERTS_URL}">Experts</a>
                  <a class="site-nav__dropdown-link" href="{SUPPORT_PAGE_URL}">Support</a>
                </div>
              </div>
              {nav_link("About", ABOUT_URL)}
              {nav_link("Blog", BLOG_URL)}
              {nav_link("Refer a Friend", REFER_URL)}
            </nav>
            <div class="site-header__actions">
              <a class="button button--primary" href="{START_URL}">Start your journey</a>
            </div>
          </div>
        </header>
        """
    )


def site_footer() -> str:
    return dedent(
        f"""\
        <footer class="site-footer">
          <div class="site-footer__grid">
            <div>
              <img class="site-footer__logo" src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69933780a7a266d5d8ecfd60_shemed-logo-pink.webp" alt="SheMed brand name in bold pink text." width="150" height="44"/>
              <p class="site-footer__copy">
                Our Pharmacy Partner is <a href="https://pharmacy.emed.com" target="_blank" rel="noopener">eMed Healthcare UK, Limited</a> a GPhC-registered pharmacy
                (registration number <a href="https://www.pharmacyregulation.org/registers/pharmacy/9012578" target="_blank" rel="noopener">9012578</a>, Superintendent Pharmacist Yee Lai,
                registration number <a href="https://www.pharmacyregulation.org/registers/pharmacist/2207949" target="_blank" rel="noopener">2207949</a>). Clinical, consultation and prescribing services
                are provided by <a href="https://www.emed.com/uk" target="_blank" rel="noopener">eMed</a>, a <a href="https://www.cqc.org.uk/provider/1-1690359844" target="_blank" rel="noopener">CQC-registered</a>
                provider. All eMed clinicians are UK-registered and licensed. <a href="https://support.shemed.co.uk/s/article/Are-you-regulated-in-the-UK" target="_blank" rel="noopener">Read more</a>.
              </p>
            </div>
            <div>
              <h2 class="site-footer__title">Explore</h2>
              <ul class="site-footer__list">
                <li><a href="{ABOUT_URL}">About</a></li>
                <li><a href="{EXPERTS_URL}">Experts</a></li>
                <li><a href="/clinical-study-why/">Clinical study</a></li>
                <li><a href="/shemed-careers/">Careers</a></li>
                <li><a href="{BLOG_URL}">Blog</a></li>
                <li><a href="/shemed-10-weeks-programme/">10 Weeks Programme</a></li>
                <li><a href="{REFER_URL}">Refer a friend</a></li>
                <li><a href="{WHATS_INCLUDED_URL}">What’s included</a></li>
              </ul>
            </div>
            <div>
              <h2 class="site-footer__title">Support</h2>
              <ul class="site-footer__list">
                <li><a href="{SUPPORT_URL}" target="_blank" rel="noopener">Support centre</a></li>
                <li><a href="{CONTACT_URL}" target="_blank" rel="noopener">Contact us</a></li>
                <li><a href="{PRIVACY_URL}" target="_blank" rel="noopener">Privacy policy</a></li>
                <li><a href="{TERMS_URL}" target="_blank" rel="noopener">Terms</a></li>
                <li><a href="{MARKETING_TERMS}">Marketing terms</a></li>
                <li><a href="{COOKIES_URL}" target="_blank" rel="noopener">Cookies</a></li>
              </ul>
            </div>
            <div>
              <h2 class="site-footer__title">Follow</h2>
              <ul class="site-footer__list">
                <li><a href="https://uk.linkedin.com/company/shemed" target="_blank" rel="noopener">LinkedIn</a></li>
                <li><a href="https://www.tiktok.com/@shemed_uk" target="_blank" rel="noopener">TikTok</a></li>
                <li><a href="https://www.instagram.com/SheMed_UK" target="_blank" rel="noopener">Instagram</a></li>
                <li><a href="https://www.youtube.com/@SheMed_UK" target="_blank" rel="noopener">YouTube</a></li>
                <li><a href="https://www.hemed.com/" target="_blank" rel="noopener">Visit HeMed.com</a></li>
              </ul>
            </div>
          </div>
        </footer>
        """
    )


def stat_card(label: str, value: str) -> str:
    return f'<article class="stat-card"><div class="stat-card__value">{value}</div><div class="stat-card__label">{label}</div></article>'


def info_card(icon: str, title: str, text: str) -> str:
    return dedent(
        f"""\
        <article class="info-card">
          <img class="info-card__icon" src="{icon}" alt="" width="48" height="48"/>
          <h3>{title}</h3>
          <p>{text}</p>
        </article>
        """
    )


def testimonial_card(image: str, name: str, metric: str, period: str, quote: str) -> str:
    return dedent(
        f"""\
        <article class="testimonial-card">
          <img src="{image}" alt="{name}" width="320" height="360"/>
          <div class="testimonial-card__body">
            <p class="testimonial-card__metric">{metric}</p>
            <p class="testimonial-card__period">{period}</p>
            <h3>{name}</h3>
            <p>{quote}</p>
          </div>
        </article>
        """
    )


def faq_item(question: str, answer: str) -> str:
    return f"<details class=\"faq-item\"><summary>{question}</summary><p>{answer}</p></details>"


def media_logo(src: str, alt: str) -> str:
    return f'<img class="media-logo" src="{src}" alt="{alt}" width="180" height="72"/>'


def custom_home() -> str:
    content = dedent(
        f"""\
        <section class="hero hero--home">
          <div class="hero__copy">
            <p class="eyebrow">✓ Spring Sale only £139 £59</p>
            <h1>Clinician-led weight loss support for women</h1>
            <p class="hero__lede">Join the SheMed Weight Loss Programme with personalised plans, expert support, and proven results designed to help you lose weight safely and confidently.</p>
            <ul class="check-list">
              <li>Lose up to 22.5% of your weight*</li>
              <li>Free blood test included</li>
              <li>Trusted by 90k Members</li>
            </ul>
            <div class="hero__actions">
              <a class="button button--primary" href="{START_URL}">Get offer</a>
              <a class="button button--ghost" href="{TREATMENT_URL}">Learn more</a>
            </div>
            <p class="helper-copy">What happens next: Check your eligibility, receive &amp; complete your no-needle blood test, then get your medication delivered.</p>
          </div>
          <div class="hero__media">
            <img src="/assets/hero-product-shot.png" alt="Pink SheMed product box surrounded by tulips and daisies against a blue sky, with a spring sale badge." width="928" height="1152"/>
          </div>
        </section>

        <section class="surface-grid surface-grid--trust">
          {stat_card("Plans From Only", "£59/mo")}
          {stat_card("Trusted by", "90k Members")}
          {stat_card("Included", "Free blood test")}
          {stat_card("Support", "Expert clinical support")}
        </section>

        <section class="section">
          <div class="section-heading">
            <p class="eyebrow">Start in three simple steps</p>
            <h2>Your last weight loss journey starts here.</h2>
            <p>Tell us about your weight, health, and current medications. This will help us determine whether our treatments are safe for you.</p>
          </div>
          <div class="steps-grid">
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/699453a9eaf45313a28aa217_eligibility.svg", "Step 1: Check your eligibility", "Fill out the two minute online quiz. This will help us determine whether our treatments are safe for you.")}
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/69945553b65658fb068a997d_Blood-sample.svg", "Step 2: Receive & complete your no-needle blood test", "Complete your included blood test to understand your health now and how your body changes with SheMed.")}
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/699455531ad2483626d44aa5_box.svg", "Step 3: Get your medication delivered", "Once your blood test is reviewed by a clinician, your medication will be delivered discreetly the next day and free of charge.")}
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/69943a88dd02afa9c7835758_expert-clinical-support.svg", "Step 4: Ongoing support", "Unlimited access to clinicians, weekly check-ins, progress tracking, and support that adjusts as your needs evolve.")}
          </div>
        </section>

        <section class="section split-section">
          <div class="split-section__media">
            <img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69970735b51f3d4dbc7dcfa5_female-doctor-portrait-white-coat-healthcare-professional.webp" alt="Smiling woman with blonde hair wearing a white coat and light pink top, against a pink gradient background." width="640" height="720"/>
          </div>
          <div class="split-section__copy">
            <p class="eyebrow">Trust &amp; authority</p>
            <h2>Your screening blood test could catch silent health risks</h2>
            <p>We don’t chase cosmetic weight loss. We focus on safe, lasting biological change that enhances your health and wellbeing for the long term.</p>
            <div class="trust-copy">
              <p>Our Pharmacy Partner is eMed Healthcare UK, Limited a GPhC-registered pharmacy.</p>
              <p>Clinical, consultation and prescribing services are provided by eMed, a CQC-registered provider.</p>
              <p>All eMed clinicians are UK-registered and licensed.</p>
            </div>
            <div class="media-logos">
              {media_logo("https://cdn.prod.website-files.com/698eee4856986123574cec81/69b92ea52520abd96e790981_699ef4676664d4438c3fef55_reuters.webp", "Reuters logo.")}
              {media_logo("https://cdn.prod.website-files.com/698eee4856986123574cec81/69b92ea52520abd96e79097d_699ef47c151cbed5e76612fd_the-telegraph.webp", "The Telegraph logo.")}
              {media_logo("https://cdn.prod.website-files.com/698eee4856986123574cec81/69b92ea52520abd96e79098f_699ef485b3dbfa5c6cf8d69a_yahoo-news.webp", "Yahoo News logo.")}
              {media_logo("https://cdn.prod.website-files.com/698eee4856986123574cec81/69b92ea42520abd96e790972_699ef44192a407b5ca3df496_c-and-d.webp", "C and D logo.")}
            </div>
          </div>
        </section>

        <section class="section">
          <div class="section-heading">
            <p class="eyebrow">What’s included in the programme?</p>
            <h2>Everything you need to start</h2>
          </div>
          <div class="feature-showcase">
            <article class="feature-showcase__lead">
              <img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69970719a5a5a437af04a3bd_shemed-weight-loss-programme-fridge-item-packaging-boxes.webp" alt="Two white rectangular boxes labeled 'FRIDGE ITEM' with one box open showing 'SheMed Weight Loss Programme' text inside the lid." width="720" height="520"/>
            </article>
            <div class="feature-showcase__grid">
              {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/69943b3d5d374774ecd6bd85_tailored-plan-v1.svg", "Breakthrough, science-based weight loss", "Professionally guided and personalised to your individual needs.")}
              {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/69943b3c75b9e00fcbe9bbf8_free-health-check-up.svg", "At-home, painless blood screenings", "Free blood tests at key milestones on your current risk of diabetes, pre-diabetes, cholesterol level & liver health.")}
              {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/69943a88dd02afa9c7835758_expert-clinical-support.svg", "Unlimited access to clinicians", "A dedicated team of experts will guide you along your weight loss journey.")}
              {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/69943b3c424bdde1a8d62653_Side-effect-care-pack.svg", "Everything you need to start", "Includes a side effect care package, sharps bin, useful guides, and everything else you need to start your journey.")}
            </div>
          </div>
        </section>

        <section class="section split-section split-section--reverse">
          <div class="split-section__media">
            <img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69944d23b237b8c196b61e5a_saving-offer.webp" alt="Save up to £1000 in 12 months with SheMed promotional text on a soft pink background." width="640" height="640"/>
          </div>
          <div class="split-section__copy">
            <p class="eyebrow">Pricing clarity</p>
            <h2>Same weight loss results, better savings</h2>
            <p>Get expert care at every step of your journey. With SheMed, you achieve the weight loss results you want - for less.</p>
            <div class="pricing-highlight">
              <h3>Starting plan</h3>
              <p>Starting from £59 first month with an included blood test. Then from £139, cancel anytime.</p>
              <h3>Upgrade path</h3>
              <p>Your dose schedule will be determined by our clinical team to ensure the right path for you. We will never move you into a higher pricing tier without your permission.</p>
            </div>
            <a class="button button--primary" href="{TREATMENT_URL}">Compare plans</a>
            <p class="fine-print">*Total savings based on a 4-week titration schedule over 12 months on SheMed, compared to direct competitors’ average 12-month cost (Oct. 27 prices)</p>
          </div>
        </section>

        <section class="section results-section">
          <div class="section-heading">
            <p class="eyebrow">Real women, Real Results</p>
            <h2>Join the thousands of women who’ve finally found a weight loss treatment that works.</h2>
          </div>
          <div class="testimonials-grid">
            {testimonial_card("https://cdn.prod.website-files.com/698eee4856986123574cec81/69c6604c4baa2fb994389975_woman-portrait-glasses-yellow-floral-dress.webp", "Calinda R", "40kg", "over 24 months", '"I was sceptical at first, but my journey with SheMed has been amazing. I feel better in so many ways especially my confidence."')}
            {testimonial_card("https://cdn.prod.website-files.com/698eee4856986123574cec81/69c66186fe0bcbb07e99f127_woman-portrait-white-sweater-casual-smiling.webp", "Puja V", "15kg", "over 5 months", '"I’ve lost 15 kgs with SheMed. I have more energy, eat healthier, exercise more, and feel much more confident."')}
            {testimonial_card("https://cdn.prod.website-files.com/698eee4856986123574cec81/69c6615aafd8a00200a698d0_woman-portrait-red-hair-black-top-professional.webp", "Anne-Marie H", "28kg", "in 20 weeks", '"SheMed stood out because they really care about your health. Getting my blood test results at the start was reassuring."')}
          </div>
        </section>

        <section class="section faq-section">
          <div class="section-heading">
            <p class="eyebrow">FAQ preview</p>
            <h2>Key questions, handled early</h2>
          </div>
          <div class="faq-list">
            {faq_item("What's included in the SheMed programme?", "The programme includes breakthrough science-based weight loss medications, at-home painless blood screenings, an all-in-one app for progress tracking, unlimited access to clinicians, a community of 50,000+ UK women, and a side-effect care pack.")}
            {faq_item("How much does SheMed cost?", "Plans start from £69 per month, with at-home health checks starting at £79. SheMed offers savings of up to £1000 over 12 months compared to competitors.")}
            {faq_item("How do I start with SheMed?", "Starting is simple: 1) Check your eligibility online, 2) Receive and complete your no-needle blood test at home, 3) Get your medication delivered to your door.")}
          </div>
        </section>

        <section class="section cta-section">
          <div class="cta-panel">
            <div>
              <p class="eyebrow">Final call to action</p>
              <h2>A health check, before we prescribe</h2>
              <p>Your safety comes first. We begin with a clinical health check – included as part of your SheMed treatment and completed from the comfort of your own home.</p>
            </div>
            <div class="cta-panel__actions">
              <a class="button button--primary" href="{START_URL}">Start your journey</a>
              <a class="button button--secondary" href="{BLOOD_TEST_URL}">What do we test for?</a>
            </div>
          </div>
        </section>
        """
    )
    return page_shell(
        "SheMed Weight Loss Programme: Tailored Plans for Women",
        "SheMed Weight Loss Programme empowers women to achieve their weight loss goals with personalised plans, expert support, and proven results. Start your journey today!",
        "/",
        content,
        "page-home",
    )


def custom_about() -> str:
    content = dedent(
        f"""\
        <section class="hero hero--inner">
          <div class="hero__copy">
            <p class="eyebrow">Female Founded, Female Focused</p>
            <h1>About SheMed - Empowering Women’s Health and Wellness</h1>
            <p class="hero__lede">Discover SheMed's mission to enhance women's health through innovative solutions and compassionate care. Female-founded, female-focused healthcare.</p>
          </div>
          <div class="hero__media">
            <img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69a176d15ecff9045037c70e_serum-light-beige-background.webp" alt="Close-up of transparent laboratory glassware with light reflections on a beige background." width="860" height="560"/>
          </div>
        </section>

        <section class="surface-grid">
          {stat_card("Community", "90,000+ UK women")}
          {stat_card("Clinical support", "World-class team")}
          {stat_card("Focus", "Women’s health")}
          {stat_card("Care", "Personalised and compassionate")}
        </section>

        <section class="section split-section">
          <div class="split-section__copy">
            <p class="eyebrow">Our founders</p>
            <h2>Our mission is to revolutionise women's health</h2>
            <p>Our mission is to revolutionise women's health by creating a safe space for women to get the right support for their health and wellness concerns. We do this with the support of our certified women’s health and weight loss specialists.</p>
            <p>At SheMed, we believe every woman deserves personalised and compassionate healthcare. After years of feeling overlooked by the medical community, we created a platform prioritising women's health. We are dedicated to understanding and advocating for your health.</p>
            <p>We're here to listen, provide tailored solutions, and empower you to take charge of your health while advancing the conversation around women's health.</p>
          </div>
          <div class="portrait-pair">
            <article class="portrait-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/699ef02c43675e984ec1f761_olivia-ferro.webp" alt="Smiling woman with long blonde hair wearing a dark blue button-up shirt against a plain white background." width="360" height="420"/><h3>Olivia Ferro</h3></article>
            <article class="portrait-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/699ef02cb6ecd3fbed5f2077_chloe-ferro.webp" alt="Smiling woman with long straight blonde hair wearing a black blazer and gold hoop earrings against a white background." width="360" height="420"/><h3>Chloe Ferro</h3></article>
          </div>
        </section>

        <section class="section">
          <div class="section-heading">
            <p class="eyebrow">Media mentions</p>
            <h2>Trusted voices are paying attention</h2>
            <p>Female-founded, female-focused healthcare.</p>
          </div>
          <div class="media-logos media-logos--dense">
            {media_logo("https://cdn.prod.website-files.com/698eee4856986123574cec81/69b92ea52520abd96e79098f_699ef485b3dbfa5c6cf8d69a_yahoo-news.webp", "Yahoo News logo.")}
            {media_logo("https://cdn.prod.website-files.com/698eee4856986123574cec81/69b92ea52520abd96e79097d_699ef47c151cbed5e76612fd_the-telegraph.webp", "The Telegraph logo.")}
            {media_logo("https://cdn.prod.website-files.com/698eee4856986123574cec81/69b92ea52520abd96e790984_699ef46f383bb97566786583_start-up-london.webp", "Startup of London logo.")}
            {media_logo("https://cdn.prod.website-files.com/698eee4856986123574cec81/69b92ea52520abd96e790981_699ef4676664d4438c3fef55_reuters.webp", "Reuters logo.")}
            {media_logo("https://cdn.prod.website-files.com/698eee4856986123574cec81/69b92ea52520abd96e790987_699ef45a6e40ef3632639f33_healthcare-today.webp", "Healthcare Today logo.")}
            {media_logo("https://cdn.prod.website-files.com/698eee4856986123574cec81/69b92ea52520abd96e790997_699ef451054b4e64f144acd0_daily-mirror.webp", "Daily Mirror logo.")}
            {media_logo("https://cdn.prod.website-files.com/698eee4856986123574cec81/69b92ea52520abd96e79098a_699ef448055bcc080762f3b1_daily-mail.webp", "Daily Mail logo.")}
            {media_logo("https://cdn.prod.website-files.com/698eee4856986123574cec81/69b92ea42520abd96e790972_699ef44192a407b5ca3df496_c-and-d.webp", "C and D logo.")}
          </div>
        </section>

        <section class="section">
          <div class="section-heading">
            <p class="eyebrow">Our core values</p>
            <h2>Safety, community, transparency, personalisation, innovation</h2>
          </div>
          <div class="value-grid">
            <article class="value-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69c66315f5bee36a1c37d210_core-values-safety.webp" alt="Close-up of a medical device with a red cap securely attached to a person's skin, used for injections or blood draws." width="480" height="320"/><h3>Safety</h3></article>
            <article class="value-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/699ef02cdf768c0001ee5814_core-values-community.webp" alt="Four diverse women in athletic wear smiling and standing closely together against a brown background." width="480" height="320"/><h3>Community</h3></article>
            <article class="value-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/699ef02c6e40ef363262c14b_core-values-transparency.webp" alt="Two people holding hands gently over a wooden table, symbolizing support and connection." width="480" height="320"/><h3>Transparency</h3></article>
            <article class="value-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/699ef02cb57e77bf3384962d_core-values-personalisation.webp" alt="SheMed Premium Blood Screening Kit box alongside a smartphone displaying a health progress chart and weight management messages." width="480" height="320"/><h3>Personalisation</h3></article>
            <article class="value-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/699ef02ceac7a3a9c4303169_core-values-innovation.webp" alt="Close-up of a dropper releasing a liquid drop into one of several glass test tubes filled with clear liquid." width="480" height="320"/><h3>Innovation</h3></article>
          </div>
        </section>

        <section class="section">
          <div class="section-heading">
            <p class="eyebrow">Your weight loss partners</p>
            <h2>You're not doing this alone.</h2>
            <p>With SheMed, you’ve got a world-class clinical team on your side - listening, checking in, and adjusting your care as your needs evolve.</p>
          </div>
          <div class="team-grid">
            <article class="team-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec81/69c660c47adaa1bdbdaead59_woman-business-headshot-white-blazer-professional.webp" alt="Professional woman business headshot in white blazer with auburn hair and friendly smile." width="300" height="320"/><h3>Nurse Rachael Joy</h3><p>Chief Clinical &amp; Strategy Officer</p></article>
            <article class="team-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec81/69c6625e6e945989c91ab8c4_man-portrait-professional-navy-polo-glasses-friendly.webp" alt="Dr Matthew Noble, Chief Medical Officer at SheMed UK." width="300" height="320"/><h3>Dr. Matthew Noble</h3><p>Chief Medical Officer</p></article>
            <article class="team-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec81/69c662159d3dc2de5b159c27_mature-woman-headshot-beaded-necklace-purple-shirt.webp" alt="Angie Hill, Chief Clinical Officer at SheMed UK." width="300" height="320"/><h3>Nurse Angie Hill</h3><p>Chief Clinical Officer</p></article>
          </div>
        </section>
        """
    )
    return page_shell(
        "About SheMed - Empowering Women's Health and Wellness",
        "Discover SheMed's mission to enhance women's health through innovative solutions and compassionate care. Female-founded, female-focused healthcare.",
        ABOUT_URL,
        content,
        "page-about",
    )


def custom_treatment() -> str:
    wegovy_rows = [
        ("0.25 mg*", "£139 £79", "£139 £69", "£139 £64", "£139 £59"),
        ("0.5 mg", "£139", "£139", "£139", "£139"),
        ("1 mg", "£139", "£139", "£139", "£139"),
        ("1.7 mg", "£159", "£159", "£159", "£159"),
        ("2.4 mg", "£159", "£159", "£159", "£159"),
        ("7.2 mg", "£239", "£239", "£239", "£239"),
    ]
    mounjaro_rows = [
        ("2.5 mg", "£229 £179", "£229 £164", "£229 £159", "£229 £154"),
        ("5 mg", "£229", "£229 £214", "£229 £209", "£229 £204"),
        ("7.5 mg", "£279", "£279 £264", "£279 £259", "£279 £254"),
        ("10 mg", "£279", "£279 £264", "£279 £259", "£279 £254"),
        ("12.5 mg", "£319", "£319 £304", "£319 £299", "£319 £294"),
        ("15 mg", "£319", "£319 £304", "£319 £299", "£319 £294"),
    ]

    def pricing_table(title: str, image: str, intro: str, text: str, rows: list[tuple[str, ...]]) -> str:
        header = "<tr><th>Plan length</th><th>Monthly</th><th>3 Months</th><th>6 Months</th><th>12 Months</th></tr>"
        body = "".join(
            f"<tr><th>{dose}</th><td>{monthly}</td><td>{m3}</td><td>{m6}</td><td>{m12}</td></tr>"
            for dose, monthly, m3, m6, m12 in rows
        )
        return dedent(
            f"""\
            <article class="plan-card">
              <div class="plan-card__intro">
                <img src="{image}" alt="" width="320" height="220"/>
                <div>
                  <h3>{title}</h3>
                  <p>{intro}</p>
                  <p>{text}</p>
                </div>
              </div>
              <div class="table-wrap">
                <table class="pricing-table">{header}{body}</table>
              </div>
            </article>
            """
        )

    content = dedent(
        f"""\
        <section class="hero hero--inner">
          <div class="hero__copy">
            <p class="eyebrow">We offer Wegovy &amp; Mounjaro</p>
            <h1>Explore treatment options built around you</h1>
            <p class="hero__lede">Compare SheMed's UK weight-loss treatments, included health checks, and clinician-led support so you can choose the right plan with confidence.</p>
            <ul class="check-list">
              <li>Starting from £59</li>
              <li>No hidden fees — cancel anytime</li>
              <li>Your dose schedule is guided by our clinical team</li>
            </ul>
            <div class="hero__actions">
              <a class="button button--primary" href="{START_URL}">Start your journey</a>
              <a class="button button--ghost" href="{BLOOD_TEST_URL}">Blood test included</a>
            </div>
          </div>
          <div class="hero__media">
            <img src="/assets/treatment-hero-pens.webp" alt="Mounjaro and Wegovy injection pens arranged against a minimal neutral background." width="928" height="1152"/>
          </div>
        </section>

        <section class="surface-grid">
          {stat_card("Starting plan", "£59")}
          {stat_card("Blood test", "Included")}
          {stat_card("Support", "24/7")}
          {stat_card("Cancellation", "Anytime")}
        </section>

        <section class="section">
          <div class="section-heading">
            <p class="eyebrow">Pricing / Plans</p>
            <h2>We are here to help you in every step</h2>
            <p>Your dose schedule will be determined by our clinical team to ensure the right path for you. We will never move you into a higher pricing tier without your permission.</p>
          </div>
          <div class="plan-grid">
            {pricing_table("Wegovy", "https://cdn.prod.website-files.com/698eee4856986123574cec8a/69ce45c6c1b882d3e01db288_wegovy-flextouch.webp", "Wegovy is a weight loss medication that contains the active ingredient semaglutide.", "*Starting from £59, introductory price applies to your first dose only. Then from £139 per month applies every 4 weeks onwards.", wegovy_rows)}
            {pricing_table("Mounjaro", "https://cdn.prod.website-files.com/698eee4856986123574cec8a/69ce45c6923fa5536db66256_mounjaro-kwikpen.webp", "Mounjaro is a weight loss medication that contains the active ingredient tirzepatide.", "*Starting from £179, introductory price applies to your first dose only. Then from £229 per month applies every 4 weeks onwards.", mounjaro_rows)}
          </div>
        </section>

        <section class="section split-section">
          <div class="split-section__copy">
            <p class="eyebrow">About the treatment</p>
            <h2>What are GLP-1 medications?</h2>
            <p>GLP‑1 medications work by imitating a natural hormone in your body, helping to reduce appetite and stabilise blood sugar. Backed by clinical research, they’ve been proven to support safe and effective weight loss.</p>
            <p>Your body naturally makes the GLP‑1 hormone, released in the gut after you eat. It plays a key role in weight and blood sugar control by supporting insulin release when blood sugar is high, reducing glucagon, slowing digestion, and curbing appetite through signals to the brain.</p>
            <p>Together, these effects help regulate hunger, stabilise blood sugar, and support weight loss.</p>
          </div>
          <div class="split-section__media">
            <img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69a56372eac57812516c5757_graph-lp.webp" alt="Graph showing an average weight loss of 22.5%, marked by a point on a descending curve." width="720" height="540"/>
          </div>
        </section>

        <section class="section two-column-text">
          <article class="text-card">
            <h3>Who is eligible for the SheMed Weight Loss Programme?</h3>
            <p>To qualify for the SheMed Weight Loss Programme you must be aged between 18-85 and meet one of the following criteria.</p>
            <p>If your BMI is equal to or over 27 kg/m², you must also have at least one weight-related medical condition.</p>
            <p>If your BMI is equal to or over 27 kg/m², and your ethnicity puts you at higher risk for weight-related conditions, you may also qualify.</p>
          </article>
          <article class="text-card">
            <h3>Before you start</h3>
            <p>Yes. GLP‑1 medications are considered safe when prescribed by a qualified clinician and taken as directed.</p>
            <p>Before starting, your clinician will review your medical history to ensure GLP‑1 treatment is right for you. Be open about your health details so they can prescribe safely and effectively.</p>
            <p>Like any treatment, side effects can occur - most often nausea, constipation, or fatigue, especially at the beginning. These usually ease as your body adjusts to the medication.</p>
          </article>
        </section>

        <section class="section">
          <div class="section-heading">
            <p class="eyebrow">What happens next</p>
            <h2>Using your health information, our clinical team will design a treatment plan that is tailored to you.</h2>
          </div>
          <div class="steps-grid">
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/699453a9eaf45313a28aa217_eligibility.svg", "Check your eligibility", "Fill out the two minute online quiz.")}
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/69945553b65658fb068a997d_Blood-sample.svg", "Blood test", "Receive & complete your no-needle blood test.")}
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/699455531ad2483626d44aa5_box.svg", "Medication delivered", "Get your medication delivered discreetly the next day and free of charge.")}
          </div>
        </section>
        """
    )
    return page_shell(
        "Weight Loss Treatment in the UK | SheMed UK",
        "Compare SheMed's UK weight-loss treatments, pricing by dose, what's included, eligibility, and clinical support-so you can choose the right plan confidently.",
        TREATMENT_URL,
        content,
        "page-treatment",
    )


def custom_whats_included() -> str:
    content = dedent(
        f"""\
        <section class="hero hero--inner">
          <div class="hero__copy">
            <p class="eyebrow">At SheMed, we do things differently</p>
            <h1>Because your health isn't just a checkbox, it's everything</h1>
            <p class="hero__lede">Starting from £59 first month with an included blood test. Then from £139, cancel anytime.</p>
            <div class="hero__actions">
              <a class="button button--primary" href="{START_URL}">Start your journey</a>
              <a class="button button--ghost" href="{BLOOD_TEST_URL}">Blood test details</a>
            </div>
          </div>
          <div class="hero__media">
            <img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69c2acb85e36160932fd5e66_SheMed%20Difference.webp" alt="Woman with outstretched arms standing on a grassy hill overlooking misty mountains under a partly cloudy sky." width="900" height="560"/>
          </div>
        </section>

        <section class="section">
          <div class="section-heading">
            <p class="eyebrow">Your transformation starts with...</p>
            <h2>Comprehensive Blood Testing, Clinical Review, Biometric Verification</h2>
          </div>
          <div class="steps-grid">
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/69a04d9d6eeba1dc3f450b8d_test-tube-with-blood.svg", "Comprehensive Blood Testing", "Metabolic testing to determine if our programme is the right fit for your health journey.")}
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/69a049a8180d2f2c8de4b30d_stethoscope.svg", "Clinical Review", "Personalised guidance and support designed for you by healthcare professionals.")}
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/69c2b57158f9fa81710a005f_Weighing%20Scale.svg", "Biometric Verification", "Capturing ID and weight metrics to ensure safety and accuracy.")}
          </div>
        </section>

        <section class="section split-section">
          <div class="split-section__media">
            <img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69c3b6c1e5d322f3e0281c08_woman-measuring-waist-bathroom-mirror.webp" alt="Woman measuring waist circumference in bathroom mirror using measuring tape for fitness tracking." width="720" height="540"/>
          </div>
          <div class="split-section__copy">
            <p class="eyebrow">Who is eligible?</p>
            <h2>Who is eligible for the SheMed Weight Loss Programme?</h2>
            <p>To qualify for the SheMed Weight Loss Programme you must be aged between 18-85 and meet one of the following criteria:</p>
            <ul class="check-list">
              <li>BMI is equal to or greater than 30 kg/m²</li>
              <li>If your BMI is equal to or over 27 kg/m², you must also have at least one weight-related medical condition</li>
              <li>If your BMI is equal to or over 27 kg/m², and your ethnicity puts you at higher risk for weight-related conditions, you may also qualify</li>
            </ul>
          </div>
        </section>

        <section class="section split-section split-section--reverse">
          <div class="split-section__media">
            <img src="https://cdn.prod.website-files.com/698eee4856986123574cec81/69c660c47adaa1bdbdaead59_woman-business-headshot-white-blazer-professional.webp" alt="Professional woman business headshot in white blazer with auburn hair and friendly smile." width="620" height="700"/>
          </div>
          <div class="split-section__copy">
            <p class="eyebrow">Your weight loss partners</p>
            <h2>We’re redefining weight loss with a personalised, science-backed approach.</h2>
            <p>From comprehensive health screenings to clinical review and ongoing support, we’re here to ensure your journey is safe, empowering, and built around you.</p>
            <p>And the results speak for themselves: With SheMed, you’ll gain a clear understanding of where your health stands today, so we can provide the personalised guidance you need to achieve real, lasting results.</p>
          </div>
        </section>

        <section class="surface-grid">
          {stat_card("show markers of dyslipidemia", "Members")}
          {stat_card("of patients have elevated cholesterol", "Members")}
          {stat_card("are pre-diabetic or diabetic, despite no symptoms", "Members")}
          {stat_card("show early signs of fatty liver", "Members")}
        </section>
        """
    )
    return page_shell(
        "Whats included for SheMed's Weight Loss Programme | SheMed Healthcare",
        "Starting from £59 first month with an included blood test. Then from £139, cancel anytime.",
        WHATS_INCLUDED_URL,
        content,
        "page-included",
    )


def custom_blood_test() -> str:
    quotes = [
        '"Everything about the onboarding process was great. It arrived on time and was explained well. The blood test was easy to do, and the results came back quickly and was easy to understand."',
        '"I love that SheMed asks for a blood test & medical history before prescribing. I\'ve found the weekly check-ins very helpful."',
        '"Had a great experience being with SheMed. Weekly weigh ins keep track of your progress and are monitored by the team to make sure everything is on track."',
    ]
    content = dedent(
        f"""\
        <section class="hero hero--inner">
          <div class="hero__copy">
            <p class="eyebrow">A health check, before we prescribe</p>
            <h1>Your safety comes first.</h1>
            <p class="hero__lede">We begin with a clinical health check – included as part of your SheMed treatment and completed from the comfort of your own home. This ensures your treatment is suitable for you before we prescribe.</p>
            <div class="hero__actions">
              <a class="button button--primary" href="{START_URL}">Start your journey</a>
              <a class="button button--ghost" href="{SUPPORT_URL}" target="_blank" rel="noopener">Support centre</a>
            </div>
          </div>
          <div class="hero__media">
            <img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69c6647d22b554fa11cfcd7f_woman-relaxing-home-smartphone-coffee-mug-couch.webp" alt="Woman relaxing on couch at home holding smartphone and coffee mug with plant in background." width="900" height="560"/>
          </div>
        </section>

        <section class="section">
          <div class="section-heading">
            <p class="eyebrow">Your last weight loss journey starts here.</p>
            <h2>Four steps, clearly laid out</h2>
          </div>
          <div class="steps-grid">
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/6995d0e395d2c1994f8b70b0__support.webp", "Step 1", "Tell us about your weight, health, and current medications. This will help us determine whether our treatments are safe for you.")}
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/6995d0e395d2c1994f8b70b0__support.webp", "Step 2", "Download the app to verify your weight and ID with a SheMed team member.")}
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/6995d0e36ec026459eab6c0f_Blood_Screen_Tasso%20(1).webp", "Step 3", "Use the kit to collect a quick, simple blood sample at home and return it to us.")}
            {info_card("https://cdn.prod.website-files.com/698eee4856986123574cec8a/6995d2daf316e41b7106b024_Box%20Contents_.webp", "Step 4", "Your box includes your first treatment along with everything you need: a side-effect care kit, a disposal bin, and all the materials to get started safely.")}
          </div>
        </section>

        <section class="section">
          <div class="section-heading">
            <p class="eyebrow">Your key biomarkers</p>
            <h2>Your first blood test sets your health baseline</h2>
          </div>
          <div class="metric-grid">
            <article class="metric-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/6995954919d086d1ae3e90a7_icon-apple-red.svg" alt="Apple icon." width="48" height="48"/><h3>Diabetes risk</h3><p>59% reduction in progression to type 2 diabetes in people with prediabete</p></article>
            <article class="metric-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69959549de5f042833e972b6_icon-butterfly-red.svg" alt="Butterfly icon." width="48" height="48"/><h3>Thyroid Function</h3><p>5-10% weight loss linked to improved TSH regulation</p></article>
            <article class="metric-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69959549b27bef86e74a99d4_icon-cardiovascular-red.svg" alt="Heart icon." width="48" height="48"/><h3>Cardiovascular Risk</h3><p>10% to 15% reduction in LDL Cholesterol</p></article>
            <article class="metric-card"><img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/69959549ff6a5f7999bfe309_icon-liver-red.svg" alt="Liver icon." width="48" height="48"/><h3>Liver Function</h3><p>Lose between 30 - 40% reduction in liver fat content</p></article>
          </div>
        </section>

        <section class="section split-section">
          <div class="split-section__media">
            <img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/6995d2daf316e41b7106b024_Box%20Contents_.webp" alt="SheMed Premium Blood Collection Kit including a pink carrying case, collection container, and medical supplies inside an open pink box." width="720" height="580"/>
          </div>
          <div class="split-section__copy">
            <p class="eyebrow">Why a health screen before you start?</p>
            <h2>Your weight is only one part of your health story.</h2>
            <p>Your first blood test sets your health baseline so our clinicians can personalise your plan.</p>
            <p>We complete consistent blood tests track your improvements and provide personalised guidance as you progress.</p>
            <p>If you’re found ineligible from your blood test, you'll receive a full refund.</p>
            <div class="surface-grid surface-grid--compact">
              {stat_card("risk of heart attack and stroke when using weight loss treatments", "- 20%")}
              {stat_card("of your body weight can be lost", "15 - 20%")}
              {stat_card("We include a free painless test kit twice a year", "Free test kit included")}
            </div>
          </div>
        </section>

        <section class="section">
          <div class="section-heading">
            <p class="eyebrow">See what our members say</p>
            <h2>Support, clarity, and safety from the start</h2>
          </div>
          <div class="quote-grid">
            {"".join(f"<blockquote class='quote-card'><p>{q}</p></blockquote>" for q in quotes)}
          </div>
        </section>
        """
    )
    return page_shell(
        "A health check, before we prescribe | SheMed",
        "Your safety comes first. We begin with a clinical health check – included as part of your SheMed treatment and completed from the comfort of your own home.",
        BLOOD_TEST_URL,
        content,
        "page-blood-test",
    )


def custom_experts() -> str:
    team = [
        ("https://cdn.prod.website-files.com/698eee4856986123574cec81/69c660c47adaa1bdbdaead59_woman-business-headshot-white-blazer-professional.webp", "Nurse Rachael Joy", "Chief Clinical & Strategy Officer"),
        ("https://cdn.prod.website-files.com/698eee4856986123574cec81/69c6625e6e945989c91ab8c4_man-portrait-professional-navy-polo-glasses-friendly.webp", "Dr. Matthew Noble", "Chief Medical Officer"),
        ("https://cdn.prod.website-files.com/698eee4856986123574cec81/69c662159d3dc2de5b159c27_mature-woman-headshot-beaded-necklace-purple-shirt.webp", "Nurse Angie Hill", "Chief Clinical Officer"),
        ("https://cdn.prod.website-files.com/698eee4856986123574cec81/699440e85c9fb7ab98c4c357_694298a945a68f46b0c3536b_image%20149_1x.webp", "Puja Vyas", "Senior Clinical Pharmacist"),
        ("https://cdn.prod.website-files.com/698eee4856986123574cec81/69c661e1b7bc44c432eb82a4_woman-portrait-professional-black-braids-blue-top.webp", "Dr. Martine De Couteau", "Senior General Practitioner"),
        ("https://cdn.prod.website-files.com/698eee4856986123574cec81/69c66086b818f47b1ce03234_woman-headshot-portrait-black-patterned-top.webp", "Bindya Tailor-Nayyar", "Senior Clinical Pharmacist"),
    ]
    cards = "".join(
        f"<article class='team-card'><img src='{src}' alt='{name}' width='320' height='340'/><h3>{name}</h3><p>{role}</p></article>"
        for src, name, role in team
    )
    content = dedent(
        f"""\
        <section class="hero hero--inner">
          <div class="hero__copy">
            <p class="eyebrow">Clinically proven medical weight loss treatment</p>
            <h1>Meet the clinical team behind SheMed</h1>
            <p class="hero__lede">You're not doing this alone. With SheMed, you’ve got a world-class clinical team on your side - listening, checking in, and adjusting your care as your needs evolve.</p>
            <ul class="check-list">
              <li>Trusted by 50K+ women</li>
              <li>24/7 support</li>
            </ul>
          </div>
          <div class="hero__media">
            <img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/699ef6cfd505f349945d29f7_woman-holding-phone.webp" alt="Person holding a smartphone displaying a health app interface with options to check-in, report side effects, access medication info, and get help." width="900" height="620"/>
          </div>
        </section>

        <section class="section">
          <div class="section-heading">
            <p class="eyebrow">Your weight loss partners</p>
            <h2>A world-class clinical team on your side</h2>
          </div>
          <div class="team-grid">
            {cards}
          </div>
        </section>

        <section class="section cta-section">
          <div class="cta-panel">
            <div>
              <p class="eyebrow">Continue your journey</p>
              <h2>Expert care at every step of your journey</h2>
              <p>Get expert care at every step of your journey. With SheMed, you achieve the weight loss results you want - for less.</p>
            </div>
            <div class="cta-panel__actions">
              <a class="button button--primary" href="{START_URL}">Start your journey</a>
              <a class="button button--secondary" href="{TREATMENT_URL}">View treatment options</a>
            </div>
          </div>
        </section>
        """
    )
    return page_shell(
        "Meet the clinical team behind SheMed",
        "Clinically proven medical weight loss treatment with a world-class clinical team on your side.",
        EXPERTS_URL,
        content,
        "page-experts",
    )


def custom_support() -> str:
    content = dedent(
        f"""\
        <section class="hero hero--inner">
          <div class="hero__copy">
            <p class="eyebrow">Support</p>
            <h1>Contact us</h1>
            <p class="hero__lede">Support centre, contact us, and the key policy links from SheMed’s footer in one place.</p>
            <div class="hero__actions">
              <a class="button button--primary" href="{CONTACT_URL}" target="_blank" rel="noopener">Contact us</a>
              <a class="button button--ghost" href="{SUPPORT_URL}" target="_blank" rel="noopener">Support centre</a>
            </div>
          </div>
          <div class="hero__media">
            <img src="https://cdn.prod.website-files.com/698eee4856986123574cec8a/6995d0e395d2c1994f8b70b0__support.webp" alt="Line drawing of a female customer support agent wearing a headset and glasses with 'SheMed' on her blouse." width="780" height="540"/>
          </div>
        </section>

        <section class="section two-column-text">
          <article class="text-card">
            <h2>Support</h2>
            <p><a href="{SUPPORT_URL}" target="_blank" rel="noopener">Support centre</a></p>
            <p><a href="{CONTACT_URL}" target="_blank" rel="noopener">Contact us</a></p>
            <p><a href="https://support.shemed.co.uk/s/article/Are-you-regulated-in-the-UK" target="_blank" rel="noopener">Are you regulated in the UK</a></p>
          </article>
          <article class="text-card">
            <h2>Policies</h2>
            <p><a href="{PRIVACY_URL}" target="_blank" rel="noopener">Privacy policy</a></p>
            <p><a href="{TERMS_URL}" target="_blank" rel="noopener">Terms</a></p>
            <p><a href="{MARKETING_TERMS}">Marketing terms</a></p>
            <p><a href="{COOKIES_URL}" target="_blank" rel="noopener">Cookies policy</a></p>
          </article>
        </section>

        <section class="section">
          <div class="cta-panel">
            <div>
              <h2>Trust reassurance</h2>
              <p>Our Pharmacy Partner is eMed Healthcare UK, Limited a GPhC-registered pharmacy. Clinical, consultation and prescribing services are provided by eMed, a CQC-registered provider. All eMed clinicians are UK-registered and licensed.</p>
            </div>
            <div class="cta-panel__actions">
              <a class="button button--secondary" href="{EXPERTS_URL}">Meet the clinical team</a>
            </div>
          </div>
        </section>
        """
    )
    return page_shell(
        "Support | SheMed",
        "Support centre, contact us, and the key policy links from SheMed’s footer in one place.",
        SUPPORT_PAGE_URL,
        content,
        "page-support",
    )


def write_custom_pages() -> None:
    custom_pages = {
        ROOT / "index.html": custom_home(),
        ROOT / "about" / "index.html": custom_about(),
        ROOT / "treatment" / "index.html": custom_treatment(),
        ROOT / "shemed-whats-included" / "index.html": custom_whats_included(),
        ROOT / "blood-test" / "index.html": custom_blood_test(),
        ROOT / "experts" / "index.html": custom_experts(),
        ROOT / "support" / "index.html": custom_support(),
    }
    for path, html_text in custom_pages.items():
        ensure_parent(path)
        path.write_text(html_text, encoding="utf-8")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    urls = mirror_pages()
    write_custom_pages()
    print(f"Mirrored {len(urls)} public routes and wrote custom core pages.", flush=True)


if __name__ == "__main__":
    main()
