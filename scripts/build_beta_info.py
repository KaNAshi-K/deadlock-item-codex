"""Build a local-only, fail-closed beta information preview without third-party data."""
import argparse
import html
import json
from pathlib import Path
from scripts.build_release_preview import _outside

# Switches are independent; content with unqualified rights cannot be enabled.
FEATURES = {
    'about': ('about.html', 'About', 'An independent, non-commercial Deadlock Codex beta is being prepared. This preview is not affiliated with or endorsed by Valve.'),
    'attribution': ('attribution.html', 'Attribution', 'Deadlock is a Valve game. No third-party game assets or datasets are included in this information-only preview.'),
    'contact': ('contact.html', 'Contact', 'Contact the project owner at kanashiux@gmail.com.'),
    'removal': ('removal.html', 'Content removal', 'To request review or removal, email kanashiux@gmail.com with the URL, material, your relationship to it, and an explanation. The owner will review requests; submission does not establish a license or guarantee a response time.'),
}
BLOCKED = frozenset(('items', 'heroes', 'build-lab', 'rankings', 'advisor', 'combat', 'meta', 'map', 'learn'))

def build(output, enabled):
    enabled = set(enabled)
    if enabled - FEATURES.keys():
        raise ValueError('Unknown or unqualified feature: ' + ', '.join(sorted(enabled - FEATURES.keys())))
    root = _outside(output)
    if root.exists() or not root.parent.is_dir():
        raise ValueError('Output must be a new directory with an existing parent')
    links = ''.join(f'<li><a href="{FEATURES[k][0]}">{html.escape(FEATURES[k][1])}</a></li>' for k in sorted(enabled))
    def page(title, body):
        return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'</title><body><main><h1>'+html.escape(title)+'</h1>'+body+'<p><a href="index.html">Home</a></p></main></body></html>\n').encode()
    files = {'index.html':page('Local beta preparation', '<p>Local review only. Not authorized for publication.</p><nav aria-label="Information pages"><ul>'+links+'</ul></nav>')}
    for key in sorted(enabled):
        path,title,content=FEATURES[key];files[path]=page(title,'<p>'+html.escape(content)+'</p>')
    root.mkdir()
    for name,data in files.items(): (root/name).write_bytes(data)
    return sorted(files)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True);p.add_argument('--enable',action='append',default=[],choices=sorted(FEATURES));a=p.parse_args()
    print(json.dumps(build(a.output,a.enable)))
if __name__=='__main__':main()
