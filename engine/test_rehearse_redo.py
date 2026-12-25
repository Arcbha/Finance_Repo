def test_every_set_of_slides_a_record_names_is_found():
    """the look before the last repair saw other slides: its set is signed again too (E-376)"""
    import rehearse
    a, b = {"01.mp4": "a" * 64, "02.png": "b" * 64}, {"01.mp4": "a" * 64, "02.png": "c" * 64}
    assert rehearse.file_sets({"files": a, "score": 5, "looks": [{"files": b, "x": {}}], "stages": {"review": {"seen": a}}}) == [a, b, a]
