import html
import json

from compiler.parser_reducer import ANSWERSEGMENT, ERROR, SHOWHIDETRANSITION_SHOW, SHOWHIDETRANSITION_HIDE, STRING, UNCLOSEDANSWERSEGMENT, UNOPENEDANSWERSEGMENT, tokenize_and_reduce

#Non-field text
class TextItem:
    def __init__(self, text, show):
        self.text = text
        self.show = show

    def is_field(self):
        return False

    def to_json(self):
        return {
            "type" : "text",
            "show" : self.show,
            "text" : self.text
        }

#Fillable field
class FieldItem(TextItem):
    def __init__(self, text, id):
        super().__init__(text, True)
        self.id = id

    def is_field(self):
        return True

    def to_json(self):
        return {
            "type" : "field",
            "id" : self.id,
            "text" : self.text
        }

class ParsedFile:
    def __init__(self, items):
        self.items = items

    def is_all_plaintext(self):
        for item in self.items:
            if item.is_field():
                return False
            if item.show == False:
                return False
        return True

    def to_json(self):
        return json.dumps(
            [x.to_json() for x in self.items], indent=2
        )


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
            processed += [FieldItem(item[2][0][1], id)]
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

    