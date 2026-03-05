from agents.mcp_agent import search_documents

docs = search_documents("vecEditMode VTT", top_k=5)

print("RAW DOCS:", docs)
print("TYPE:", type(docs))
print("LEN:", len(docs) if hasattr(docs, "__len__") else "no len")
