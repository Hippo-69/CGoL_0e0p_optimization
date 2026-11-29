last = 0

def checkpoint(when, msg):
    global last
    if not os.path.exists(f'metaglider_{hex(when)}G.mc'): 
        print(f"\n\033[32;1mGenerating metaglider_{hex(when)}G.mc\033[0m {msg}")

        x = lt.load(f'metaglider_{hex(last)}G.mc')
        dif = when-last
        for i in range(8*dif):
            x = x[2 ** 21]
            print('.', end='', flush=True)
            if ((i & 127) == 127):
                print('')
        x.save(f'metaglider_{hex(when)}G.mc')
    last = when


if __name__ == '__main__':

    import lifelib, os
    lt = lifelib.load_rules('b3s23').lifetree(n_layers=1, memory=10000)

for i in range(40):
    checkpoint(i,f"i")
