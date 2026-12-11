from sequence5.prepare import fingerprints, save, Path, sys
if __name__ == "__main__":
 save(Path(sys.argv[1])/"reference.json", fingerprints())
