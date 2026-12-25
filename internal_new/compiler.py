
def print_error(parsed, element_index, message):
    items = parsed[:element_index+1]
    totalstring = "".join([x[1] for x in items])
    linecount = totalstring.count('\n') + 1
    print(message + f"\nAt line {linecount}:\n" + parsed[element_index][1] + "\n")