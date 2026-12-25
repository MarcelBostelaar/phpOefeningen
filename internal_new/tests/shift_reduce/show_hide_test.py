

from internal_new.parser_reducer import ATOM, SHOWHIDETRANSITION_HIDE, SHOWHIDETRANSITION_SHOW, STRING, tokenize_and_reduce
from internal_new.tests.shift_reduce.utils import assert_parsenode_tree, from_file_show_hide, n


def test_simple_hide_show_php():
    from_file_show_hide("test.php",
        n(ATOM,
            n(STRING, textcontent=""),
            n(STRING),
            n(SHOWHIDETRANSITION_HIDE, nochildcheck=True),
            n(STRING),
            n(SHOWHIDETRANSITION_SHOW, nochildcheck=True),
            n(STRING),
            n(STRING, textcontent=""),
        )
    )

def test_simple_hide_show_html():
    from_file_show_hide("test.html",
        n(ATOM,
            n(STRING, textcontent=""),
            n(STRING),
            n(SHOWHIDETRANSITION_HIDE, nochildcheck=True),
            n(STRING),
            n(SHOWHIDETRANSITION_SHOW, nochildcheck=True),
            n(STRING),
            n(STRING, textcontent=""),
        )
    )