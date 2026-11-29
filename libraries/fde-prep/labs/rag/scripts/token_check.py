"""How many real model tokens are our 'words'? And does any chunk exceed the model's 512-token window?"""
import statistics as st

from larkdocs.chunking import chunk_corpus, n_words
from larkdocs.embed import Embedder
from larkdocs.ingest import load_corpus

emb = Embedder()
tok = emb.model.model.tokenizer          # the HF `tokenizers` object fastembed loaded with the model
tok.no_truncation()                      # fastembed truncates at 512; turn it off to see true lengths
docs = load_corpus("data/corpus")
for name, kw in [("fixed", dict(size=200, overlap=40)), ("heading", dict(max_words=200)),
                 ("fixed", dict(size=600, overlap=0))]:
    cs = chunk_corpus(docs, name, **kw)
    toks = [len(tok.encode(c.text).ids) for c in cs]
    ratio = sum(toks) / sum(n_words(c.text) for c in cs)
    print(f"{name} {kw}: chunks={len(cs)} median_tokens={st.median(toks)} max_tokens={max(toks)} "
          f"tokens_per_word={ratio:.2f} over_512={sum(t > 512 for t in toks)}")
