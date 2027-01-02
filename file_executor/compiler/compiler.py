
import os
import shutil
import sys


from compiler.parser_reducer import tokenize_and_reduce
from compiler.structure_checker import process_parsed


def print_error(parsed, element_index, message):
    items = parsed[:element_index+1]
    totalstring = "".join([x[1] for x in items])
    linecount = totalstring.count('\n') + 1
    print(message + f"\nAt line {linecount}:\n" + parsed[element_index][1] + "\n")

def process_file(source_file, target_folder):
    #load all text in file
    text = open(source_file).read()
    parsed = tokenize_and_reduce(text)[2]
    processed = process_parsed(parsed, source_file, print_error)
    if processed is None:
        raise Exception("Error while compiling file " + source_file)

    #If entire file is plaintext, copy it as is to the target folder
    if processed.is_all_plaintext():
        shutil.copy(source_file, os.path.join(target_folder, os.path.basename(source_file)))
        return

    #Write the json representation to the target folder.
    json = processed.to_json()
    target_file = os.path.join(target_folder, os.path.basename(source_file) + ".json")
    open(target_file, "w").write(json)
    return

def process_folder(source_folder, target_folder):
    if os.path.islink(target_folder) or os.path.isfile(target_folder):
        os.remove(target_folder)
    elif os.path.isdir(target_folder):
        shutil.rmtree(target_folder)
    os.makedirs(target_folder)

    for name in os.listdir(source_folder):
        source_path = os.path.join(source_folder, name)
        if os.path.isdir(source_path):
            process_folder(source_path, os.path.join(target_folder, name))
        elif os.path.isfile(source_path):
            process_file(source_path, target_folder)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: compiler.py <src> <build>")

    src = os.path.abspath(sys.argv[1])
    build = os.path.abspath(sys.argv[2])
    process_folder(src, build)


if __name__ == "__main__":
    main()