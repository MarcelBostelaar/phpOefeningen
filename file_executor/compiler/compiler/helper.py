
import os


filename = "rules_hit.txt"
filename2 = "rules_not_hit.txt"

def rule_elimination_helper(rule_id):
    if True:
        return

    stream = open(filename, mode="a")
    stream.write(str(rule_id))
    stream.write("\n")
    stream.close()

def report():
    stream = open(filename)
    text = stream.readlines()
    stream.close()
    os.remove(filename)
    stream = open(filename2, "w")
    unique = set([int(x) for x in text])
    highest = max(unique)
    for i in range(highest):
        if i not in unique:
            stream.write(str(i) + "\n")



if __name__ == "__main__":
    report()

