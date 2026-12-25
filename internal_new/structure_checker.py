import html

from internal_new.parser_reducer import ANSWERSEGMENT, ERROR, SHOWHIDETRANSITION_SHOW, SHOWHIDETRANSITION_HIDE, STRING, UNCLOSEDANSWERSEGMENT, UNOPENEDANSWERSEGMENT, tokenize_and_reduce

#Non-field text
class TextItem:
    def __init__(self, text, show):
        self.text = text
        self.show = show

    def get_filled(self, dictionary):
        return self.text

    def get_solution(self):
        return self.text

    def is_field(self):
        return False

    def show_self(self):
        return self.show

#Fillable field
class FieldItem(TextItem):
    def __init__(self, text, id):
        super().__init__(text, True)
        self.id = id

    def get_filled(self, dictionary):
        return dictionary[self.id]

    def is_field(self):
        return True


class ParsedFile:
    def __init__(self, items):
        self.items = items

    def get_solution(self):
        """Gets the default full solution, including hidden code"""
        total = ""
        for i in self.items:
            total += i.get_solution()
        return total

    def get_filled(self, dictionary):
        """Returns full code with fields filled with given dictionary as a data source, including hidden code"""
        total = ""
        for i in self.items:
            total += i.get_filled(dictionary)
        return total
    
    def make_fillable_html(self, field_maker):
        """Field maker is a function that takes an id and escaped html and returns html code for a fillable field as a string"""
        total = ""
        for i in self.items:
            if i.is_field():
                total += field_maker(i.id, html.escape(i.text))
            else:
                if i.show_self():
                    total += html.escape(i.get_solution())
        return total


def process_parsed(parsed, filename, error_printer: callable):
    """
    error_printer: parsed tree -> element_index int -> message string -> void
    """
    did_find_error = False
    for i in range(len(parsed)):
        item = parsed[i]
        if item[0] == ERROR:
            message = "Unknown error"
            errortype = item[2][0][0]
            if errortype == UNCLOSEDANSWERSEGMENT:
                message = "Unmatched answer opening tag"
            if errortype == UNOPENEDANSWERSEGMENT:
                message = "Unmatched answer closing tag"
            error_printer(parsed, i, f"Error while compiling file: {filename}:\n" + message)
            did_find_error = True

    if did_find_error:
        return None

    processed = []
    id = 0
    show = True
    for item, index in zip(parsed, range(len(parsed))):
        id += 1
        if item[0] == STRING:
            processed += [TextItem(item[1], show)]
        elif item[0] == ANSWERSEGMENT:
            if not show:
                error_printer(parsed, index, "Answer segment in a hidden code section. Answer segments cannot be hidden.")
                did_find_error = True
                continue
            processed += [FieldItem(item[2][1][1], id)]
        elif item[0] == SHOWHIDETRANSITION_SHOW:
            if show is True:
                error_printer(parsed, index, "Tried to set code to show when it was already in show mode")
                did_find_error = True
                continue
            show = True
        elif item[0] == SHOWHIDETRANSITION_HIDE:
            if show is False:
                error_printer(parsed, index, "Tried to set code to hide when it was already in hide mode")
                did_find_error = True
                continue
            show = False
        else:
            raise Exception("Unknown parsed item")

    if did_find_error:
        return None
    
    return ParsedFile(processed)

    