
import os

from internal_new.processor import tokenize_and_reduce


def n(classname, *childclasses, textcontent=None):
    return (classname, textcontent, childclasses)

def assert_parsenode_tree(real, expected):
    assert real[0] == expected[0]
    if expected[1] is not None:
        assert real[1] == expected[1]
    assert len(real[2]) == len(expected[2])
    for (realchild, expectedchild) in zip(real[2], expected[2]):
        assert_parsenode_tree(realchild, expectedchild)

        
directory = os.path.dirname(__file__)

def from_file(filename, expected):
    newpath = os.path.join(directory, "testfiles", filename)
    text = open(newpath, encoding='utf8').read()
    processed = tokenize_and_reduce(text)
    assert_parsenode_tree(processed, expected)