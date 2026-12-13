from .score import score,read,sys,Path

if __name__=='__main__':
    assert score(Path(sys.argv[1]))==read(Path(sys.argv[2]))
