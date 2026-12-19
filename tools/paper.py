"""Prints the day's paper: headlines and short excerpts from public RSS feeds, grouped by section.
Runs on GitHub Actions every few hours and publishes paper.json to the 'paper' branch."""
import json, re, html, sys, time, datetime, email.utils, urllib.request
import xml.etree.ElementTree as ET

FEEDS = {
 'india': [('https://www.thehindu.com/news/national/feeder/default.rss', 'The Hindu'),
           ('https://indianexpress.com/section/india/feed/', 'Indian Express'),
           ('https://feeds.feedburner.com/ndtvnews-india-news', 'NDTV'),
           ('https://www.livemint.com/rss/news', 'Mint')],
 'world': [('https://feeds.bbci.co.uk/news/world/rss.xml', 'BBC'),
           ('https://www.aljazeera.com/xml/rss/all.xml', 'Al Jazeera'),
           ('https://www.thehindu.com/news/international/feeder/default.rss', 'The Hindu'),
           ('https://indianexpress.com/section/world/feed/', 'Indian Express')],
 'politics': [('https://indianexpress.com/section/political-pulse/feed/', 'Indian Express'),
              ('https://www.livemint.com/rss/politics', 'Mint'),
              ('https://www.thehindu.com/news/national/feeder/default.rss?politics', 'The Hindu'),
              ('https://www.business-standard.com/rss/politics-155.rss', 'Business Standard')],
 'economy': [('https://www.thehindu.com/business/Economy/feeder/default.rss', 'The Hindu'),
             ('https://www.livemint.com/rss/economy', 'Mint'),
             ('https://indianexpress.com/section/business/economy/feed/', 'Indian Express'),
             ('https://www.business-standard.com/rss/economy-102.rss', 'Business Standard')],
 'science': [('https://www.thehindu.com/sci-tech/science/feeder/default.rss', 'The Hindu'),
             ('https://www.sciencedaily.com/rss/top/science.xml', 'ScienceDaily'),
             ('https://www.nasa.gov/news-release/feed/', 'NASA'),
             ('https://www.downtoearth.org.in/rss/science-technology', 'Down To Earth')],
 'tech': [('https://www.thehindu.com/sci-tech/technology/feeder/default.rss', 'The Hindu'),
          ('https://feeds.arstechnica.com/arstechnica/index', 'Ars Technica'),
          ('https://www.theverge.com/rss/index.xml', 'The Verge'),
          ('https://indianexpress.com/section/technology/feed/', 'Indian Express')],
 'medical': [('https://www.thehindu.com/sci-tech/health/feeder/default.rss', 'The Hindu'),
             ('https://www.who.int/rss-feeds/news-english.xml', 'WHO'),
             ('https://www.sciencedaily.com/rss/health_medicine.xml', 'ScienceDaily'),
             ('https://medicalxpress.com/rss-feed/', 'Medical Xpress'),
             ('https://indianexpress.com/section/lifestyle/health/feed/', 'Indian Express')],
 'sports': [('https://www.thehindu.com/sport/feeder/default.rss', 'The Hindu'),
            ('https://feeds.bbci.co.uk/sport/rss.xml', 'BBC Sport'),
            ('https://www.espncricinfo.com/rss/content/story/feeds/0.xml', 'ESPNcricinfo'),
            ('https://indianexpress.com/section/sports/feed/', 'Indian Express')],
 'society': [('https://www.thehindu.com/sci-tech/energy-and-environment/feeder/default.rss', 'The Hindu'),
             ('https://www.downtoearth.org.in/rss/environment', 'Down To Earth'),
             ('https://www.thehindu.com/society/feeder/default.rss', 'The Hindu'),
             ('https://indianexpress.com/section/lifestyle/feed/', 'Indian Express')],
 'hindi': [('https://feeds.bbci.co.uk/hindi/rss.xml', 'BBC Hindi'),
           ('https://www.amarujala.com/rss/breaking-news.xml', 'Amar Ujala'),
           ('https://navbharattimes.indiatimes.com/rssfeedsdefault.cms', 'Navbharat Times'),
           ('https://www.livehindustan.com/rss/national', 'Hindustan')],
 'kanpur': [('https://www.amarujala.com/rss/kanpur.xml', 'Amar Ujala'),
            ('https://www.amarujala.com/rss/uttar-pradesh/kanpur.xml', 'Amar Ujala'),
            ('https://www.livehindustan.com/rss/uttar-pradesh/kanpur', 'Hindustan'),
            ('https://timesofindia.indiatimes.com/rssfeeds/-2128816762.cms', 'Times of India'),
            ('https://www.thehindu.com/news/national/other-states/feeder/default.rss', 'The Hindu')],
}
KANPUR = re.compile(r'kanpur|कानपुर|uttar pradesh|उत्तर प्रदेश|lucknow|लखनऊ|\bUP\b|यूपी', re.I)
UA = 'Mozilla/5.0 (compatible; KhidkiPaper/1.0; +https://github.com)'
NOW = time.time() * 1000

def fetch(u):
    req = urllib.request.Request(u, headers={'User-Agent': UA, 'Accept': 'application/rss+xml, application/atom+xml, application/xml, text/xml, */*'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()

def clean(s, n=230):
    s = html.unescape(html.unescape(re.sub(r'<[^>]+>', ' ', s or '')))
    s = re.sub(r'\s+', ' ', s).strip()
    if len(s) > n:
        s = s[:n].rsplit(' ', 1)[0].rstrip(',;:.') + '…'
    return s

def when(s):
    if not s:
        return None
    s = s.strip()
    try:
        return int(email.utils.parsedate_to_datetime(s).timestamp() * 1000)
    except Exception:
        pass
    try:
        return int(datetime.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() * 1000)
    except Exception:
        return None

def parse(raw):
    out = []
    try:
        root = ET.fromstring(raw)
        A = '{http://www.w3.org/2005/Atom}'
        for it in root.iter('item'):
            out.append((it.findtext('title'), it.findtext('link') or it.findtext('guid'), it.findtext('description') or it.findtext('{http://purl.org/rss/1.0/modules/content/}encoded'), it.findtext('pubDate') or it.findtext('{http://purl.org/dc/elements/1.1/}date')))
        for it in root.iter(A + 'entry'):
            link = next((l.get('href') for l in it.findall(A + 'link') if l.get('rel') in (None, 'alternate')), None)
            out.append((it.findtext(A + 'title'), link, it.findtext(A + 'summary') or it.findtext(A + 'content'), it.findtext(A + 'updated') or it.findtext(A + 'published')))
    except ET.ParseError:
        t = raw.decode('utf-8', 'replace')
        for m in re.finditer(r'<item\b.*?</item>', t, re.S):
            b = m.group(0)
            g = lambda tag: (re.search(rf'<{tag}[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{tag}>', b, re.S) or [None, None])[1]
            out.append((g('title'), g('link'), g('description'), g('pubDate')))
    return out

def main():
    paper, ok = {}, {}
    for sec, feeds in FEEDS.items():
        seen, rows = set(), []
        for url, src in feeds:
            try:
                got = parse(fetch(url))
                ok[url] = len(got)
            except Exception as e:
                ok[url] = 'failed: ' + type(e).__name__
                continue
            n = 0
            for title, link, desc, date in got:
                h = clean(title, 200)
                if not h or not link:
                    continue
                key = re.sub(r'\W+', '', h.lower())[:60]
                if key in seen:
                    continue
                t = when(date)
                if t and NOW - t > 4 * 864e5:
                    continue
                if sec == 'kanpur' and 'other-states' in url and not KANPUR.search(h + ' ' + (desc or '')):
                    continue
                x = clean(desc)
                if x and re.sub(r'\W+', '', x.lower()).startswith(key[:40]):
                    x = ''
                seen.add(key)
                rows.append({'h': h, 'x': x, 'u': link.strip(), 'src': src, 't': t})
                n += 1
                if n >= 6:
                    break
        rows.sort(key=lambda r: -(r['t'] or 0))
        if rows:
            paper[sec] = rows[:10]
    json.dump({'at': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), 's': paper, 'feeds': ok}, sys.stdout, ensure_ascii=False)
    print(file=sys.stderr)
    for u, c in ok.items():
        print(c, u, file=sys.stderr)
    if sum(len(v) for v in paper.values()) < 10:
        sys.exit('Too few stories; keeping yesterday\'s paper.')

main()
