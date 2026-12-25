
from internal_new.structure_checker import process_parsed
from internal_new.parser_reducer import ANSWERSEGMENT, ERROR, SHOWHIDETRANSITION_SHOW, SHOWHIDETRANSITION_HIDE, STRING, UNCLOSEDANSWERSEGMENT, UNOPENEDANSWERSEGMENT, tokenize_and_reduce


class ErrorPrinterMock:
    def __init__(self):
        self.errors = []
        pass

    def __call__(self, parsed, element_index, message):
        self.errors.append((element_index, message))

    def assert_error_count(self, count):
        assert len(self.errors) == count

    def assert_error_at(self, index):
        indexes = [x[0] for x in self.errors]
        assert index in indexes

#Test catching invalid state transitions
def test_initial_show():
    printermock = ErrorPrinterMock()
    result = process_parsed( 
        [
            (SHOWHIDETRANSITION_SHOW, "", [])
        ],
        "filename", printermock)
    assert result is None
    printermock.assert_error_count(1)
    printermock.assert_error_at(0)

def test_double_hide():
    printermock = ErrorPrinterMock()
    result = process_parsed( 
        [
            (SHOWHIDETRANSITION_HIDE, "", []),
            (SHOWHIDETRANSITION_HIDE, "", []),
        ],
        "filename", printermock)
    assert result is None
    printermock.assert_error_count(1)
    printermock.assert_error_at(1)

def test_triple_hide():
    printermock = ErrorPrinterMock()
    result = process_parsed( 
        [
            (SHOWHIDETRANSITION_HIDE, "", []),
            (SHOWHIDETRANSITION_HIDE, "", []),
            (SHOWHIDETRANSITION_HIDE, "", []),
        ],
        "filename", printermock)
    assert result is None
    printermock.assert_error_count(2)
    printermock.assert_error_at(1)
    printermock.assert_error_at(2)

def test_double_show():
    printermock = ErrorPrinterMock()
    result = process_parsed( 
        [
            (SHOWHIDETRANSITION_HIDE, "", []),
            (SHOWHIDETRANSITION_SHOW, "", []),
            (SHOWHIDETRANSITION_SHOW, "", []),
        ],
        "filename", printermock)
    assert result is None
    printermock.assert_error_count(1)
    printermock.assert_error_at(2)