from langchain_community.document_loaders import PyPDFLoader
docs = PyPDFLoader("constitution.pdf").load()
hits = 0
for d in docs:
    t = d.page_content.lower()
    if "elect" in t and "president" in t:
        hits += 1
        print("PAGE", d.metadata["page"])
        print(t[:300])
        print("-" * 40)
print("pages with both 'elect' and 'president':", hits)