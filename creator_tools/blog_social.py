"""Provider-neutral social links; no SDKs, cookies, or writes to platforms."""
from html import escape
from urllib.parse import urlsplit, urlencode


def https_url(value):
    if not isinstance(value, str) or not value.startswith('https://') or any(c.isspace() or ord(c) < 32 or c == '\\' for c in value):
        raise ValueError('social URLs must be absolute HTTPS URLs')
    u = urlsplit(value)
    if not u.hostname or u.username is not None or u.password is not None:
        raise ValueError('social URL must have a host and no credentials')
    _ = u.port
    return value


def validate_social(site):
    if 'base_url' in site:
        base = urlsplit(https_url(site['base_url']))
        if base.query or base.fragment:
            raise ValueError('base_url must be a publication root without query or fragment')
    for obj in [site, *site['posts']]:
        if 'social' not in obj:
            continue
        links = obj['social']
        if not isinstance(links, list):
            raise ValueError('social must be a list of {label, url} links')
        for link in links:
            if not isinstance(link, dict) or set(link) != {'label', 'url'} or not isinstance(link['label'], str) or not link['label'].strip():
                raise ValueError('social link needs a label and url')
            https_url(link['url'])


def social_links(obj, heading):
    links = ''.join(f'<a href="{escape(link["url"], quote=True)}" rel="noreferrer">{escape(link["label"])}</a>' for link in obj.get('social', []))
    return f'<nav class="publication-links" aria-label="{heading}"><b>{heading}</b> {links}</nav>' if links else ''


def canonical(site, post):
    return site['base_url'].rstrip('/')+'/posts/'+post['slug']+'/index.html' if 'base_url' in site else None


def social_head(site, post):
    url = canonical(site, post)
    if not url:
        return ''
    fields = {'og:type': 'article', 'og:title': post['title'], 'og:description': post['dek'], 'og:site_name': site['title'], 'og:url': url}
    tags = ''.join(f'<meta property="{k}" content="{escape(v, quote=True)}">' for k,v in fields.items())
    return tags+f'<meta name="twitter:card" content="summary"><link rel="canonical" href="{escape(url, quote=True)}">'


def article_social(site, post):
    links = social_links(post, 'Elsewhere')
    url = canonical(site, post)
    if not url:
        return links
    targets = [('X / Twitter','https://twitter.com/intent/tweet?'+urlencode({'url':url,'text':post['title']})), ('LinkedIn','https://www.linkedin.com/sharing/share-offsite/?'+urlencode({'url':url}))]
    actions = ''.join(f'<a href="{escape(dest)}" rel="noreferrer">{name}</a>' for name,dest in targets)
    return links + f'<details class="publication-links"><summary>Share this article</summary>{actions}<label>Link for any app <input readonly value="{escape(url, quote=True)}"></label></details>'
