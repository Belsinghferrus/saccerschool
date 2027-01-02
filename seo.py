"""SEO for the SACCER School website. Safe to run more than once.
Run inside the project folder:  python3 seo.py

Run it again after you change header.html, footer.html, or anything in this file.
"""
import html, json, os, re
from datetime import date

SITE = 'https://saccerschool.org'
SHARE_IMAGE = SITE + '/assets/images/share.jpg'

# Google Search Console: paste only the code from its HTML tag, if you use that method.
GOOGLE_VERIFICATION = ''

START, END = '<!-- SEO start -->', '<!-- SEO end -->'

# file: (title, description)
PAGES = {
 'index.html': ('SACCER Matriculation School | English-Medium School, Nagercoil',
  'English-medium matriculation school in Erumbukadu, Nagercoil, Kanyakumari district. Pre-KG to Class 10, a green campus and school bus. Admissions open.'),
 'admission-policies.html': ('Admissions, Pre-KG to Class 10 | SACCER School, Nagercoil',
  'Admissions at SACCER Matriculation School, Nagercoil: age eligibility, registration months and a quick enquiry form. Pre-KG to Class 10.'),
 'contact.html': ('Contact SACCER Matriculation School, Erumbukadu, Nagercoil',
  'Call or WhatsApp +91 90424 73089. SACCER Matriculation School, East Pulluvilai, Erumbukadu, Nagercoil 629004. Phone, email and map.'),
 'aboutthe-school.html': ('About Our School | SACCER Matriculation School, Nagercoil',
  'SACCER Matriculation School in Nagercoil was founded in 2003 to give children a value-based education that goes beyond marks and ranks.'),
 'aboutthe-trust.html': ('About the Trust | SACCER Matriculation School, Nagercoil',
  'Learn about the trust that runs SACCER Matriculation School in Erumbukadu, Nagercoil, and the values behind the school.'),
 'correspondents-message.html': ("Correspondent's Message | SACCER School, Nagercoil",
  'A message to parents from the Correspondent of SACCER Matriculation School, Erumbukadu, Nagercoil.'),
 'ouremblem.html': ('Our Emblem | SACCER Matriculation School, Nagercoil',
  'What the SACCER Matriculation School emblem stands for, including the banyan tree at its centre.'),
 'banyan-tree.html': ('The Banyan Tree | SACCER Matriculation School, Nagercoil',
  'Why the banyan tree is the symbol of SACCER Matriculation School, Nagercoil, a green school for future leaders.'),
 'vision-mission.html': ('Vision, Mission and Motto | SACCER School, Nagercoil',
  'The vision, mission and motto of SACCER Matriculation School, Nagercoil: Knowledge, Character, Excellence.'),
 'academics.html': ('Academics and Curriculum | SACCER School, Nagercoil',
  'Curriculum, teaching methods, smart classrooms and assessment at SACCER Matriculation School, an English-medium school in Nagercoil.'),
 'schooltiming.html': ('School Timings | SACCER Matriculation School, Nagercoil',
  'Class timings, the daily schedule, and when parents can meet teachers and the Principal at SACCER Matriculation School, Nagercoil.'),
 'rules-regulation.html': ('Rules and Regulations | SACCER School, Nagercoil',
  'School rules and regulations for students and parents of SACCER Matriculation School, Erumbukadu, Nagercoil.'),
 'test-exam.html': ('Tests and Examinations | SACCER School, Nagercoil',
  'How tests and examinations are held at SACCER Matriculation School, Erumbukadu, Nagercoil.'),
 'schooluniform.html': ('School Uniform | SACCER Matriculation School, Nagercoil',
  'Uniform details by class for students of SACCER Matriculation School, Erumbukadu, Nagercoil.'),
 'paymentof-fees.html': ('Policy on Payment of Fees | SACCER School, Nagercoil',
  'Fee payment terms and dates at SACCER Matriculation School, Erumbukadu, Nagercoil.'),
 'activites.html': ('Activities | SACCER Matriculation School, Nagercoil',
  'Sports, arts and other activities for students of SACCER Matriculation School, Erumbukadu, Nagercoil.'),
 'documents.html': ('Documents Required for Admission | SACCER School, Nagercoil',
  'Documents to bring for admission to SACCER Matriculation School, Nagercoil, including the birth certificate and transfer certificate.'),
 'facilites.html': ('Facilities | SACCER Matriculation School, Nagercoil',
  'Classrooms, smart classes, library, laboratory, transport and other facilities at SACCER Matriculation School, Nagercoil.'),
 'events.html': ('Events | SACCER Matriculation School, Nagercoil',
  'Mangrove planting, science exhibition, Onam and other events at SACCER Matriculation School, Erumbukadu, Nagercoil.'),
 'notices.html': ('Notice Board: Exams, Holidays, Circulars | SACCER School',
  'Latest notices from SACCER Matriculation School, Nagercoil: exam schedules, holidays, circulars and events for parents and students.'),
 'eventsgallery.html': ('Event Photo Gallery | SACCER School, Nagercoil',
  'Photos from events at SACCER Matriculation School, Erumbukadu, Nagercoil.'),
}
NOT_IN_SITEMAP = ['eventsgallery.html']  # it only shows photos chosen from the Events page

SCHOOL = {
 '@type': 'School', '@id': SITE + '/#school',
 'name': 'SACCER Matriculation School',
 'alternateName': ['SACCER School', 'SACCER Matric School'],
 'url': SITE + '/', 'logo': SITE + '/assets/images/logo.png', 'image': SHARE_IMAGE,
 'slogan': 'A green school for future leaders',
 'foundingDate': '2003',
 'telephone': '+91 90424 73089', 'email': 'saccer.matric@gmail.com',
 'parentOrganization': {'@type': 'NGO', 'name': 'South Asian Community Centre for Education and Research (SACCER)', 'url': SITE + '/aboutthe-trust.html'},
 'areaServed': 'Kanyakumari district, Tamil Nadu',
 'hasMap': 'https://www.google.com/maps/search/?api=1&query=SACCER+Matriculation+School+Erumbukadu+Nagercoil',
 'address': {'@type': 'PostalAddress', 'streetAddress': 'East Pulluvilai, Erumbukadu',
  'addressLocality': 'Nagercoil', 'addressRegion': 'Tamil Nadu', 'postalCode': '629004', 'addressCountry': 'IN'},
}

# Shown at the bottom of the Admissions page, and given to search engines.
# Every answer comes from the school's own pages. Keep them true.
FAQ = [
 ('Which classes does SACCER School have?',
  'Pre-KG to Class 10. Admission to each class depends on the seats available.'),
 ('What age can my child join Pre-KG?',
  'Children who have completed 2½ years of age can join Pre-KG.'),
 ('What is the age limit for LKG under RTE in 2027-28?',
  'Children born between 1 August 2023 and 31 July 2024. The Government of Tamil Nadu announces the application dates and final rules.'),
 ('When is registration for admission?',
  'Registration is generally held in March, April and May. Applying early gives you a better chance of a seat.'),
 ('Which documents are needed for admission?',
  'Photocopies of the birth certificate, community certificate and Aadhaar card, the original Transfer Certificate (TC), and one passport size photo of the student.'),
 ('Is SACCER an English-medium school?',
  'Yes. The medium of instruction is English, and special care is taken to help students speak it with confidence.'),
 ('What are the school timings?',
  'Classes from KG to IX run from 8:50 AM to 3:40 PM.'),
 ('Is there a school bus?',
  'Yes. The morning bus runs from Alankottai to Pulluvilai with 17 stops, including Rajakkamangalam, Eathamozhy, Ponnappanadar Colony, Punnainagar and Konam. Call or WhatsApp +91 90424 73089 for the time at your stop.'),
 ('Where is the school?',
  'East Pulluvilai, Erumbukadu, Nagercoil 629004, in Kanyakumari district, Tamil Nadu.'),
 ('What does SACCER stand for?',
  'South Asian Community Centre for Education and Research, the non-profit educational trust that runs the school.'),
]

# AI assistants and AI search. Remove a name to stop allowing it by name.
AI_SEARCH = ['OAI-SearchBot', 'ChatGPT-User', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot',
 'Perplexity-User', 'DuckAssistBot']
# These collect data for training AI. They may read the pages, but not the students' event photos.
AI_TRAINING = ['GPTBot', 'ClaudeBot', 'Google-Extended', 'Applebot-Extended', 'CCBot', 'meta-externalagent']
STUDENT_PHOTOS = ['/assets/images/events/', '/assets/images/blog/']

# Descriptions for images that have none
ALT = {
 'assets/images/gallery/4.jpg': 'School library',
 'assets/images/gallery/5.jpg': 'School laboratory',
 'assets/images/gallery/6.jpg': 'Drinking water facility',
 'assets/images/gallery/7.jpg': 'School bus',
 'assets/images/gallery/8.jpg': 'CCTV camera',
 'assets/images/resource/news-1.jpg': 'Christmas celebration at school',
 'assets/images/resource/news-2.jpg': 'Students on Mangrove Day',
 'assets/images/resource/news-3.jpg': 'Students on the nursery visit',
 'assets/images/events/gallery/bicycle-day/1.webp': 'Bicycle Day at school',
 'assets/images/events/gallery/mangrove-days/1.webp': 'Student planting mangrove saplings',
 'assets/images/logo.png': 'SACCER School, Nagercoil',
 'assets/images/aspira.jpg': 'Aspira Technology',
}

def fill_alt(text):
    def fix(match):
        tag = match.group(0)
        src = re.search(r'src="([^"]*)"', tag)
        if src and src.group(1) in ALT:
            tag = re.sub(r'alt="\s*"', 'alt="%s"' % ALT[src.group(1)], tag)
        return tag
    return re.sub(r'<img\b[^>]*>', fix, text)

def structured_data(name, url, title, desc):
    school_ref = {'@id': SITE + '/#school'}
    page = {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': title, 'description': desc,
     'inLanguage': 'en-IN', 'isPartOf': {'@id': SITE + '/#website'}, 'about': school_ref}
    graph = [page]
    if name == 'index.html':
        graph = [SCHOOL, {'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/',
         'name': 'SACCER Matriculation School', 'alternateName': 'SACCER School',
         'inLanguage': 'en-IN', 'publisher': school_ref}, page]
    else:
        page['breadcrumb'] = {'@id': url + '#breadcrumb'}
        graph.append({'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
         {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
         {'@type': 'ListItem', 'position': 2, 'name': title.split(' | ')[0], 'item': url}]})
    if name == 'contact.html':
        page['@type'] = 'ContactPage'
        graph.append(SCHOOL)
    if name == 'aboutthe-school.html':
        page['@type'] = 'AboutPage'
    if name == 'admission-policies.html':
        graph.append({'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
         {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]})
    return {'@context': 'https://schema.org', '@graph': graph}

def between(text, start, end, block):
    return re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda m: block, text, count=1, flags=re.S)

def static_part(text, div_id, part):
    """Put the menu or footer inside the page, for crawlers that do not run JavaScript.
    script.js still loads the latest header.html and footer.html for visitors."""
    start, end = '<!-- %s start -->' % div_id, '<!-- %s end -->' % div_id
    block = start + '\n' + part.strip() + '\n' + end
    if start in text:
        return between(text, start, end, block)
    empty = '<div id="%s"></div>' % div_id
    return text.replace(empty, '<div id="%s">%s</div>' % (div_id, block), 1)

FAQ_CSS = '''<style>
.faq { padding: 70px 0 80px; background: #fff; }
.faq h2 { margin: 0 0 28px; color: #30590c; font-family: Arial, sans-serif; font-size: clamp(26px, 3vw, 38px); font-weight: 700; line-height: 1.2; text-transform: uppercase; }
.faq-list { max-width: 900px; }
.faq details { border-bottom: 1px solid #cfd8c6; }
.faq summary { display: flex; align-items: center; justify-content: space-between; gap: 20px; padding: 20px 0; color: #22310f; font-size: 19px; font-weight: 600; line-height: 1.4; cursor: pointer; list-style: none; }
.faq summary::-webkit-details-marker { display: none; }
.faq summary::after { content: '+'; flex: none; width: 34px; height: 34px; border-radius: 50%; background: #30590c; color: #fff; font-size: 24px; font-weight: 400; line-height: 33px; text-align: center; }
.faq details[open] summary::after { content: '\\2212'; background: #ffc107; color: #22310f; }
.faq summary:focus-visible { outline: 3px solid #ffc107; outline-offset: 3px; }
.faq p { margin: 0; padding: 0 54px 22px 0; color: #373737; font-size: 17px; line-height: 1.65; }
</style>'''

def add_faq(text):
    items = '\n'.join('<details%s><summary>%s</summary><p>%s</p></details>' %
     (' open' if i == 0 else '', html.escape(q), html.escape(a)) for i, (q, a) in enumerate(FAQ))
    block = '<!-- FAQ start -->\n%s\n<section class="faq" id="faq"><div class="auto-container">\n<h2>Questions parents ask</h2>\n<div class="faq-list">\n%s\n</div>\n</div></section>\n<!-- FAQ end -->' % (FAQ_CSS, items)
    if '<!-- FAQ start -->' in text:
        return between(text, '<!-- FAQ start -->', '<!-- FAQ end -->', block)
    form = re.search(r'<section class="admission-section"[^>]*>.*?</section>', text, re.S)
    if not form:
        print('FAQ not added: admission form section not found')
        return text
    return text[:form.end()] + '\n' + block + text[form.end():]

def lazy_images(text):
    """Load pictures lower on the page only when they are needed."""
    def fix(match):
        tag = match.group(0)
        if 'loading=' in tag or 'fetchpriority' in tag or 'logo.png' in tag:
            return tag
        return tag.replace('<img', '<img loading="lazy"', 1)
    head, sep, body = text.partition('<body')
    parts = re.split(r'(<script\b.*?</script>)', body, flags=re.S)
    return head + sep + ''.join(p if p.startswith('<script') else re.sub(r'<img\b[^>]*>', fix, p) for p in parts)

def seo_block(name, title, desc):
    url = SITE + '/' + ('' if name == 'index.html' else name)
    t, d = html.escape(title), html.escape(desc)
    lines = [START, '<title>%s</title>' % t,
     '<meta name="description" content="%s">' % d,
     '<link rel="canonical" href="%s">' % url,
     '<meta property="og:type" content="website">',
     '<meta property="og:site_name" content="SACCER Matriculation School">',
     '<meta property="og:title" content="%s">' % t,
     '<meta property="og:description" content="%s">' % d,
     '<meta property="og:url" content="%s">' % url,
     '<meta property="og:image" content="%s">' % SHARE_IMAGE,
     '<meta property="og:image:width" content="1200">',
     '<meta property="og:image:height" content="630">',
     '<meta property="og:locale" content="en_IN">',
     '<meta name="twitter:card" content="summary_large_image">',
     '<meta name="robots" content="index, follow, max-image-preview:large">',
     '<meta name="theme-color" content="#30590c">',
     '<link rel="icon" href="favicon.ico" sizes="32x32">',
     '<link rel="icon" href="assets/images/favicon/favicon-96.png" type="image/png" sizes="96x96">',
     '<link rel="apple-touch-icon" href="assets/images/favicon/apple-touch-icon.png">',
     '<link rel="manifest" href="site.webmanifest">']
    if GOOGLE_VERIFICATION:
        lines.append('<meta name="google-site-verification" content="%s">' % html.escape(GOOGLE_VERIFICATION))
    lines.append('<script type="application/ld+json">\n%s\n</script>' %
     json.dumps(structured_data(name, url, title, desc), indent=1, ensure_ascii=False))
    lines.append(END)
    return '\n'.join(lines)

def read(name):
    with open(name, encoding='utf-8', newline='') as f:
        return f.read()

def write(name, text):
    with open(name, 'w', encoding='utf-8', newline='') as f:
        f.write(text)

if not os.path.exists('index.html') or not os.path.isdir('assets'):
    raise SystemExit('Run this inside the saccer project folder (where index.html is).')

for name in ('header.html', 'footer.html'):
    if os.path.exists(name):
        write(name, fill_alt(read(name)))
header = read('header.html')
footer = read('footer.html')
found = re.search(r'<footer\b.*?</footer>', footer, re.S)
footer = found.group(0) if found else footer

done = []
for name, (title, desc) in PAGES.items():
    if not os.path.exists(name):
        print('Skipped, not found:', name)
        continue
    text = read(name)
    block = seo_block(name, title, desc)
    if START in text:
        text = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: block, text, count=1, flags=re.S)
    elif re.search(r'<title>.*?</title>', text, re.S):
        text = re.sub(r'<title>.*?</title>', lambda m: block, text, count=1, flags=re.S)
        text = re.sub(r'[ \t]*<link rel="shortcut icon"[^>]*>\r?\n?', '', text)
    else:
        print('Skipped, no <title>:', name)
        continue
    text = re.sub(r'<html\s*>', '<html lang="en">', text, count=1)
    text = text.replace(', maximum-scale=1.0, user-scalable=0', '')  # let people zoom in
    if name == 'admission-policies.html':
        text = add_faq(text)
    text = lazy_images(fill_alt(text))
    text = static_part(text, 'main-header-placeholder', header)
    text = static_part(text, 'footer-placeholder', footer)
    write(name, text)
    done.append(name)

# The previous company's blank template page should not appear in search.
if os.path.exists('boiler.html'):
    text = read('boiler.html')
    if 'noindex' not in text:
        write('boiler.html', text.replace('<head>', '<head>\n<meta name="robots" content="noindex">', 1))

today = date.today().isoformat()
urls = ''.join('  <url><loc>%s/%s</loc><lastmod>%s</lastmod></url>\n' % (SITE, '' if n == 'index.html' else n, today)
               for n in done if n not in NOT_IN_SITEMAP)
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)
robots = ['# Search engines: everything is open', 'User-agent: *', 'Allow: /', '',
 '# AI assistants and AI search: welcome']
robots += ['User-agent: ' + bot for bot in AI_SEARCH] + ['Allow: /', '',
 '# AI training: pages are open, student photos are not']
robots += ['User-agent: ' + bot for bot in AI_TRAINING] + ['Allow: /'] + ['Disallow: ' + p for p in STUDENT_PHOTOS] + ['',
 'Sitemap: %s/sitemap.xml' % SITE, '']
write('robots.txt', '\n'.join(robots))

# A plain summary for AI assistants
llms = ['# SACCER Matriculation School', '',
 '> English-medium matriculation school in Erumbukadu, Nagercoil, Kanyakumari district, Tamil Nadu, India. Pre-KG to Class 10. Founded in 2003.', '',
 'SACCER stands for South Asian Community Centre for Education and Research, the non-profit educational trust that runs the school. Its tagline is "a green school for future leaders".', '',
 '- Address: East Pulluvilai, Erumbukadu, Nagercoil 629004, Tamil Nadu, India',
 '- Phone and WhatsApp: +91 90424 73089', '- Landline: 04652-290295',
 '- Email: saccer.matric@gmail.com', '', '## Common questions', '']
for q, a in FAQ:
    llms += ['### ' + q, a, '']
llms += ['## Pages', '']
llms += ['- [%s](%s/%s): %s' % (PAGES[n][0].split(' | ')[0], SITE, '' if n == 'index.html' else n, PAGES[n][1])
 for n in done if n not in NOT_IN_SITEMAP]
write('llms.txt', '\n'.join(llms) + '\n')

icons = 'assets/images/favicon/'
write('site.webmanifest', json.dumps({'name': 'SACCER Matriculation School', 'short_name': 'SACCER School',
 'start_url': '/', 'display': 'browser', 'background_color': '#ffffff', 'theme_color': '#30590c',
 'icons': [{'src': icons + 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
  {'src': icons + 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
  {'src': icons + 'icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, indent=1) + '\n')

write('404.html', '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>Page not found | SACCER Matriculation School</title>
<link rel="icon" href="/favicon.ico" sizes="32x32">
<style>
body { margin: 0; min-height: 100vh; display: grid; place-items: center; background: #30590c; color: #fff; font: 18px/1.6 Roboto, Arial, sans-serif; text-align: center; }
main { padding: 32px 22px; max-width: 540px; }
img { width: 110px; height: 110px; }
h1 { margin: 18px 0 10px; font: 700 34px/1.2 Arial, sans-serif; }
a { display: inline-block; margin: 8px 6px 0; padding: 13px 24px; border-radius: 50px; background: #ffc107; color: #22310f; font-weight: 700; text-decoration: none; }
a + a { background: none; color: #fff; box-shadow: inset 0 0 0 2px #fff; }
a:focus-visible { outline: 3px solid #fff; outline-offset: 3px; }
</style>
</head>
<body>
<main>
<img src="/assets/images/favicon/icon-192.png" alt="">
<h1>We could not find that page</h1>
<p>The link may be old or mistyped. Start from the home page, or send us an admission enquiry.</p>
<a href="/">Go to home page</a><a href="/admission-policies.html">Admissions</a>
</main>
</body>
</html>
''')

missing = [f for f in ('favicon.ico', icons + 'favicon-96.png', icons + 'apple-touch-icon.png', icons + 'icon-192.png',
 icons + 'icon-512.png', icons + 'icon-maskable-512.png', 'assets/images/share.jpg') if not os.path.exists(f)]
print('Updated %d pages' % len(done))
print('Created sitemap.xml, robots.txt, llms.txt, site.webmanifest and 404.html')
if missing:
    print('MISSING FILES, please add:', ', '.join(missing))

# Rebuild the blog too, so its menu, footer and sitemap entries stay up to date
if os.path.exists('blog.py'):
    import sys
    sys.dont_write_bytecode = True
    import blog
    blog.build()
