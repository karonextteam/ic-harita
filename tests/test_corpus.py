from ic_harita import corpus


def test_corpus_generated():
    items = corpus.build_corpus()
    assert len(items) > 1000
    assert len({i.text for i in items}) == len(items)


def test_all_phenomena_present():
    stats = corpus.stats()
    for phen in corpus.PHENOMENA:
        assert stats["per_phenomenon"].get(phen, 0) > 0


def test_probe_sets_balanced():
    probes = corpus.probe_sets(10, seed=1)
    assert set(probes) == set(corpus.PHENOMENA)
    for phen, items in probes.items():
        assert len(items) == 10
        assert all(i.phenomenon == phen for i in items)


def test_sentences_look_like_sentences():
    for item in corpus.build_corpus()[:200]:
        assert item.text[0].isupper()
        assert item.text[-1] in ".?"