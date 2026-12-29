from SimkinECCA import *

simkinecca = SimkinECCAp2compiler()
simkinecca.build_clean()
with open('salvos/lanephase/oggca8.txt','r') as f:
    commented = f.read()
    compiled = simkinecca.compile(commented)
compiled = compiled[0][4:compiled[0].rfind("(")]
with open('salvos/timedelta/oggca8.txt','w') as f:
    f.write(compiled)
#simkinecca.convert_to_speboe()

