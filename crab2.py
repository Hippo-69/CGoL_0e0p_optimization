from SimkinECCA import *

simkinecca = SimkinECCAp2compiler()
simkinecca.build_with_block()
with open('salvos/lanephase/shellstart.txt','r') as f:
    commented = f.read()[:-1] #to remove 0x1a
    compiled = simkinecca.compile(commented)
compiled = compiled[0][4:compiled[0].rfind("(")]
with open('salvos/timedelta/crab2.txt','w') as f:
    f.write(compiled)
#simkinecca.convert_to_speboe()

