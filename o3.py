from SimkinECCA import *

simkinecca = SimkinECCAp2compiler()
simkinecca.build_clean()
with open('salvos/lanephase/oggca3.txt','r') as f:
    commented = f.read()[:-1] #to remove 0x1a
    compiled = simkinecca.compile(commented)
compiled = compiled[0][4:compiled[0].rfind("(")]
with open('salvos/timedelta/oggca3.txt','w') as f:
    f.write(compiled)
parts=compiled.split("-- ignite NNNW, EE, NN allocations")
part1=parts[0]+"-- ignite NNNW, EE, NN allocations"
parts=parts[1].split("-- q4LEEEE end")
part2=parts[0]+"-- q4LEEEE end"
part2=part2[part2.find('5232')+4:]
parts=parts[1].split("137 ")
part3=parts[1]
with open('salvos/timedelta/oggca3part1.txt','w') as f:
    f.write(part1)
with open('salvos/timedelta/EEEE2.txt','w') as f:
    f.write(part2)
with open('salvos/timedelta/EEEE3.txt','w') as f:
    f.write(part3)
#simkinecca.convert_to_speboe()

