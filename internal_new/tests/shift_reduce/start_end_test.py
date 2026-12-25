from internal_new.parser_reducer import ANSWERSEGMENT, ATOM, ERROR, STRING, UNCLOSEDANSWERSEGMENT, UNOPENEDANSWERSEGMENT, tokenize_and_reduce
from internal_new.tests.shift_reduce.utils import assert_parsenode_tree, from_file_start_end, n

def test_bare_string():
    text = "just some text\n with whitespace"
    expected = n(ATOM,
      n(STRING, textcontent=""),
      n(STRING),
      n(STRING, textcontent="")
    )
    processed = tokenize_and_reduce(text)
    assert_parsenode_tree(processed, expected)

def open_closing(filename):
    from_file_start_end(filename,
      n(ATOM,
        n(STRING, textcontent=""),
        n(STRING),
        n(ANSWERSEGMENT, 
          n(STRING, textcontent="Shortform")
        ),
        n(STRING),
        n(ANSWERSEGMENT, 
          n(STRING, textcontent="Longform")
        ),
        n(STRING),
        n(ANSWERSEGMENT, 
          n(STRING, textcontent="Mixed 1")
        ),
        n(STRING),
        n(ANSWERSEGMENT, 
          n(STRING, textcontent="Mixed 2")
        ),
        n(STRING),
        n(ANSWERSEGMENT, 
          n(STRING, textcontent="With spaces")
        ),
        n(STRING),
        n(STRING, textcontent=""),
      )
    )

def test_open_closing_php():
    open_closing("open_closing.php")

def test_open_closing_html():
    open_closing("open_closing.html")

def test_open_closing_mixed():
    from_file_start_end("open_closing_mixed.php",
    n(ATOM,
      n(STRING, textcontent=""),
      n(ANSWERSEGMENT, 
        n(STRING, textcontent="Hi")
      ),
      n(STRING, textcontent=""),
      )
    )

def test_dangling_end_tag():
    from_file_start_end("dangling_end_tag.php",
    n(ATOM,
      n(STRING, textcontent=""),
      n(STRING),
      n(ERROR,
        n(UNOPENEDANSWERSEGMENT)
        ),
      n(STRING),
      n(STRING, textcontent=""),
      )
    )

def test_dangling_start_tag():
    from_file_start_end("dangling_start_tag.php",
    n(ATOM,
      n(STRING, textcontent=""),
      n(STRING),
      n(ERROR,
        n(UNCLOSEDANSWERSEGMENT)
       ),
      n(STRING),
      n(STRING, textcontent=""),
      )
    )

def test_double_start_tag():
    from_file_start_end("double_start_tag.php",
    n(ATOM,
      n(STRING, textcontent=""),
      n(ERROR,
        n(UNCLOSEDANSWERSEGMENT)
      ),
      n(STRING),
      n(ANSWERSEGMENT,
        n(STRING)
        ),
      n(STRING),
      n(STRING, textcontent="")
      )
    )

def test_double_close_tag():
    from_file_start_end("double_end_tag.php",
      n(ATOM,
        n(STRING, textcontent=""),
        n(ANSWERSEGMENT,
          n(STRING)
          ),
        n(STRING),
        n(ERROR,
          n(UNOPENEDANSWERSEGMENT)
          ),
        n(STRING),
        n(STRING, textcontent=""),
        )
      )

def test_keywords_not_as_keywords():
    from_file_start_end("keywords_not_as_keywords.php",
      n(ATOM,
        n(STRING, textcontent=""),
        n(STRING),
        n(STRING, textcontent=""),
        )
    )