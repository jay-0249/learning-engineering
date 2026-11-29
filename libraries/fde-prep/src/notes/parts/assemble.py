import re,sys
def sect(html,sid):
    i=html.index(f'<section class="pg" id="{sid}"'); j=html.index('</section>',i)+len('</section>'); return html[i:j]
def insert_after(body,after,frag):
    i=body.index(f'<section class="pg" id="{after}"'); j=body.index('</section>',i)+len('</section>'); return body[:j]+"\n\n"+frag+body[j:]
def head_of(deep,css_first):
    lines=deep.split("\n"); k=lines.index(css_first); return "\n".join(lines[:k])+"\n"
