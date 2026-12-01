"""Build the site's extra pages from data/works.json and data/team.json.

    python tools/build_pages.py

Writes:
  work/index.html            all works, filterable by kind
  work/<slug>/index.html     one page per film
  our-team/index.html        the whole crew
and refreshes the Team section on the homepage (between the <!-- team:start --> and
<!-- team:end --> markers in index.html). Run it again after editing either data file.
"""
import html
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
V = '20261203h'  # cache-busting version for css/js on the generated pages

works = json.loads((ROOT / 'data/works.json').read_text(encoding='utf-8'))
team = json.loads((ROOT / 'data/team.json').read_text(encoding='utf-8'))['members']
quotes = json.loads((ROOT / 'data/testimonials.json').read_text(encoding='utf-8'))['quotes']
pk = json.loads((ROOT / 'data/packages.json').read_text(encoding='utf-8'))
packages, terms = pk['packages'], pk['terms']
index_html = (ROOT / 'index.html').read_text(encoding='utf-8')
EYE_SYMBOL = re.search(r'<svg width="0" height="0".*?</svg>', index_html, re.S).group(0)
EYE = '<svg class="{cls}" viewBox="0 0 382 238" aria-hidden="true" focusable="false"><use href="#eye"/></svg>'

e = lambda s: html.escape(s, quote=True)

# The five kinds of film, as described in the Work accordion on the homepage
TYPES = {
    'event': ('After movies', 'Aftermovies', 'Festivals, carnivals, ceremonies and company events, cut into a film your guests will share.', ['Multi-camera', 'Drone', 'Highlight edit']),
    'brand': ('Company profiles and PSAs', 'Company Profiles', 'Who you are, what you do and the people behind it, filmed on site for websites, events and pitches.', ['Interviews', 'Scriptwriting', 'B-roll']),
    'doc': ('Documentaries and stories', 'Documentaries', 'Longer stories about a community, a group or a milestone, told through the people who lived it.', ['Research', 'Story structure', 'Colour grade']),
    'school': ('School films', 'School Films', 'Class videos, ceremonies and art shows, so every student has the year on film.', ['Class videos', 'Ceremonies', 'Stage shows']),
}
PSA = ('Public Service Ads', 'Short, clear films for government programmes and campaigns, made to be understood in one watch.', ['Concept', 'Voice-over', 'Subtitles'])


def about_kind(w):
    if w['kind'] == 'Public service ad':
        return PSA
    _, name, copy, chips = TYPES[w['type']]
    return name, copy, chips


def meta_line(w):
    return ', '.join(x for x in (w['client'], w['kind'], w['year']) if x)


def initials(name):
    return ''.join(p[0] for p in name.split()[:2]).upper()


# WhatsApp, Instagram, TikTok, with simple line icons in the site's style
SOCIALS = [
    ('WhatsApp', '+62 838 2481 6190', 'https://api.whatsapp.com/send?phone=6283824816190',
     '<path d="M4.6 19.4l1.1-3.4a8 8 0 1 1 3 2.9z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>'
     '<path d="M9.3 8.2c.3-.5.9-.5 1.1 0l.6 1.4c.1.3 0 .6-.2.8l-.5.5c.6 1.2 1.6 2.2 2.8 2.8l.5-.5c.2-.2.5-.3.8-.2l1.4.6c.5.2.5.8 0 1.1-.7.5-1.5.8-2.3.6-2.3-.6-4.2-2.5-4.8-4.8-.2-.8.1-1.6.6-2.3z" fill="currentColor"/>'),
    ('Instagram', '@anantaboga.cs', 'https://www.instagram.com/anantaboga.cs',
     '<rect x="3.5" y="3.5" width="17" height="17" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/>'
     '<circle cx="12" cy="12" r="3.9" fill="none" stroke="currentColor" stroke-width="1.8"/>'
     '<circle cx="17.2" cy="6.8" r="1.1" fill="currentColor"/>'),
    ('TikTok', '@anantaboga.cs', 'https://www.tiktok.com/@anantaboga.cs',
     '<path d="M13.5 3.5v11.2a3.6 3.6 0 1 1-3.6-3.6" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>'
     '<path d="M13.5 3.5c.4 2.6 2.3 4.6 5 4.9" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>'),
]


def social_links(cls='socials'):
    return f'<ul class="{cls}">' + ''.join(
        f'<li><a href="{url}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{icon}</svg>'
        f'<span><b>{name}</b><span>{e(handle)}</span></span></a></li>' for name, handle, url, icon in SOCIALS) + '</ul>'


# ---------------------------------------------------------------- shared chrome
def page(p, title, desc, body_cls, main, image='', foot=None):
    """p is the path back to the site root ('../' or '../../')."""
    og = f'\n  <meta property="og:image" content="{p}image/{image or "logo-mark.webp"}">'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">{og}
  <meta name="theme-color" content="#0C0C0C">
  <link rel="icon" href="{p}image/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,300..800;1,300..800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{p}css/style.css?v={V}">
  <link rel="stylesheet" href="{p}css/site.css?v={V}">
</head>
<body class="page {body_cls}">
  {EYE_SYMBOL}
  <a class="skip" href="#main">Skip to content</a>

  <header class="site-head">
    <div class="head-row">
      <a class="brand" href="{p}" aria-label="Anantaboga Creative Studio, home">
        {EYE.format(cls='brand-eye')}
        <span class="brand-text"><b>Anantaboga</b><span>Creative Studio</span></span>
      </a>
      <nav class="nav-center" aria-label="Main">
        <a href="{p}">Home</a><a href="{p}#about">About</a><a href="{p}work/"{' aria-current="page"' if body_cls.startswith('page-work') else ''}>Work</a><a href="{p}#pricing">Packages</a><a href="{p}our-team/"{' aria-current="page"' if body_cls == 'page-team' else ''}>Team</a><a href="{p}#contact">Contact</a>
      </nav>
      <p class="head-clock mono" aria-label="Local time in Kota Batu"><span data-clock>--:--</span> WIB</p>
      <a class="pill head-cta" href="{p}start-a-project/"><span>Start a project</span></a>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="Open menu"><span></span></button>
      <nav class="nav" id="nav" aria-label="Menu">
        <a href="{p}">Home</a>
        <a href="{p}#about">About</a>
        <a href="{p}work/">Work</a>
        <a href="{p}#pricing">Packages</a>
        <a href="{p}our-team/">Team</a>
        <a href="{p}#contact">Contact</a>
        <a class="btn btn-orange" href="{p}start-a-project/">Start a project</a>
      </nav>
    </div>
  </header>

  <main id="main">
{main}
  </main>

{contact_section(p) if foot is None else foot}

  <script src="{p}js/pages.js?v={V}" defer></script>
</body>
</html>
'''


def contact_section(p):
    """The homepage Contact section, word for word, with its links pointed back at the homepage."""
    sec = re.search(r'    <section class="s contact on-orange" id="contact".*?</section>', index_html, re.S).group(0)
    # only real links (<a href="#about">) go back to the homepage; SVG references (<use href="#eye">,
    # <textPath href="#badge-path">) must stay on this page
    sec = re.sub(r'(<a\s[^>]*?href=")#(?!top")([\w-]+)"', lambda m: f'{m.group(1)}{p}#{m.group(2)}"', sec)
    return sec.replace('href="our-team/"', f'href="{p}our-team/"').replace('href="work/"', f'href="{p}work/"')


def thumb(w, p, cls='', eager=False):
    if w['still']:
        load = '' if eager else ' loading="lazy"'
        return f'<img class="{cls}" src="{p}image/{w["still"]}" alt="" width="1280" height="720"{load}>'
    # No still yet: a title card on black with the eye, like the slate in the homepage index
    return f'<span class="{cls} slate" aria-hidden="true">{EYE.format(cls="slate-eye")}<b>{e(w["title"])}</b></span>'


# ---------------------------------------------------------------- work index
def build_work_index():
    p = '../'
    counts = {t: sum(w['type'] == t for w in works) for t in TYPES}
    filters = f'<button type="button" aria-pressed="true" data-filter="all">All films<span class="count">{len(works)}</span></button>' + ''.join(
        f'<button type="button" aria-pressed="false" data-filter="{t}">{TYPES[t][0]}<span class="count">{counts[t]}</span></button>' for t in TYPES)
    cards = ''
    for n, w in enumerate(works):
        cards += f'''        <li class="wk" data-type="{w['type']}">
          <a href="{w['slug']}/">
            <span class="wk-media">{thumb(w, p, 'wk-img', eager=n < 3)}</span>
            <span class="wk-no mono">{n + 1:02d}</span>
            <span class="wk-title">{e(w['title'])}</span>
            <span class="wk-meta">{e(meta_line(w))}</span>
          </a>
        </li>
'''
    main = f'''    <section class="page-hero" id="top" aria-labelledby="page-title">
      <div class="s-wrap">
        <div class="s-top">
          <p class="tag"><span class="tag-no">02</span>Work:</p>
          <p class="tag tag-muted">{len(works)} films, 2023 to now</p>
        </div>
        <h1 class="page-title" id="page-title">All works<span class="ast">.</span></h1>
        <p class="page-lede">Aftermovies, company profiles, documentaries, public service ads and school films from festivals, offices and classrooms across East Java. Pick one to watch it and read about the shoot.</p>
      </div>
    </section>

    <section class="s on-cream works" aria-label="Films">
      <div class="s-wrap">
        <div class="filters" role="group" aria-label="Show films by kind">{filters}</div>
        <p class="works-count mono" aria-live="polite"><span data-shown>{len(works)}</span> films</p>
        <ul class="wk-grid">
{cards}        </ul>
      </div>
    </section>'''
    out = ROOT / 'work/index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(p, 'Work | Anantaboga Creative Studio',
                        f'All {len(works)} films by Anantaboga Creative Studio: aftermovies, company profiles, documentaries, public service ads and school films from East Java.',
                        'page-work', main), encoding='utf-8')


# ---------------------------------------------------------------- one page per film
def build_work_detail(i, w):
    p = '../../'
    prev_w, next_w = works[i - 1], works[(i + 1) % len(works)]
    kind_name, kind_copy, chips = about_kind(w)
    facts = ''.join(f'<div><dt>{k}</dt><dd>{e(v)}</dd></div>' for k, v in
                    (('Made for', w['client'] or 'Private client'), ('Kind of film', w['kind']), ('Year', w['year'] or 'On request'), ('Filmed by', 'Anantaboga Creative Studio')))
    chip_li = ''.join(f'<li>{c}</li>' for c in chips)
    related = [x for x in works if x['type'] == w['type'] and x is not w][:3]
    rel = ''.join(f'''          <li class="wk"><a href="../{x['slug']}/"><span class="wk-media">{thumb(x, p, 'wk-img')}</span><span class="wk-title">{e(x['title'])}</span><span class="wk-meta">{e(meta_line(x))}</span></a></li>
''' for x in related)
    rel_block = f'''
    <section class="s detail-more" aria-labelledby="more-title">
      <div class="s-wrap">
        <div class="s-top">
          <p class="tag" id="more-title">More {e(TYPES[w['type']][0].lower())}:</p>
          <a class="pill" href="../?type={w['type']}"><span>See them all</span></a>
        </div>
        <ul class="wk-grid">
{rel}        </ul>
      </div>
    </section>''' if related else ''
    poster = (f'<img src="{p}image/{w["still"]}" alt="" width="1280" height="720">' if w['still']
              else f'<span class="slate" aria-hidden="true">{EYE.format(cls="slate-eye")}<b>{e(w["title"])}</b></span>')
    main = f'''    <section class="page-hero detail-hero" id="top" aria-labelledby="page-title">
      <div class="s-wrap">
        <div class="s-top">
          <p class="tag"><a class="crumb" href="../">Work</a><span class="crumb-sep" aria-hidden="true">/</span>{e(kind_name)}</p>
          <p class="tag tag-muted">{i + 1:02d} of {len(works)}</p>
        </div>
        <h1 class="page-title detail-title" id="page-title">{e(w['title'])}</h1>
        <dl class="facts">{facts}</dl>
      </div>
    </section>

    <section class="detail-film" aria-label="Watch the film">
      <div class="s-wrap">
        <div class="film-box" data-drive="{w['drive']}" data-title="{e(w['title'])}">
          <button class="film-poster" type="button" aria-label="Play {e(w['title'])}">
            {poster}
            <span class="film-go"><span class="play" aria-hidden="true"></span>Play film</span>
          </button>
        </div>
        <p class="film-alt mono">Film not loading? <a href="https://drive.google.com/file/d/{w['drive']}/view" target="_blank" rel="noopener">Watch it on Google Drive</a></p>
      </div>
    </section>

    <section class="s on-cream detail-about" aria-labelledby="about-kind">
      <div class="s-wrap detail-grid">
        <div>
          <p class="tag" id="about-kind">The brief:</p>
        </div>
        <div>
          <p class="detail-statement">{e(kind_copy)}</p>
          <ul class="chips">{chip_li}</ul>
          <p class="detail-copy">Like every project, this one started with a conversation about what the film is for. We planned the shoot, filmed it with a small crew and handled the edit, music and titles in house. Want something like it? Tell us the date and the place and we will send a plan and a price.</p>
          <a class="pill pill-ink" href="{p}#contact"><span>Start a project like this</span></a>
        </div>
      </div>
    </section>
{rel_block}
    <nav class="detail-pager" aria-label="Other films">
      <a class="pager-prev" href="../{prev_w['slug']}/"><span class="mono">&larr; Previous</span><b>{e(prev_w['title'])}</b></a>
      <a class="pager-next" href="../{next_w['slug']}/"><span class="mono">Next &rarr;</span><b>{e(next_w['title'])}</b></a>
    </nav>'''
    out = ROOT / 'work' / w['slug'] / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    desc = f"{w['title']}: {w['kind'].lower()}{' for ' + w['client'] if w['client'] else ''}{', ' + w['year'] if w['year'] else ''}. Filmed by Anantaboga Creative Studio, Kota Batu."
    out.write_text(page(p, f"{w['title']} | Anantaboga Creative Studio", desc, 'page-work-detail', main, w['still']), encoding='utf-8')


# ---------------------------------------------------------------- team
def avatar(m, p, cls):
    if m.get('photo'):
        return f'<img class="{cls}" src="{p}image/{m["photo"]}" alt="Portrait of {e(m["name"])}" width="640" height="640" loading="lazy">'
    return f'<span class="{cls} avatar-blank" aria-hidden="true">{EYE.format(cls="avatar-eye")}<b>{e(initials(m["name"]))}</b></span>'


ROLE_TBC = 'Anantaboga crew'
BIO_TBC = 'Part of the crew that plans, films and edits every Anantaboga project.'


def build_team_page():
    """our-team/: the crew standing in a row on a black stage. Pressing one zooms the camera in on
    them and slides their details in beside them (js/pages.js)."""
    p = '../'
    figs, details = '', ''
    for n, m in enumerate(team):
        role = m.get('role') or ROLE_TBC
        figs += f'''          <li class="fig" data-slug="{m['slug']}">
            <button type="button" aria-controls="who-{m['slug']}" aria-expanded="false" aria-label="Meet {e(m['name'])}">
              <img src="{p}image/{m['figure']}" alt="" width="1080" height="1920"{' loading="lazy"' if n > 2 else ''}>
              <span class="fig-tag"><span class="mono">{n + 1:02d}</span>{e(m['name'])}</span>
            </button>
          </li>
'''
        chips = ''.join(f'<li>{e(x)}</li>' for x in m.get('skills', []))
        details += f'''          <article class="who" id="who-{m['slug']}" aria-labelledby="who-name-{m['slug']}">
            <p class="who-no mono">{n + 1:02d} / {len(team):02d}</p>
            <p class="who-role">{e(role)}</p>
            <h2 class="who-name" id="who-name-{m['slug']}">{e(m['name'])}</h2>
            <p class="who-bio">{e(m.get('bio') or BIO_TBC)}</p>
            {f'<ul class="chips">{chips}</ul>' if chips else ''}
            <img class="who-face" src="{p}image/{m['photo']}" alt="Portrait of {e(m['name'])}" width="640" height="640" loading="lazy">
          </article>
'''
    main = f'''    <section class="crew-hero" id="top" aria-labelledby="page-title">
      <div class="s-wrap">
        <div class="s-top">
          <p class="tag"><span class="tag-no">04</span>Team:</p>
          <p class="tag tag-muted">{len(team)} people, one crew</p>
        </div>
        <h1 class="crew-title" id="page-title"><span>Meet</span><span>the crew<span class="ast">.</span></span></h1>
        <p class="page-lede">A small team from Kota Batu. The same people plan your shoot, film it on the day and sit in the edit. Pick someone to meet them.</p>
      </div>
      <div class="crew-stage" data-crew>
        <ul class="lineup">
{figs}        </ul>
        <div class="crew-detail" aria-live="polite">
          <div class="crew-detail-bar">
            <button class="crew-nav" type="button" data-step="-1" aria-label="Previous person">&larr;</button>
            <button class="crew-nav" type="button" data-step="1" aria-label="Next person">&rarr;</button>
            <button class="crew-close" type="button">Back to the crew <span aria-hidden="true">&times;</span></button>
          </div>
{details}        </div>
      </div>
    </section>

    <section class="s team-values" aria-labelledby="values-title">
      <div class="s-wrap">
        <div class="s-top"><p class="tag" id="values-title">How we work:</p><p class="tag tag-muted">CUK*-ture Supremacy</p></div>
        <ol class="cuk">
          <li><b>C</b><span>Cerdas</span><em>Brilliant</em></li>
          <li><b>U</b><span>Unik</span><em>Unique</em></li>
          <li><b>K</b><span>Kreatif</span><em>Creative</em></li>
        </ol>
      </div>
    </section>'''
    out = ROOT / 'our-team/index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(p, 'Our Team | Anantaboga Creative Studio',
                        'Meet the crew behind Anantaboga Creative Studio, a photo and video studio in Kota Batu, East Java: '
                        + ', '.join(m['name'] for m in team) + '.',
                        'page-team', main), encoding='utf-8')


def build_home_team():
    """The Team section on the homepage (black): 'Meet the crew.' beside a photo of the crew, which
    turns from black and white to colour as it scrolls up, like the About photos."""
    global index_html
    names = ', '.join(m['name'] for m in team[:-1]) + ' and ' + team[-1]['name']
    block = f'''<!-- team:start (generated by tools/build_pages.py from data/team.json) -->
    <section class="s team-crew" id="team" aria-labelledby="team-title">
      <div class="s-wrap">
        <div class="s-top">
          <p class="tag"><span class="tag-no">04</span>Team:</p>
          <p class="tag tag-muted">The people behind the camera</p>
        </div>
        <div class="crew-split">
          <div class="crew-copy">
            <h2 class="crew-head" id="team-title">Meet the crew<span class="ast">.</span></h2>
            <p class="crew-lede">{len(team)} people from Kota Batu who plan, film and edit every project themselves, from the first call to the final cut.</p>
            <p class="crew-names">{e(names)}.</p>
            <a class="pill crew-cta" href="our-team/"><span>Meet the whole team</span><span aria-hidden="true">&rarr;</span></a>
          </div>
          <figure class="about-shot crew-shot">
            <img src="image/team/crew-photo.webp" alt="Four of the Anantaboga crew with a red car, in their studio lanyards" width="992" height="1082" loading="lazy">
            <figcaption class="crew-sticker" aria-hidden="true"><svg class="crew-sticker-eye" viewBox="0 0 382 238" focusable="false"><use href="#eye"/></svg>Halo CS!</figcaption>
          </figure>
        </div>
      </div>
    </section>
    <!-- team:end -->'''
    index_html, n = re.subn(r'<!-- team:start.*?<!-- team:end -->', lambda m_: block, index_html, flags=re.S)
    if n != 1:
        raise SystemExit('index.html: team markers missing')
    (ROOT / 'index.html').write_text(index_html, encoding='utf-8')


SERVICES = ['Aftermovie', 'Company profile', 'Documentary', 'Public service ad', 'School film',
            'Photo production', 'Full event record', 'Live streaming', 'Something else']


def build_contact_page():
    """start-a-project/: the 'Ojo sungkan-sungkan' line, the studio's details and a project form.
    GitHub Pages has no server, so sending the form opens the visitor's email app with the
    message filled in (js/pages.js)."""
    p = '../'
    the_map = re.search(r'<div class="map">.*?</div>', index_html, re.S).group(0)
    clients_li = re.search(r'<div class="clients">.*?<ul>(.*?)</ul>', index_html, re.S).group(1)
    kinds = ''.join(f'<label><input type="checkbox" name="service" value="{x}"><span>{x}</span></label>' for x in SERVICES)
    # The three packages from the homepage, as cards to pick from; each shows its own add-ons once chosen
    pkg_cards = ''.join(
        f'<label class="pkg-pick"><input type="radio" name="package" value="{k["id"]}" data-name="{e(k["tab"])}" data-price="{e(k["price"])}">'
        f'<span class="pkg-pick-card"><b>{e(k["tab"])}</b><span class="pkg-pick-price">{e(k["price"])}</span>'
        f'<span class="pkg-pick-sub">{e(k["lede"])}</span></span></label>' for k in packages)
    pkg_cards += ('<label class="pkg-pick"><input type="radio" name="package" value="custom" data-name="Not sure yet" data-price="">'
                  '<span class="pkg-pick-card"><b>Not sure yet</b><span class="pkg-pick-price">Ask us</span>'
                  '<span class="pkg-pick-sub">Tell us about the project and we will suggest one.</span></span></label>')
    pkg_extras = ''.join(
        f'<div class="pkg-extras" data-for="{k["id"]}" hidden><p class="pkg-extras-title">Add-ons for {e(k["tab"])} <em>(optional)</em></p><div class="kind-chips">'
        + ''.join(f'<label><input type="checkbox" name="extra" value="{e(n)} ({e(v)})"><span>{e(n)} <i>+{e(v)}</i></span></label>' for n, v in k['extras'])
        + '</div></div>' for k in packages)
    main = f"""    <section class="contact-page on-orange" id="top" aria-labelledby="page-title">
      <div class="s-wrap">
        <div class="s-top">
          <p class="tag"><span class="tag-no">05</span>Contact:</p>
          <p class="tag tag-muted">Available for projects</p>
        </div>
        <div class="cp-grid">
          <div class="cp-intro">
            <h1 class="contact-title cp-title" id="page-title"><span>Ojo sungkan-</span><span>sungkan.</span></h1>
            <p class="cp-lede"><mark>Don&rsquo;t be shy.</mark> If you want to work together, or have a question about our services and films, we are ready to listen and answer.</p>
            <dl class="cp-facts">
              <div><dt>Email</dt><dd><a href="mailto:anantabogacreativestudio@gmail.com">anantabogacreativestudio@gmail.com</a></dd></div>
              <div><dt>Studio</dt><dd>Mojorejo, Kec. Junrejo<br>Kota Batu, Jawa Timur 65322</dd></div>
              <div><dt>WhatsApp</dt><dd><a href="https://api.whatsapp.com/send?phone=6283824816190" target="_blank" rel="noopener">+62 838 2481 6190</a></dd></div>
              <div><dt>Directions</dt><dd><a href="https://maps.app.goo.gl/mMN3CuisLAhA4bdY6" target="_blank" rel="noopener">Open in Google Maps</a></dd></div>
            </dl>
            <div class="cp-follow">
              <p class="tag">Follow and message us:</p>
              {social_links('socials socials-lg')}
            </div>
            <div class="cp-clients">
              <p class="tag">Filmed for:</p>
              <ul>{clients_li}</ul>
            </div>
          </div>

          <form class="cp-form" id="project-form" novalidate>
            <p class="cp-form-title">Start a project<span class="ast">.</span></p>
            <p class="cp-form-note">Tell us what you have in mind and we will reply with a plan and a price.</p>
            <div class="cp-row">
              <label class="field"><span>First name</span><input name="first" autocomplete="given-name" required></label>
              <label class="field"><span>Last name <em>(optional)</em></span><input name="last" autocomplete="family-name"></label>
            </div>
            <label class="field"><span>Email</span><input name="email" type="email" autocomplete="email" placeholder="you@example.com" required></label>
            <div class="cp-row">
              <label class="field"><span>WhatsApp or phone <em>(optional)</em></span><input name="phone" type="tel" autocomplete="tel" placeholder="+62"></label>
              <label class="field"><span>Organisation <em>(optional)</em></span><input name="org" autocomplete="organization"></label>
            </div>
            <fieldset class="field cp-packages">
              <legend>Package</legend>
              <div class="pkg-picks">{pkg_cards}</div>
              {pkg_extras}
              <p class="pkg-terms-note">Prices in Rupiah. A 50% down payment confirms the booking. <a href="../#pricing">See the packages</a></p>
            </fieldset>
            <fieldset class="field cp-kinds">
              <legend>What do you need? <em>(optional)</em></legend>
              <div class="kind-chips">{kinds}</div>
            </fieldset>
            <div class="cp-row">
              <label class="field"><span>Date <em>(if you have one)</em></span><input name="date" type="date"></label>
              <label class="field"><span>Where <em>(optional)</em></span><input name="place" placeholder="Kota Batu, Malang ..."></label>
            </div>
            <label class="field"><span>Tell us about your project</span><textarea name="message" rows="5" placeholder="What is it for, who will watch it, and anything else we should know." required></textarea></label>
            <label class="cp-agree"><input type="checkbox" name="agree" required><span>I agree to be contacted by Anantaboga Creative Studio about this project.</span></label>
            <button class="cp-submit" type="submit"><span>Send inquiry</span><span class="cp-arrow" aria-hidden="true">&rarr;</span></button>
            <p class="cp-status" role="status" aria-live="polite"></p>
          </form>
        </div>
      </div>
    </section>

    <section class="cp-map on-orange" aria-label="Map">
      <div class="s-wrap">{the_map}</div>
    </section>"""
    foot = """  <div class="sign-off">
    <div class="foot-bottom s-wrap"><p class="mono">&copy; 2026 Anantaboga Creative Studio</p><p class="mono">Halo CS! #ABCS</p><a class="mono" href="#top">Back to top &uarr;</a></div>
  </div>"""
    out = ROOT / 'start-a-project/index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(p, 'Contact | Anantaboga Creative Studio',
                        'Start a project with Anantaboga Creative Studio in Kota Batu: tell us about your event, film or photo shoot and we will reply with a plan and a price.',
                        'page-contact', main, foot=foot), encoding='utf-8')


def build_home_quotes():
    """Client words at the foot of the Packages section on the homepage."""
    global index_html
    by_slug = {w['slug']: w for w in works}
    cards = ''
    for n, q in enumerate(quotes):
        w = by_slug.get(q.get('film', ''))
        film = (f'<a class="quote-film" href="work/{w["slug"]}/"><span>Watch the film</span><b>{e(w["title"])}</b><span aria-hidden="true">&rarr;</span></a>'
                if w else '')
        if not w and q.get('link'):
            film = f'<a class="quote-film" href="{q["link"][1]}" target="_blank" rel="noopener"><span>See it on</span><b>{e(q["link"][0])}</b><span aria-hidden="true">&nearr;</span></a>'
        elif w and q.get('link'):
            film += f'<a class="quote-ig" href="{q["link"][1]}" target="_blank" rel="noopener">{e(q["link"][0])} &nearr;</a>'
        cards += f'''          <figure class="quote-card">
            <span class="quote-mark" aria-hidden="true">&ldquo;</span>
            <blockquote><p>{e(q['quote'])}</p></blockquote>
            <figcaption>
              <span class="quote-avatar" aria-hidden="true">{e(initials(q['name']))}</span>
              <span class="quote-who"><b>{e(q['name'])}</b><span>{e(q['role'])}</span></span>
            </figcaption>
            {film}
          </figure>
'''
    block = f'''<!-- quotes:start (generated by tools/build_pages.py from data/testimonials.json) -->
    <section class="s quotes-sec on-cream" aria-labelledby="quotes-title">
      <div class="s-wrap">
        <div class="quotes">
          <div class="quotes-head">
            <p class="tag">From the field:</p>
            <h3 class="quotes-title" id="quotes-title">Events we have documented<span class="ast">.</span></h3>
          </div>
          <div class="quote-row">
{cards}          </div>
        </div>
      </div>
    </section>
    <!-- quotes:end -->'''
    index_html, n = re.subn(r'<!-- quotes:start.*?<!-- quotes:end -->', block, index_html, flags=re.S)
    if n != 1:
        raise SystemExit('index.html: quotes markers missing')
    (ROOT / 'index.html').write_text(index_html, encoding='utf-8')


def build_home_packages():
    """Packages on the homepage: one tab per package, each a 'what you get' sheet with the price,
    the add-ons and a link to the terms (a dialog)."""
    global index_html
    tabs = ''.join(
        f'<button type="button" class="pkg-tab{" is-active" if i == 0 else ""}" role="tab" id="tab-{k["id"]}" aria-controls="pkg-{k["id"]}" aria-selected="{"true" if i == 0 else "false"}">{e(k["tab"])}</button>'
        for i, k in enumerate(packages))
    tabs = f'''<!-- pkgtabs:start (generated from data/packages.json) -->
          <div class="pkg-switch"><div class="pkg-tabs" role="tablist" aria-label="Packages"><span class="pkg-thumb" aria-hidden="true"></span>{tabs}</div></div>
          <!-- pkgtabs:end -->'''
    groups = ''
    for k in packages:
        cells = ''.join(f'<li><span>{x}</span></li>' for x in k['items'])  # the span keeps the spaces around the bold words
        if len(k['items']) % 2:
            cells += '<li class="deal-blank" aria-hidden="true"></li>'
        extras = ''.join(f'<li><span>{e(n)}</span><b>{e(v)}</b></li>' for n, v in k['extras'])
        groups += f'''        <div class="pkg-group" id="pkg-{k['id']}" role="tabpanel" aria-labelledby="tab-{k['id']}">
          <p class="pkg-lede"><b>{e(k['tab'])}.</b> {e(k['lede'])}</p>
          <article class="deal">
            <header class="deal-head">
              <h3 class="deal-title"><span>What</span> <i>you</i> <span>get.</span></h3>
            </header>
            <ul class="deal-grid">{cells}</ul>
            <p class="deal-price"><span class="sr-only">Price: </span>{e(k['price'])}</p>
            <div class="deal-extra"><p>Add-ons</p><ul>{extras}</ul></div>
            <footer class="deal-foot">
              <a class="deal-cta" href="start-a-project/?package={k['id']}">Book {e(k['tab'])} <span aria-hidden="true">&rarr;</span></a>
              <button class="deal-terms" type="button" data-open-terms><span class="deal-ps">P.S.</span> Terms and conditions apply</button>
            </footer>
          </article>
        </div>
'''
    groups = f'<!-- pkgs:start (generated from data/packages.json) -->\n{groups}        <!-- pkgs:end -->'
    items = ''.join(f'<li>{t}</li>' for t in terms)
    dialog = f'''<!-- terms:start (generated from data/packages.json) -->
  <dialog class="terms" id="terms" aria-labelledby="terms-title">
    <div class="terms-head">
      <h3 id="terms-title">Terms <i>&amp;</i> conditions</h3>
      <button class="terms-close" type="button" aria-label="Close terms">&times;</button>
    </div>
    <ol class="terms-list">{items}</ol>
    <p class="terms-foot">Questions about any of these? <a href="start-a-project/">Ask us</a> before you book.</p>
  </dialog>
  <!-- terms:end -->'''
    for pat, rep_ in ((r'<!-- pkgtabs:start.*?<!-- pkgtabs:end -->', tabs), (r'<!-- pkgs:start.*?<!-- pkgs:end -->', groups),
                      (r'<!-- terms:start.*?<!-- terms:end -->', dialog),
                      (r'<!-- social:start.*?<!-- social:end -->', '<!-- social:start -->' + social_links() + '<!-- social:end -->')):
        index_html, n = re.subn(pat, lambda m: rep_, index_html, flags=re.S)
        if n != 1:
            raise SystemExit('index.html: marker missing for ' + pat)
    (ROOT / 'index.html').write_text(index_html, encoding='utf-8')


if __name__ == '__main__':
    # Clear old film pages so a renamed or removed film leaves nothing behind
    for d in (ROOT / 'work').glob('*/'):
        if d.is_dir() and (d / 'index.html').exists():
            shutil.rmtree(d)
    build_home_packages()
    build_work_index()
    for i, w in enumerate(works):
        build_work_detail(i, w)
    build_team_page()
    build_contact_page()
    build_home_team()
    build_home_quotes()
    print(f'built work/ ({len(works)} films), our-team/ ({len(team)} people), start-a-project/ and the homepage Team section')
