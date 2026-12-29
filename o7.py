from SimkinECCA import *

simkinecca = SimkinECCAp2compiler()
simkinecca.build_clean()
with open('salvos/lanephase/oggca7.txt','r') as f:
    commented = f.read()
    compiled = simkinecca.compile(commented)
compiled = compiled[0][4:compiled[0].rfind("(")]
with open('salvos/timedelta/oggca7.txt','w') as f:
    f.write(compiled)
parts=compiled.split(" -- 90 +snarkbuilder + 156 + delete")
with open('salvos/timedelta/snarkmaker.txt','r') as s:
    sm = s.read()
with open('salvos/timedelta/delete.txt','r') as d:
    dl = d.read()
with open('salvos/timedelta/snarktest.txt','w') as f:
    f.write(compiled+'\n90\n'+sm+'\n156\n'+dl)
with open('salvos/timedelta/oggca7start.txt','w') as f:
    f.write(parts[0]+' -- 90 +snarkbuilder + 156 + delete\n90\n'+sm+'\n157\n'+dl)
with open('salvos/timedelta/oggca7end.txt','w') as f:
    f.write('156'+parts[1][7:]) # 95 X replaced by 188 X
#156,188 -> 157,188 (changing phase of ONNNN)
#93 90 -> 156

