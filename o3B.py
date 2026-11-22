from SimkinECCA import *

simkinecca = SimkinECCAp2compiler()
simkinecca.build_clean()
with open('salvos/lanephase/oggca3b.txt','r') as f:
    commented = f.read()[:-1] #to remove 0x1a
    compiled = simkinecca.compile(commented)
compiled = compiled[0][4:compiled[0].rfind("(")]
afterEaterDestryal = compiled[compiled.find('-- restart after the eater is destroyed'):]
with open('salvos/timedelta/EEEEend.txt','w') as f:
    f.write(afterEaterDestryal)
#simkinecca.convert_to_speboe()

