"""Last shot, 180 frames. The line says None. It is rewritten. He looks up, sees who pressed play, and puts his palm to the glass."""
N=180;ERASE=(26,34);TYPE=(50,54,58);SEE=62;REACH=(92,124);TOUCH=128
waiting_for=[None,'you']                         # this is the variable on screen, and it is what turns his eyes
def value(f):
    if f<ERASE[0]:return 'None'
    if f<ERASE[1]:return 'None'[:max(0,4-(f-ERASE[0])//2)]
    return 'you'[:sum(f>=u for u in TYPE)]
