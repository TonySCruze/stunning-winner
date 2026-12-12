from interface02.prepare import roster,checkpoint

if __name__=="__main__":
    for key,sha in roster().items():
        print(key,checkpoint(key,sha))
