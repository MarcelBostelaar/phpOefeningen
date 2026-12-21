from functools import reduce
import os
import string


#Token class constants
STRING = "string"
WHITESPACE = "whitespace"
COMMENTOPEN = "CommentOpen"
COMMENTCLOSE = "CommentClose"
ANSWERSTART_KEYWORD = "AnswerStart_keyword"
ANSWERSTOP_KEYWORD = "AnswerStop_keyword"
ANSWERSTART = "AnswerStart"
ANSWERSTOP = "AnswerStop"
ANSWERSEGMENT = "AnswerSegment"
UNCLOSEDANSWERSEGMENT = "UncloseAnswerSegment"
UNOPENEDANSWERSEGMENT = "UnopenedAnswerSegment"
ERROR = "Error"
ATOM = "Atom"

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
        return interspace([(STRING, x, None) for x in split], (token_class, string_pattern, None))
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

def merge_and_reclass(new_class):
    return composite_fun(merge_into_first, reclass(new_class))

def match_classlist(*classes):
    def internal_match_classlist(tokenlist):
        if len(classes) != len(tokenlist):
            return False
        for (a, b) in zip(classes, tokenlist):
            if a != b[0]: #Doesnt match class
                return False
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

# Shift reduce core logic
#Rule composition: tuple(n tokens to match int, doesmatch  λ tokenlist -> bool, process  λ tokenlist -> tokenlist)

def shift_reduce(token_stream, *rules):
    stack = []
    did_match = False
    while len(token_stream) > 0 or did_match:
        if not did_match:
            stack.append(token_stream.pop(0))
        else:
            did_match = False
        for ruleindex in range(len(rules)):
            count, matchrule, processrule = rules[ruleindex]
            if len(stack) < count:
                continue #not enough to match, next rule
            segment = stack[-count:]
            head = stack[:-count]
            types_in_segment = [x[0] for x in segment] #debug utility
            if not matchrule(segment):
                continue #no match, next rule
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
        (ATOM, "", [(STRING, "")]), #Empty string at start of file is a valid atom.
        (STRING, content), 
        (ATOM, "", [(STRING, "")]), #Empty string at end of file is a valid atom.
        ]
    token_list = apply_tokenizing_rules(
        token_list,
        tokenize_string_token_rule("/*", COMMENTOPEN),
        tokenize_string_token_rule("*/", COMMENTCLOSE),
        tokenize_string_token_rule("start", ANSWERSTART_KEYWORD),
        tokenize_string_token_rule("end", ANSWERSTOP_KEYWORD),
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

        #Answer open and close
            #Whitespace/fixing
        (2, match_classlist(COMMENTOPEN, WHITESPACE), merge_into_first), #Eat whitespace
        (2, match_classlist(ANSWERSTART_KEYWORD, WHITESPACE), merge_into_first), #Eat whitespace
        (2, match_classlist(ANSWERSTOP_KEYWORD, WHITESPACE), merge_into_first), #Eat whitespace

        (2, match_classlist(ANSWERSTART_KEYWORD, STRING), merge_and_reclass(STRING)), #comment starts with keyword but is followed by other string, treat as regular string
        (2, match_classlist(ANSWERSTOP_KEYWORD, STRING), merge_and_reclass(STRING)), #comment starts with keyword but is followed by other string, treat as regular string
        (2, match_classlist(STRING, ANSWERSTART_KEYWORD), merge_into_first), #Wrongly tokenized string
        (2, match_classlist(STRING, ANSWERSTOP_KEYWORD), merge_into_first), #Wrongly tokenized string
            #Openers and closers, only matches /*[whitespace+][keyword][whitespace+]*/
        (3, match_classlist(COMMENTOPEN, ANSWERSTART_KEYWORD, COMMENTCLOSE), merge_and_reclass(ANSWERSTART)),
        (3, match_classlist(COMMENTOPEN, ANSWERSTOP_KEYWORD, COMMENTCLOSE), merge_and_reclass(ANSWERSTOP)),
        (2, match_classlist(ANSWERSTART, WHITESPACE), apply_tail(1, reclass(STRING))),
        (2, match_classlist(ANSWERSTOP, WHITESPACE), apply_tail(1, reclass(STRING))),

        (3, match_classlist(COMMENTOPEN, STRING, COMMENTCLOSE), merge_and_reclass(STRING)), #Regular comment

        #Valid answer segment 
        (3, match_classlist(ANSWERSTART, STRING, ANSWERSTOP), composite_fun(wrap(ANSWERSEGMENT), wrap(ATOM))),

        #Error checking
        (2, match_classlist(ANSWERSTART, ATOM), apply_head(1, composite_fun(merge_and_reclass(UNCLOSEDANSWERSEGMENT), wrap(ERROR), wrap(ATOM)))), #dangling opening tag
        (2, match_classlist(ATOM, ANSWERSTOP), apply_tail(1, composite_fun(reclass(UNOPENEDANSWERSEGMENT), wrap(ERROR), wrap(ATOM)))), #dangling closing tag at the start
        (2, match_classlist(ANSWERSTOP, ATOM), apply_head(1, composite_fun(reclass(UNOPENEDANSWERSEGMENT), wrap(ERROR), wrap(ATOM)))), #dangling closing tag at the start
        
        #Finishing up
        (2, match_classlist(STRING, ATOM), apply_head(1, wrap(ATOM))), #End of string, beginning of new valid atom
        (2, match_classlist(ATOM, ATOM), wrap(ATOM)), #Two subsequent atoms
    ]

    result = shift_reduce(token_list, *sr_rules)
    if len(result) != 1:
        raise Exception("Did not fully reduce")
    flattened = flatten_atom_of_atoms(result)
    return flattened
    #check missing


