from insightiq.rag.retriever import KnowledgeBase

def test_lexical_retrieval_returns_source_attribution():
    kb = KnowledgeBase()
    kb.add_text("Revenue is the sum of order sales before costs.", source="glossary.md")
    results = kb.search("revenue sales", k=1)
    assert results
    assert results[0]["source"] == "glossary.md"
    assert results[0]["retrieval_method"] == "tfidf_lexical_baseline"
