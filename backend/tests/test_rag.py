from app.rag.retriever import LocalRetriever

def test_retriever_finds_bearing_document():
    retriever=LocalRetriever("knowledge_base")
    results=retriever.search("CNC spindle bearing vibration")
    assert results
    assert "bearing" in results[0]["title"].lower()
