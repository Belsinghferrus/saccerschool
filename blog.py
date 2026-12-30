"""Makes the school blog. Run inside the project folder:  python3 blog.py

To write a post:
1. Make a text file in the blog folder, such as  blog/sports-day-2027.txt
2. Put its photos in  assets/images/blog/sports-day-2027/  as 1.jpg, 2.jpg, 3.jpg ...
   The first photo is the main one, and the one WhatsApp shows.
3. Run  python3 blog.py

The text file looks like this:

title: Sports Day 2027
date: 2027-01-26
summary: One sentence that appears on the blog and on WhatsApp.
---
Write here. Leave an empty line between paragraphs.

## A small heading

- a list item

Add a line  draft: yes  above the --- to keep a post hidden.
"""
import glob, html, json, os, re, shutil, subprocess
from datetime import datetime
from urllib.parse import quote

SITE = 'https://saccerschool.org'
MAX_SIDE = 1600       # photos larger than this are made smaller
MAX_BYTES = 450000
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
 'September', 'October', 'November', 'December']
MADE_BY = '<!-- Made by blog.py. Edit the text file in the blog folder, not this page. -->'

def read(name):
    with open(name, encoding='utf-8-sig') as f:
        return f.read()

def write(name, text):
    with open(name, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)

def esc(text):
    return html.escape(str(text), quote=True)

def number_order(path):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r'(\d+)', os.path.basename(path))]

def shrink(path):
    """Make a large JPG photo smaller, using the Mac's own tool or Pillow."""
    if not path.lower().endswith(('.jpg', '.jpeg')) or os.path.getsize(path) <= MAX_BYTES:
        return
    small = path + '.tmp.jpg'
    try:
        if shutil.which('sips'):
            subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '75', '-Z', str(MAX_SIDE),
             path, '--out', small], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            from PIL import Image, ImageOps
            picture = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
            picture.thumbnail((MAX_SIDE, MAX_SIDE))
            picture.save(small, quality=75, optimize=True)
        if 0 < os.path.getsize(small) < os.path.getsize(path):
            os.replace(small, path)
            print('  Made smaller:', path)
    except Exception:
        print('  Could not shrink %s. Please make it smaller yourself (under 500 KB).' % path)
    finally:
        if os.path.exists(small):
            os.remove(small)

def photos_for(slug):
    folder = 'assets/images/blog/' + slug
    found = []
    for path in sorted(glob.glob(folder + '/*'), key=number_order):
        path = path.replace(os.sep, '/')
        if path.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            shrink(path)
            found.append(path)
        elif path.lower().endswith(('.heic', '.heif')):
            print('  Skipped %s. Save it as JPG first.' % path)
    return found

def load(path):
    slug = os.path.splitext(os.path.basename(path))[0]
    if not re.match(r'^[a-z0-9]+(-[a-z0-9]+)*$', slug):
        print('SKIPPED %s: name the file with small letters, numbers and dashes, like sports-day-2027.txt' % path)
        return None
    head, line, body = read(path).replace('\r\n', '\n').partition('\n---')
    info = {}
    for row in head.split('\n'):
        if ':' in row:
            key, value = row.split(':', 1)
            info[key.strip().lower()] = value.strip()
    if info.get('draft', '').lower() in ('yes', 'true'):
        print('Draft, not published: ' + path)
        return None
    try:
        date = datetime.strptime(info.get('date', ''), '%Y-%m-%d')
    except ValueError:
        date = None
    problems = [text for bad, text in (
     (not line, 'the --- line is missing'), (not info.get('title'), 'add a title'),
     (not date, 'write the date like 2027-01-26'), (not body.strip(' -\n'), 'there is no text below the ---')) if bad]
    if problems:
        print('SKIPPED %s: %s' % (path, '; '.join(problems)))
        return None
    photos = photos_for(slug)
    if not photos:
        print('  No photos for %s. WhatsApp will show the school gate.' % slug)
    body = body.lstrip('-').strip()
    first = next((p for p in re.split(r'\n\s*\n', body) if not p.startswith(('#', '-'))), info['title'])
    summary = info.get('summary') or re.sub(r'\s+', ' ', first)[:150]
    return {'slug': slug, 'file': 'blog-%s.html' % slug, 'title': info['title'], 'date': date, 'summary': summary,
     'body': body, 'photos': photos, 'day': '%d %s %d' % (date.day, MONTHS[date.month - 1], date.year)}

def body_html(text):
    out = []
    for block in re.split(r'\n\s*\n', text):
        items = []
        def close():
            if items:
                out.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % esc(i) for i in items))
                items.clear()
        lines = []
        def flush():
            if lines:
                out.append('<p>%s</p>' % '<br>'.join(esc(l) for l in lines))
                lines.clear()
        for row in block.strip().split('\n'):
            row = row.strip()
            if row.startswith('## '):
                close(); flush(); out.append('<h2>%s</h2>' % esc(row[3:]))
            elif row.startswith('- '):
                flush(); items.append(row[2:])
            elif row:
                close(); lines.append(row)
        close(); flush()
    return '\n'.join(out)

def page(name, title, desc, image, content, data, kind='website', extra=''):
    url = SITE + '/' + name
    header = read('header.html').strip()
    footer = read('footer.html')
    found = re.search(r'<footer\b.*?</footer>', footer, re.S)
    footer = found.group(0) if found else footer
    t, d = esc(title), esc(desc)
    scripts = ['jquery.js', 'popper.min.js', 'bootstrap.min.js', 'appear.js', 'parallax.min.js', 'tilt.jquery.min.js',
     'jquery.paroller.min.js', 'wow.js', 'swiper.min.js', 'backtotop.js', 'odometer.js', 'parallax-scroll.js', 'gsap.min.js',
     'SplitText.min.js', 'ScrollTrigger.min.js', 'ScrollToPlugin.min.js', 'ScrollSmoother.min.js', 'isotope.js',
     'jquery.marquee.min.js', 'validate.js', 'typeit.js', 'magnific-popup.min.js', 'nav-tool.js', 'jquery-ui.js',
     'element-in-view.js', 'color-settings.js', 'script.js', 'chat.js', 'blog.js']
    write(name, '''<!DOCTYPE html>
<html lang="en">
%s
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">
<meta property="og:type" content="%s">
<meta property="og:site_name" content="SACCER Matriculation School">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:url" content="%s">
<meta property="og:image" content="%s">
<meta property="og:locale" content="en_IN">
%s<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#30590c">
<link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="icon" href="assets/images/favicon/favicon-96.png" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="assets/images/favicon/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<script type="application/ld+json">
%s
</script>
<link href="assets/css/bootstrap.css" rel="stylesheet">
<link href="assets/css/style.css" rel="stylesheet">
<link href="assets/css/meanmenu.min.css" rel="stylesheet">
<link href="assets/css/responsive.css" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400..700&display=swap" rel="stylesheet">
<link id="theme-color-file" href="assets/css/color-themes/default-color.css" rel="stylesheet">
<link href="assets/css/saccer.css" rel="stylesheet">
<link href="assets/css/blog.css" rel="stylesheet">
</head>
<body>
<div class="page-wrapper">
<div id="main-header-placeholder">%s</div>
<div class="main-content-wrapper">
%s
</div>
<div id="footer-placeholder">%s</div>
</div>
<div class="progress-wrap">
<svg class="progress-circle svg-content" width="100%%" height="100%%" viewBox="-1 -1 102 102">
<path d="M50,1 a49,49 0 0,1 0,98 a49,49 0 0,1 0,-98" />
</svg>
</div>
%s
</body>
</html>
''' % (MADE_BY, t, d, url, kind, t, d, url, SITE + '/' + quote(image), extra,
     json.dumps(data, indent=1, ensure_ascii=False).replace('</', '<\\/'), header, content, footer,
     '\n'.join('<script src="assets/js/%s"></script>' % s for s in scripts)))

def card(post, big=False):
    cover = post['photos'][0] if post['photos'] else 'assets/images/share.jpg'
    return '''<article class="post-card%s">
<a href="%s">
<img src="%s" alt="" loading="lazy">
<div>
<time datetime="%s">%s</time>
<h2>%s</h2>
<p>%s</p>
</div>
</a>
</article>''' % (' post-card-big' if big else '', post['file'], esc(quote(cover)), post['date'].strftime('%Y-%m-%d'),
     post['day'], esc(post['title']), esc(post['summary']))

def share_bar(post):
    url = SITE + '/' + post['file']
    return '''<div class="share" data-title="%s" data-url="%s">
<a class="share-wa" href="https://wa.me/?text=%s" target="_blank" rel="noopener"><i class="fa-brands fa-whatsapp" aria-hidden="true"></i> Share on WhatsApp</a>
<a class="share-round" href="https://www.facebook.com/sharer/sharer.php?u=%s" target="_blank" rel="noopener" aria-label="Share on Facebook"><i class="fa-brands fa-facebook-f" aria-hidden="true"></i></a>
<button type="button" class="share-round js-copy" aria-label="Copy link"><i class="fa-solid fa-link" aria-hidden="true"></i></button>
<button type="button" class="share-round js-share" aria-label="More ways to share" hidden><i class="fa-solid fa-share-nodes" aria-hidden="true"></i></button>
<span class="share-status" role="status"></span>
</div>''' % (esc(post['title']), url, quote(post['title'] + '\n' + url, safe=''), quote(url, safe=''))

def build():
    if not os.path.exists('header.html') or not os.path.isdir('assets'):
        raise SystemExit('Run this inside the saccer project folder (where index.html is).')
    posts = [p for p in map(load, sorted(glob.glob('blog/*.txt'))) if p]
    posts.sort(key=lambda p: (p['date'], p['slug']), reverse=True)
    school = {'@type': 'School', '@id': SITE + '/#school', 'name': 'SACCER Matriculation School',
     'url': SITE + '/', 'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/images/logo.png'}}

    # Remove pages of posts that were deleted or turned back into drafts
    keep = {p['file'] for p in posts}
    for old in glob.glob('blog-*.html'):
        if old not in keep and MADE_BY in read(old):
            os.remove(old)
            print('Removed page:', old)

    for i, post in enumerate(posts):
        cover = post['photos'][0] if post['photos'] else 'assets/images/share.jpg'
        iso, url = post['date'].strftime('%Y-%m-%d'), SITE + '/' + post['file']
        others = [p for p in posts if p is not post][:3]
        gallery = ''.join('<img src="%s" alt="%s, photo %d" loading="lazy">' % (esc(quote(p)), esc(post['title']), n)
         for n, p in enumerate(post['photos'][1:], 2))
        content = '''<article class="post">
<header class="post-head"><div class="auto-container">
<a class="post-back" href="blog.html">All posts</a>
<h1>%s</h1>
<time datetime="%s">%s</time>
</div></header>
<div class="auto-container">
<img class="post-cover" src="%s" alt="%s" fetchpriority="high">
<div class="post-body">
%s
%s
</div>
%s
<div class="post-end"><p>Know someone who would enjoy this?</p>
%s</div>
</div>
</article>
%s''' % (esc(post['title']), iso, post['day'], esc(quote(cover)), esc(post['title']), share_bar(post), body_html(post['body']),
         '<div class="post-photos">%s</div>' % gallery if gallery else '', share_bar(post),
         '<section class="post-more"><div class="auto-container"><h2>More from the school</h2><div class="post-grid">%s</div></div></section>'
         % '\n'.join(card(p) for p in others).replace('<h2>', '<h3>').replace('</h2>', '</h3>') if others else '')
        data = {'@context': 'https://schema.org', '@graph': [
         {'@type': 'BlogPosting', 'headline': post['title'], 'description': post['summary'], 'datePublished': iso,
          'image': [SITE + '/' + quote(p) for p in (post['photos'][:3] or [cover])], 'mainEntityOfPage': url,
          'author': school, 'publisher': school, 'inLanguage': 'en-IN'},
         {'@type': 'BreadcrumbList', 'itemListElement': [
          {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
          {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': SITE + '/blog.html'},
          {'@type': 'ListItem', 'position': 3, 'name': post['title'], 'item': url}]}]}
        page(post['file'], post['title'], post['summary'], cover, content, data, 'article',
         '<meta property="article:published_time" content="%s">\n' % iso)

    if posts:
        cards = card(posts[0], True) + ('<div class="post-grid">%s</div>' % '\n'.join(map(card, posts[1:])) if posts[1:] else '')
    else:
        cards = '<p class="post-none">Our first story is on its way. Please check back soon.</p>'
    page('blog.html', 'School Blog: Events and Student Life | SACCER School, Nagercoil',
     'Stories and photos of events, celebrations and student life at SACCER Matriculation School, Erumbukadu, Nagercoil.',
     posts[0]['photos'][0] if posts and posts[0]['photos'] else 'assets/images/share.jpg',
     '''<section class="page-title" style="background-image:url(assets/images/background/3.jpg); padding: 130px 0px;">
<div class="auto-container">
<h1>School Blog</h1>
<ul class="bread-crumb clearfix"><li><a href="index.html">Home</a></li><li>Blog</li></ul>
</div>
</section>
<section class="blog-list"><div class="auto-container">
%s
</div></section>''' % cards,
     {'@context': 'https://schema.org', '@type': 'Blog', '@id': SITE + '/blog.html#blog', 'name': 'SACCER School Blog',
      'url': SITE + '/blog.html', 'publisher': school})

    if os.path.exists('sitemap.xml'):
        text = re.sub(r'  <url><loc>[^<]*/blog(?:-[^<]*)?\.html</loc>.*?</url>\n', '', read('sitemap.xml'))
        rows = [('blog.html', posts[0]['date'])] if posts else []
        rows += [(p['file'], p['date']) for p in posts]
        new = ''.join('  <url><loc>%s/%s</loc><lastmod>%s</lastmod></url>\n' % (SITE, f, d.strftime('%Y-%m-%d')) for f, d in rows)
        write('sitemap.xml', text.replace('</urlset>', new + '</urlset>'))
    print('Blog ready: %d post%s' % (len(posts), '' if len(posts) == 1 else 's'))

if __name__ == '__main__':
    build()
