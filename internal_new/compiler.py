import os

from processor import ERROR, UNCLOSEDANSWERSEGMENT, UNOPENEDANSWERSEGMENT, tokenize_and_reduce

def print_error(parsed, element_index, message):
    items = parsed[:element_index+1]
    totalstring = "".join([x[1] for x in items])
    linecount = totalstring.count('\n') + 1
    print(message + f"\nAt line {linecount}:\n" + parsed[element_index][1] + "\n")

def process_file(content, filename):
    parsed = tokenize_and_reduce(content)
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
            print_error(parsed, i, f"Error while compiling file: {filename}:\n" + message)
            did_find_error = True

    if did_find_error:
        return

directory = os.path.dirname(__file__)
testfile1 = open(os.path.join(directory, 'testfiles/test1.php'), encoding='utf8').read()
testfile2 = open(os.path.join(directory, 'testfiles/test2.php'), encoding='utf8').read()
testfile3 = open(os.path.join(directory, 'testfiles/test3.php'), encoding='utf8').read()
testfile4 = open(os.path.join(directory, 'testfiles/test4.php'), encoding='utf8').read()
# process_file(testfile1)
# process_file(testfile2)
process_file(testfile3, "file 3")
# process_file(testfile4)
    