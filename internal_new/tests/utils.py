
def n(classname, *childclasses, textcontent=None):
    return (classname, textcontent, childclasses)

def assert_parsenode_tree(real, expected):
    assert real[0] == expected[0]
    if expected[1] is not None:
        assert real[1] == expected[1]
    assert len(real[2]) == len(expected[2])
    for (realchild, expectedchild) in zip(real[2], expected[2]):
        assert_parsenode_tree(realchild, expectedchild)