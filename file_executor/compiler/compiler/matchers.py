
class Matcher:
    def match(self, classname: str):
        raise NotImplementedError()

class SimpleMatcher(Matcher):
    def __init__(self, classname: str):
        self.classname = classname

    def match(self, classname: str):
        return self.classname == classname

class Not(Matcher):
    def __init__(self, matcher: str|Matcher):
        if isinstance(matcher, Matcher):
            self.matcher = matcher
        else:
            self.matcher = SimpleMatcher(matcher)

    def match(self, classname: str):
        return not self.matcher.match(classname)

class Or(Matcher):
    def __init__(self, *options: list[Matcher|str]):
        self.options = [x if isinstance(x, Matcher) else SimpleMatcher(x) for x in options]

    def match(self, classname):
        for i in self.options:
            if i.match(classname):
                return True
        return False