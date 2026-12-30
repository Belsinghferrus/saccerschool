"""Adds SEO tags to every page. Safe to run more than once.
Run inside the project folder:  python3 seo.py
"""
import html, json, os, re
from datetime import date

SITE = 'https://saccerschool.org'
SHARE_IMAGE = SITE + '/assets/images/share.webp'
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
 'eventsgallery.html': ('Event Photo Gallery | SACCER School, Nagercoil',
  'Photos from events at SACCER Matriculation School, Erumbukadu, Nagercoil.'),
}
NOT_IN_SITEMAP = ['eventsgallery.html']  # it only shows photos chosen from the Events page

SCHOOL = {
 '@context': 'https://schema.org', '@type': 'School', '@id': SITE + '/#school',
 'name': 'SACCER Matriculation School',
 'alternateName': ['SACCER School', 'SACCER Matric School'],
 'url': SITE + '/', 'logo': SITE + '/assets/images/logo.png', 'image': SHARE_IMAGE,
 'slogan': 'A green school for future leaders',
 'foundingDate': '2003',
 'telephone': '+91 90424 73089', 'email': 'saccer.matric@gmail.com',
 'address': {'@type': 'PostalAddress', 'streetAddress': 'East Pulluvilai, Erumbukadu',
  'addressLocality': 'Nagercoil', 'addressRegion': 'Tamil Nadu', 'postalCode': '629004', 'addressCountry': 'IN'},
}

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
     '<link rel="icon" href="assets/images/favicon.png" type="image/png">']
    if name == 'index.html':
        lines.append('<script type="application/ld+json">\n%s\n</script>' % json.dumps(SCHOOL, indent=1, ensure_ascii=False))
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
    write(name, fill_alt(text))
    done.append(name)

for name in ('header.html', 'footer.html'):
    if os.path.exists(name):
        write(name, fill_alt(read(name)))

today = date.today().isoformat()
urls = ''.join('  <url><loc>%s/%s</loc><lastmod>%s</lastmod></url>\n' % (SITE, '' if n == 'index.html' else n, today)
               for n in done if n not in NOT_IN_SITEMAP)
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)
write('robots.txt', 'User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % SITE)
print('Updated %d pages, sitemap.xml and robots.txt' % len(done))