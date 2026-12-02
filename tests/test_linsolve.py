from hill.linsolve import classify_block_matrix


def test_dependency_classifications():
    assert classify_block_matrix([[1, 0], [0, 1]])["classification"] == "INVERTIBLE_MOD_26"
    assert classify_block_matrix([[2, 0], [0, 1]])["classification"] == "DEPENDENT_MOD_2_ONLY"
    assert classify_block_matrix([[13, 0], [0, 1]])["classification"] == "DEPENDENT_MOD_13_ONLY"
    assert classify_block_matrix([[2, 4], [1, 2]])["classification"] == "DEPENDENT_OVER_Z"
