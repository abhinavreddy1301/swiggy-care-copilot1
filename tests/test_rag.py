from src.llm import INSUFFICIENT, answer, build_prompt, mock_llm
from src.rag import cosine_sim, index, retrieve
from src.retrieval_eval import OUTSIDE


def test_handbook():
    assert len(index()) == 12 and len(index()[0]["vector"]) == 384
    assert cosine_sim([1, 0], [0, 1]) == 0
    q = "How long does a card refund take?"
    hits = retrieve(q)
    assert len(hits) == 3 and hits[0]["chunk_id"] == "P02"
    assert hits[0]["score"] >= hits[1]["score"] >= hits[2]["score"]
    prompt = build_prompt(q, hits, [])
    assert answer(q) == mock_llm(prompt) == mock_llm(prompt)
    assert answer(q).endswith("[P02]") and "5 to 7" in answer(q)
    assert (
        mock_llm(build_prompt("name?", [{"source": "MEMORY", "text": "Aarav"}], []))
        == "Aarav [MEMORY]"
    )


def test_no_evidence():
    assert mock_llm(build_prompt("?", [], ["old turn"])) == INSUFFICIENT
    for q in OUTSIDE:
        assert answer(q) == INSUFFICIENT
