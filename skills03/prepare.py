from interface02.prepare import checkpoint, roster

if __name__ == "__main__":
    for name,sha in roster().items():
        print(name,checkpoint(name,sha))
