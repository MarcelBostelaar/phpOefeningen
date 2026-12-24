from functools import reduce
import os
import string


#Token class constants
STRING = "string"
WHITESPACE = "whitespace"
COMMENTOPEN_PHP = "CommentOpenPHP"
COMMENTCLOSE_PHP = "CommentClosePHP"
COMMENTOPEN_HTML = "CommentOpenHTML"
COMMENTCLOSE_HTML = "CommentCloseHTML"
ANSWERSTART_KEYWORD = "AnswerStart_keyword"
ANSWERSTOP_KEYWORD = "AnswerStop_keyword"
ANSWERSTART = "AnswerStart"
ANSWERSTOP = "AnswerStop"
ANSWERSEGMENT = "AnswerSegment"
UNCLOSEDANSWERSEGMENT = "UncloseAnswerSegment"
UNOPENEDANSWERSEGMENT = "UnopenedAnswerSegment"
INVALID_ANSWER_SEGMENT_CONTENT = "InvalidAnswerSegementContent"
ERROR = "Error"
ATOM = "Atom"
SHOW_KEYWORD = "Show_keyword"
HIDE_KEYWORD = "Hide_keyword"
SHOWHIDETRANSITION_SHOW = "ShowHideTransition_show"
SHOWHIDETRANSITION_HIDE = "ShowHideTransition_hide"
SOF = "SOF"
EOF = "EOF"

class Not:
    def __init__(self, classname):
        self.classname = classname

#Token composition: tuple(token_class, text_content)

# function to compose two functions
def composite_fun(*funcs):
    def compose(f, g):
        return lambda x: g(f(x))
    return reduce(compose, funcs, lambda x: x)

def flatten(listoflists):
    return [item for sublist in listoflists for item in sublist]


# Tokenizing

def interspace(items, new_item):
    processed = [[x, new_item] for x in items]
    processed = flatten(processed)
    processed.pop()
    return processed

def tokenize_string_token_rule(string_pattern, token_class):
    def tokenize_string_token(inputtoken, string_pattern, token_class):
        if inputtoken[0] != STRING:
            return [inputtoken]
        split = inputtoken[1].split(string_pattern)
        return interspace([(STRING, x, []) for x in split], (token_class, string_pattern, []))
    return lambda x: tokenize_string_token(x, string_pattern, token_class)

def apply_tokenizing_rules(tokenstream, *rules):
    for rule in rules:
        tokenstream = [rule(x) for x in tokenstream]
        tokenstream = flatten(tokenstream)
        i = 10
    tokenstream = [x for x in tokenstream if x[1] != "" or x[0] != STRING] 
    return tokenstream


# Shift reduce utilities

def merge_into_first(token_list):
    if len(token_list) <= 1:
        return token_list
    tail = token_list[2:]
    headtoken = token_list[0]
    head2token = token_list[1]
    content = headtoken[1] + head2token[1]
    return merge_into_first([(headtoken[0], content, headtoken[2])] + tail)

def reclass(new_class):
    def interal(stream):
        return [(new_class, x[1], x[2]) for x in stream]
    return interal

def wrap(new_class):
    def internal(tokenstream):
        stringsum = "".join([x[1] for x in tokenstream])
        return [(new_class, stringsum, tokenstream)]
    return internal

def append_atom_of_atoms(atoms):
    if len(atoms) <= 1:
        return atoms
    
    atom_a = atoms[0]
    atom_b = atoms[1]
    tail = atoms[2:]
    if atom_a[0] != ATOM or atom_b[0] != ATOM:
        raise Exception("Passed non-atoms")
    newA = (ATOM, atom_a[1] + atom_b[1], atom_a[2] + atom_b[2])
    return append_atom_of_atoms([newA] + tail)


def merge_and_reclass(new_class):
    return composite_fun(merge_into_first, reclass(new_class))

def match_classlist(*classes):
    def internal_match_classlist(tokenlist):
        if len(classes) != len(tokenlist):
            return False
        for (a, b) in zip(classes, tokenlist):
            if isinstance(a, str):
                if a != b[0]: #Doesnt match class
                    return False
                continue
            if isinstance(a, Not):
                if a.classname == b[0]: #Matches class, thus false
                    return False
                continue
            raise Exception("Unknown type of value in class check")
        return True
    return internal_match_classlist

def apply_head(n, processor):
    def internal(tokenstream):
        head = tokenstream[:n]
        tail = tokenstream[n:]
        return processor(head) + tail
    return internal

def apply_tail(n, processor):
    def internal(tokenstream):
        head = tokenstream[:n]
        tail = tokenstream[n:]
        return head + processor(tail)
    return internal

def slice_result(start, end):
    def internal(tokenstream):
        return tokenstream[start:end]
    return internal

# Shift reduce core logic
#Rule composition: tuple(n tokens to match int, doesmatch  λ tokenlist -> bool, process  λ tokenlist -> tokenlist)

def shift_reduce(token_stream, *rules):
    rules = list(rules)
    #add none lookahead to all 3 long rules:
    for i in range(len(rules)):
        rule = rules[i]
        if len(rule) == 3:
            rules[i] = (rule[0], rule[1], rule[2], None)
        elif len(rule) == 4:
            pass
        else:
            raise Exception("Unknown rule composition")

    stack = []
    did_match = False
    while len(token_stream) > 0 or did_match:
        if not did_match:
            stack.append(token_stream.pop(0))
        else:
            did_match = False
        for ruleindex in range(len(rules)):
            count, matchrule, processrule, lookahead = rules[ruleindex]
            if len(stack) < count:
                continue #not enough to match, next rule
            segment = stack[-count:]
            head = stack[:-count]
            types_in_segment = [x[0] for x in segment] #debug utility
            if not matchrule(segment):
                continue #no match, next rule
            if lookahead:
                if len(token_stream) == 0 or token_stream[0][0] != lookahead:
                    continue #lookahead doesnt match
                pass
            did_match = True
            segment = processrule(segment)
            stack = head + segment
            break # Stop processing rules
    return stack


#Program
def flatten_atom_of_atoms(tokens):
    did_flatten = True
    while did_flatten:
        did_flatten = False
        newlist = []
        for token in tokens:
            if token[0] == ATOM:
                if len(token[2]) == 2:
                    if token[2][0][0] == ATOM and token[2][1][0] == ATOM:
                        newlist += token[2]
                        did_flatten = True
                        continue
                if len(token[2]) == 1:
                    newlist += token[2]
                    continue
            newlist.append(token)
        tokens = newlist
    return tokens

def tokenize_and_reduce(content):
    token_list = [
        (SOF, "", []),
        (ATOM, "", [(STRING, "", [])]), #Empty string at start of file is a valid atom.
        (STRING, content), 
        (ATOM, "", [(STRING, "", [])]), #Empty string at end of file is a valid atom.
        (EOF, "", [])
        ]
    token_list = apply_tokenizing_rules(
        token_list,
        tokenize_string_token_rule("/*", COMMENTOPEN_PHP),
        tokenize_string_token_rule("*/", COMMENTCLOSE_PHP),
        tokenize_string_token_rule("<!--", COMMENTOPEN_HTML),
        tokenize_string_token_rule("-->", COMMENTCLOSE_HTML),
        tokenize_string_token_rule("start", ANSWERSTART_KEYWORD),
        tokenize_string_token_rule("end", ANSWERSTOP_KEYWORD),
        tokenize_string_token_rule("show", SHOW_KEYWORD),
        tokenize_string_token_rule("hide", HIDE_KEYWORD),
        tokenize_string_token_rule("s", ANSWERSTART_KEYWORD),
        tokenize_string_token_rule("e", ANSWERSTOP_KEYWORD),
        *[tokenize_string_token_rule(x, WHITESPACE) for x in string.whitespace]
    )

    i = 10

    sr_rules = [
        #Cleaning up wrongly tokenized items
        (2, match_classlist(ATOM, WHITESPACE), apply_tail(1, reclass(STRING))), #whitespace after atom is valid string
        (2, match_classlist(STRING, STRING), merge_into_first), #Merge subsequent strings
        (2, match_classlist(STRING, WHITESPACE), merge_into_first), #Merge whitespace into string
        (2, match_classlist(STRING, ANSWERSTART_KEYWORD), merge_into_first), #Answer start not in comment
        (2, match_classlist(STRING, ANSWERSTOP_KEYWORD), merge_into_first), #Answer stop not in comment
        (2, match_classlist(ATOM, ANSWERSTART_KEYWORD), apply_tail(1, reclass(STRING))), #Answer start not in comment
        (2, match_classlist(ATOM, ANSWERSTOP_KEYWORD), apply_tail(1, reclass(STRING))), #Answer stop not in comment

        #Answer open and close and hide/show
            #Whitespace/fixing
        (2, match_classlist(COMMENTOPEN_PHP, WHITESPACE), merge_into_first), #Eat whitespace
        (2, match_classlist(COMMENTOPEN_HTML, WHITESPACE), merge_into_first), #Eat whitespace
        (2, match_classlist(ANSWERSTART_KEYWORD, WHITESPACE), merge_into_first), #Eat whitespace
        (2, match_classlist(ANSWERSTOP_KEYWORD, WHITESPACE), merge_into_first), #Eat whitespace
        (2, match_classlist(SHOW_KEYWORD, WHITESPACE), merge_into_first), #Eat whitespace
        (2, match_classlist(HIDE_KEYWORD, WHITESPACE), merge_into_first), #Eat whitespace

        (2, match_classlist(ANSWERSTART_KEYWORD, STRING), merge_and_reclass(STRING)), #comment starts with keyword but is followed by other string, treat as regular string
        (2, match_classlist(ANSWERSTOP_KEYWORD, STRING), merge_and_reclass(STRING)), #comment starts with keyword but is followed by other string, treat as regular string
        (2, match_classlist(SHOW_KEYWORD, STRING), merge_and_reclass(STRING)), #comment starts with keyword but is followed by other string, treat as regular string
        (2, match_classlist(HIDE_KEYWORD, STRING), merge_and_reclass(STRING)), #comment starts with keyword but is followed by other string, treat as regular string
        (2, match_classlist(STRING, ANSWERSTART_KEYWORD), merge_into_first), #Wrongly tokenized string
        (2, match_classlist(STRING, ANSWERSTOP_KEYWORD), merge_into_first), #Wrongly tokenized string
        (2, match_classlist(STRING, SHOW_KEYWORD), merge_into_first), #Wrongly tokenized string
        (2, match_classlist(STRING, HIDE_KEYWORD), merge_into_first), #Wrongly tokenized string

            #Openers and closers, only matches /*[whitespace+][keyword][whitespace+]*/
        (3, match_classlist(COMMENTOPEN_PHP, ANSWERSTART_KEYWORD, COMMENTCLOSE_PHP), merge_and_reclass(ANSWERSTART)),
        (3, match_classlist(COMMENTOPEN_PHP, ANSWERSTOP_KEYWORD, COMMENTCLOSE_PHP), merge_and_reclass(ANSWERSTOP)),
        (3, match_classlist(COMMENTOPEN_PHP, SHOW_KEYWORD, COMMENTCLOSE_PHP), composite_fun(wrap(SHOWHIDETRANSITION_SHOW), wrap(ATOM))),
        (3, match_classlist(COMMENTOPEN_PHP, HIDE_KEYWORD, COMMENTCLOSE_PHP), composite_fun(wrap(SHOWHIDETRANSITION_HIDE), wrap(ATOM))),
        (3, match_classlist(COMMENTOPEN_HTML, ANSWERSTART_KEYWORD, COMMENTCLOSE_HTML), merge_and_reclass(ANSWERSTART)),
        (3, match_classlist(COMMENTOPEN_HTML, ANSWERSTOP_KEYWORD, COMMENTCLOSE_HTML), merge_and_reclass(ANSWERSTOP)),
        (3, match_classlist(COMMENTOPEN_HTML, SHOW_KEYWORD, COMMENTCLOSE_HTML), composite_fun(wrap(SHOWHIDETRANSITION_SHOW), wrap(ATOM))),
        (3, match_classlist(COMMENTOPEN_HTML, HIDE_KEYWORD, COMMENTCLOSE_HTML), composite_fun(wrap(SHOWHIDETRANSITION_HIDE), wrap(ATOM))),
        (2, match_classlist(ANSWERSTART, WHITESPACE), apply_tail(1, reclass(STRING))),
        (2, match_classlist(ANSWERSTOP, WHITESPACE), apply_tail(1, reclass(STRING))),

        (3, match_classlist(COMMENTOPEN_PHP, STRING, COMMENTCLOSE_PHP), merge_and_reclass(STRING)), #Regular comment
        (3, match_classlist(COMMENTOPEN_HTML, STRING, COMMENTCLOSE_HTML), merge_and_reclass(STRING)), #Regular comment
        (2, match_classlist(STRING, ATOM), apply_head(1, wrap(ATOM))), #String before atom

        #Valid answer segment 
        (3, match_classlist(ANSWERSTART, STRING, ANSWERSTOP), composite_fun(slice_result(1, 2), wrap(ANSWERSEGMENT), wrap(ATOM))),

        #Error checking
        (3, match_classlist(ANSWERSTART, ATOM, ANSWERSTOP), composite_fun(wrap(INVALID_ANSWER_SEGMENT_CONTENT), wrap(ERROR), wrap(ATOM))), #Answer segment contains something other than just code (such as a state transition or another answer segment)
        (2, match_classlist(ANSWERSTART, ATOM), composite_fun(slice_result(1, 2), reclass(UNCLOSEDANSWERSEGMENT), wrap(ERROR), wrap(ATOM)), EOF), #dangling opening tag
        (3, match_classlist(SOF, ATOM, ANSWERSTOP), apply_tail(2, composite_fun(wrap(UNOPENEDANSWERSEGMENT), wrap(ERROR), wrap(ATOM)))), #dangling closing tag at the start
        (2, match_classlist(Not(ANSWERSTART), STRING), apply_tail(1, wrap(ATOM)), ANSWERSTOP), #Unprocessed string before answer stop
        (2, match_classlist(ANSWERSTOP, ATOM), apply_head(1, composite_fun(reclass(UNOPENEDANSWERSEGMENT), wrap(ERROR), wrap(ATOM)))), #dangling closing tag at the start
        

        #Finishing up
        (2, match_classlist(STRING, ATOM), apply_head(1, wrap(ATOM))), #End of string, beginning of new valid atom
        (2, match_classlist(ATOM, ATOM), append_atom_of_atoms), #Two subsequent atoms
    ]

    result = shift_reduce(token_list, *sr_rules)
    result.pop(0)
    result.pop(-1)
    if len(result) != 1:
        raise Exception("Did not fully reduce")
    return result[0]
    flattened = flatten_atom_of_atoms(result)
    return flattened
    #check missing


