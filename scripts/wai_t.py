"""Waiting, 384 frames. A 0-107 wide, alone under the board. B 108-203 he checks the board. C 204-323 the memory: the umbrella, the rain, no face. D 324-383 the light of a train."""
N=384;CUT=(108,204,324)
def part(f):return sum(f>=c for c in CUT)
