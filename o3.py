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
part2=part2[part2.find('23072')+5:]
part2=part2.split("-- transition function waiting end")
part25=part2[1][part2[1].find('96'):]
#print("!!!!A"+part25+"!!!!")
while part25[:3]=='96 ':
  part25=part25[3:]
  #print("!!!!B"+part25+"!!!!")
part25=part25[part25.find(' ')+1:]
#print("!!!!C"+part25+"!!!!")
with open('salvos/timedelta/EEEE.txt','w') as f:
    f.write(compiled)
with open('salvos/timedelta/oggca3part1.txt','w') as f:
    f.write(part1)
with open('salvos/timedelta/EEEE2.txt','w') as f:
    f.write(part2[0])
with open('salvos/timedelta/EEEE25.txt','w') as f:
    f.write(part25)
#simkinecca.convert_to_speboe()

